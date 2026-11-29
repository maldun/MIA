"""deploy/deploy-current.sh, the living MVP of G-V4 T-LIVE-01 (D-750, D-751), on throw-away things: its own git repository (an export of this
checkout, three commits), store volume, port, image name, compose project, state folder and record; the model server is the IF-103 stand-in of
tests/helpers in a container on the project's network. Nothing of the owner's (the live store, mia-live, localhost/mia:dev) is touched.
Builds three images (minutes; the pip layer comes from the cache). Skips where podman, podman-compose or the pinned base images are missing.
Run with: python tests/test_deploy_current.py
"""
import hashlib
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

import transfer_stores as ts                      # noqa: E402
from storage_files import FileBackend             # noqa: E402

STAND_IN = os.path.join(HERE, "helpers", "mocks", "if_103_model_server_http.py")
RUN = secrets.token_hex(3)
PROJECT = "mia-livetest-" + RUN
IMAGE = "localhost/mia-livetest-" + RUN
SOURCE = PROJECT + "-source"
NETWORK = PROJECT + "_default"
MODEL = PROJECT + "-model"


def sh(*args, check=True, **kw):
    return subprocess.run(args, check=check, capture_output=True, text=True, **kw)


def base_image():
    with open(os.path.join(REPO, "deploy", "Containerfile"), encoding="utf-8") as fp:
        return next(line.split()[1] for line in fp if line.startswith("FROM "))


def searxng_image():
    with open(os.path.join(REPO, "deploy", "compose.yaml"), encoding="utf-8") as fp:
        return re.search(r"image: (docker.io/searxng/\S+)", fp.read()).group(1)


def why_not():
    for tool in ("podman", "podman-compose", "git", "curl", "flock"):
        if not shutil.which(tool):
            return tool + " is missing"
    for image in (base_image(), searxng_image()):
        if sh("podman", "image", "exists", image, check=False).returncode:
            return "the pinned image %s is not local (never pulled here)" % image
    return None


def read(path):
    with open(path, encoding="utf-8") as fp:
        return fp.read()


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def git(repo, *args):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    return sh("git", "-C", repo, *args, env=env).stdout.strip()


def export_checkout(target):
    """tracked and new files of this checkout (no .env, no ignored files), as tools/smoke_in_stack.sh exports them"""
    names = sh("git", "-C", REPO, "ls-files", "-z", "-co", "--exclude-standard").stdout.split("\0")
    for name in names:
        source = os.path.join(REPO, name)
        if name and os.path.isfile(source) and os.path.basename(name) != ".env":
            os.makedirs(os.path.dirname(os.path.join(target, name)), exist_ok=True)
            shutil.copy2(source, os.path.join(target, name))


@unittest.skipIf(why_not(), why_not())
class DeployCurrent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="mia-livetest-")
        cls.repo = os.path.join(cls.tmp, "repo")
        export_checkout(cls.repo)
        git(cls.repo, "init", "-q")
        git(cls.repo, "add", "-A")
        git(cls.repo, "commit", "-qm", "A")
        cls.commit_a = git(cls.repo, "rev-parse", "--short=8", "HEAD")
        with open(os.path.join(cls.repo, "README.md"), "a", encoding="utf-8") as fp:
            fp.write("\nB\n")
        git(cls.repo, "commit", "-qam", "B")
        cls.commit_b = git(cls.repo, "rev-parse", "--short=8", "HEAD")
        with open(os.path.join(cls.repo, "__main__.py"), "a", encoding="utf-8") as fp:
            fp.write("\nthis is not python (\n")
        git(cls.repo, "commit", "-qam", "C broken")
        cls.commit_c = git(cls.repo, "rev-parse", "--short=8", "HEAD")
        cls.port = free_port()
        cls.record = os.path.join(cls.tmp, "current-state.md")
        cls.state = os.path.join(cls.tmp, "state")
        empty = os.path.join(cls.tmp, "empty")
        os.makedirs(empty)
        env_file = os.path.join(cls.tmp, "env")
        with open(env_file, "w", encoding="utf-8") as fp:
            fp.write("SEARXNG_SECRET=%s\nOLLAMA_URL=http://%s:11434\nPOSTGRES_PASSWORD=never-used\n" % (secrets.token_hex(16), MODEL))
        cls.env = {**os.environ, "MIA_LIVE_PROJECT": PROJECT, "MIA_LIVE_PORT": str(cls.port), "MIA_LIVE_IMAGE": IMAGE,
                   "MIA_LIVE_SOURCE_VOLUME": SOURCE, "MIA_LIVE_ENV": env_file, "MIA_LIVE_STATE": cls.state, "MIA_LIVE_RECORD": cls.record,
                   "MIA_LIVE_WAIT": "240", "MIA_CHARACTER_DIR": empty, "MIA_KOKORO_DIR": empty, "MIA_BACKGROUND_DIR": empty}
        # the live store stand-in: a small store with graphs, owned by the container's user as in the release's volume
        store = os.path.join(cls.tmp, "store")
        ts.small_store(FileBackend(os.path.join(store, "db")))
        sh("podman", "volume", "create", SOURCE)
        sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d" % SOURCE, "-v", "%s:/s:ro,z" % store, base_image(),
           "sh", "-c", "cp -a /s/. /d/ && chown -R 1000:1000 /d")
        cls.source_sums = cls.checksums()
        # the model server stand-in on the project's network, under the name OLLAMA_URL gives
        model_dir = os.path.join(cls.tmp, "model")
        os.makedirs(model_dir)
        shutil.copy(STAND_IN, model_dir)
        sh("podman", "network", "create", NETWORK)
        sh("podman", "run", "-d", "--rm", "--pull=never", "--name", MODEL, "--network", NETWORK, "-v", "%s:/m:ro,z" % model_dir, base_image(),
           "python", "/m/if_103_model_server_http.py", "--host", "0.0.0.0", "--port", "11434")

    @classmethod
    def tearDownClass(cls):
        left = sh("podman", "ps", "-aq", "--filter", "label=com.docker.compose.project=" + PROJECT, check=False).stdout.split()
        sh("podman", "rm", "-f", MODEL, *left, check=False)
        sh("podman", "network", "rm", "-f", NETWORK, check=False)
        volumes = sh("podman", "volume", "ls", "-q", "--filter", "label=mia-live.project=" + PROJECT, check=False).stdout.split()
        sh("podman", "volume", "rm", "-f", SOURCE, *volumes, check=False)
        images = sh("podman", "images", "--format", "{{.Repository}}:{{.Tag}}", IMAGE, check=False).stdout.split()
        if images:
            sh("podman", "rmi", "-f", *images, check=False)
        shutil.rmtree(cls.tmp, True)

    @classmethod
    def checksums(cls):
        listing = sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d:ro" % SOURCE, base_image(),
                     "sh", "-c", "cd /d && find . -type f -exec sha256sum {} + | sort").stdout
        return hashlib.sha256(listing.encode()).hexdigest(), len(listing.splitlines())

    def deploy(self, commit):
        return subprocess.run(["bash", os.path.join(self.repo, "deploy", "deploy-current.sh"), commit], env=self.env, capture_output=True,
                              text=True, timeout=1500)

    def page(self):
        return urllib.request.urlopen("http://127.0.0.1:%d/" % self.port, timeout=10).read().decode()

    def mia_containers(self):
        return sh("podman", "ps", "-q", "--filter", "label=com.docker.compose.project=" + PROJECT,
                  "--filter", "label=com.docker.compose.service=mia").stdout.split()

    def copy_of_store(self):
        state = dict(line.split("=", 1) for line in read(os.path.join(self.state, "current.env")).splitlines())
        listing = sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d:ro" % state["PREV_VOLUME"], base_image(),
                     "sh", "-c", "cd /d/db && find . -name '*.json' | sort").stdout.split()
        return state, listing

    def test_refreshes(self):
        """One command deploys a commit as the living MVP on a copy of the store; a second run replaces the first; a broken commit leaves the
        previous one running; the source store is never written (T-LIVE-01).

        Example: deploy A -> page shows dev+A; deploy B -> page shows dev+B, one mia container; deploy C (syntax error) -> exit 1, dev+B still runs.
        """
        # Given / When: commit A
        done = self.deploy(self.commit_a)
        # Then: it runs, labelled, on a copy of the store
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('id="app-version">dev+%s<' % self.commit_a, self.page())
        state_a, copied = self.copy_of_store()
        self.assertIn("./mia-store.json", copied)
        self.assertTrue(any(name.startswith("./graphs/") for name in copied), copied)
        self.assertEqual(self.checksums(), self.source_sums)
        self.assertIn("dev+%s" % self.commit_a, read(self.record))

        # When: commit B
        done = self.deploy(self.commit_b)
        # Then: B replaces A: one mia container, A's copy gone
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('id="app-version">dev+%s<' % self.commit_b, self.page())
        running = self.mia_containers()
        self.assertEqual(len(running), 1, running)
        self.assertNotEqual(sh("podman", "volume", "exists", state_a["PREV_VOLUME"], check=False).returncode, 0)
        self.assertEqual(self.checksums(), self.source_sums)

        # When: the broken commit C
        done = self.deploy(self.commit_c)
        # Then: it fails before the switch, B runs on in the same container
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.mia_containers(), running)
        self.assertIn('id="app-version">dev+%s<' % self.commit_b, self.page())
        self.assertIn("failed", read(self.record))
        self.assertEqual(self.checksums(), self.source_sums)

    def test_port_of_another_program(self):
        """A port held by another program stops the refresh before anything is built (D-751 (1)).

        Example: a socket listens on the port -> exit 2, "in use by another program".
        """
        # Given: another program on a port
        with socket.socket() as other:
            other.bind(("127.0.0.1", 0))
            other.listen()
            env = {**self.env, "MIA_LIVE_PORT": str(other.getsockname()[1]), "MIA_LIVE_PROJECT": PROJECT + "-other"}
            # When: a refresh on that port
            done = subprocess.run(["bash", os.path.join(self.repo, "deploy", "deploy-current.sh"), self.commit_a], env=env,
                                  capture_output=True, text=True, timeout=120)
        # Then: it does not run
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("in use by another program", done.stdout)


if __name__ == "__main__":
    unittest.main()
