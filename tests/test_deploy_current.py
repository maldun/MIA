"""deploy/deploy-current.sh, the living MVP of G-V4 T-LIVE-01 (D-750 to D-755), on throw-away things: its own git repository (an export of
this checkout, three commits), data volume (a store with an account, and the other files of a data folder), ports, image name, compose project,
state folder and record; the model server is the IF-103 stand-in of tests/helpers in a container on the project's network. Nothing of the owner's (the live store, mia-live, localhost/mia:dev) is touched.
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
import ssl
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

import accounts                                  # noqa: E402
import transfer_stores as ts                      # noqa: E402
from mia_storage import Storage                       # noqa: E402
from storage_files import FileBackend             # noqa: E402

STAND_IN = os.path.join(HERE, "helpers", "mocks", "if_103_model_server_http.py")
RUN = secrets.token_hex(3)
PROJECT = "mia-livetest-" + RUN
IMAGE = "localhost/mia-livetest-" + RUN
SOURCE = PROJECT + "-source"
NETWORK = PROJECT + "_default"
MODEL = PROJECT + "-model"
PASSWORD = secrets.token_hex(8)
# the files of a data folder beside the store (D-754): owned by the container's user as in the release's volume, one of them readable by it only
OTHER_FILES = {"memories.json": '[{"role": "user", "content": "hello"}]', "chat_log.jsonl": '{"t": "hi"}\n', "calibration.txt": "address me master", "presets/p.json": "{}",
               "editor_token.txt": "secret-token"}


def sh(*args, check=True, **kw):
    return subprocess.run(args, check=check, capture_output=True, text=True, **kw)


def base_image():
    with open(os.path.join(REPO, "deploy", "Containerfile"), encoding="utf-8") as fp:
        return next(line.split()[1] for line in fp if line.startswith("FROM "))


def searxng_image():
    with open(os.path.join(REPO, "deploy", "compose.yaml"), encoding="utf-8") as fp:
        return re.search(r"image: (docker.io/searxng/\S+)", fp.read()).group(1)


def networks_of(*projects):
    """the podman networks of these compose projects (podman-compose names them <project>_<network>)"""
    names = sh("podman", "network", "ls", "--format", "{{.Name}}", check=False).stdout.split()
    return [name for name in names if name.startswith(tuple(project + "_" for project in projects))]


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
        cls.https_port = free_port()
        cls.record = os.path.join(cls.tmp, "current-state.md")
        cls.state = os.path.join(cls.tmp, "state")
        empty = os.path.join(cls.tmp, "empty")
        os.makedirs(empty)
        env_file = os.path.join(cls.tmp, "env")
        with open(env_file, "w", encoding="utf-8") as fp:
            fp.write("SEARXNG_SECRET=%s\nOLLAMA_URL=http://%s:11434\nPOSTGRES_PASSWORD=never-used\n" % (secrets.token_hex(16), MODEL))
        local_cfg = os.path.join(cls.tmp, "setup_cfg.local.json")
        with open(local_cfg, "w", encoding="utf-8") as fp:
            json.dump({"accounts_enabled": True}, fp)
        cls.env = {**os.environ, "MIA_LIVE_PROJECT": PROJECT, "MIA_LIVE_PORT": str(cls.port), "MIA_LIVE_HTTPS_PORT": str(cls.https_port),
                   "MIA_LIVE_LOCAL_CFG": local_cfg, "MIA_LIVE_IMAGE": IMAGE,
                   "MIA_LIVE_SOURCE_VOLUME": SOURCE, "MIA_LIVE_ENV": env_file, "MIA_LIVE_STATE": cls.state, "MIA_LIVE_RECORD": cls.record,
                   "MIA_LIVE_WAIT": "240", "MIA_CHARACTER_DIR": empty, "MIA_KOKORO_DIR": empty, "MIA_BACKGROUND_DIR": empty}
        # the live data folder stand-in: a small store with graphs and an account, and the other files of a data folder, all owned by the
        # container's user as in the release's volume (editor_token.txt readable by it only)
        store = os.path.join(cls.tmp, "store")
        backend = ts.small_store(FileBackend(os.path.join(store, "db")))
        accounts.create(Storage(backend), "owner", PASSWORD, "test")
        for name, text in OTHER_FILES.items():
            os.makedirs(os.path.dirname(os.path.join(store, name)), exist_ok=True)
            with open(os.path.join(store, name), "w", encoding="utf-8") as fp:
                fp.write(text)
        sh("podman", "volume", "create", SOURCE)
        sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d" % SOURCE, "-v", "%s:/s:ro,z" % store, base_image(),
           "sh", "-c", "cp -a /s/. /d/ && chown -R 1000:1000 /d && chmod 600 /d/editor_token.txt")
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
        for project in (PROJECT, PROJECT + "-other"):          # -other: a port test that ran further than it should
            left = sh("podman", "ps", "-aq", "--filter", "label=com.docker.compose.project=" + project, check=False).stdout.split()
            sh("podman", "rm", "-f", *left, check=False)
            volumes = sh("podman", "volume", "ls", "-q", "--filter", "label=mia-live.project=" + project, check=False).stdout.split()
            sh("podman", "volume", "rm", "-f", *volumes, check=False)
            sh("podman", "volume", "rm", "-f", project + "_caddy-data", check=False)
        sh("podman", "rm", "-f", MODEL, check=False)
        sh("podman", "network", "rm", "-f", *networks_of(PROJECT, PROJECT + "-other"), check=False)      # NETWORK is one of them
        sh("podman", "volume", "rm", "-f", SOURCE, check=False)
        images = sh("podman", "images", "--format", "{{.Repository}}:{{.Tag}}", IMAGE, check=False).stdout.split()
        if images:
            sh("podman", "rmi", "-f", *images, check=False)
        shutil.rmtree(cls.tmp, True)
        # the run leaves no network behind, whichever networks deploy/compose.yaml names (verification finding N-06)
        left = networks_of(PROJECT, PROJECT + "-other")
        if left:
            raise AssertionError("networks left behind: %s" % left)

    @classmethod
    def listing(cls, volume, where="."):
        """sha256, owner and mode of every file below `where` in the volume, sorted"""
        return sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d:ro" % volume, base_image(),
                  "sh", "-c", "cd /d/%s && find . -type f -exec stat -c '%%u %%a %%n' {} + | sort && find . -type f -exec sha256sum {} + | sort" % where
                  ).stdout

    @classmethod
    def checksums(cls):
        """the whole source folder, store and other files (D-754)"""
        listing = cls.listing(SOURCE)
        return hashlib.sha256(listing.encode()).hexdigest(), len(listing.splitlines())

    def other_files(self, volume):
        """the files of the data folder outside the store, as (sha256, path) lines"""
        lines = sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d:ro" % volume, base_image(),
                   "sh", "-c", "cd /d && find . -path ./db -prune -o -type f -exec sha256sum {} + | sort").stdout.splitlines()
        return [line for line in lines if line.split()[1].lstrip("./") in OTHER_FILES]

    def deploy(self, commit):
        return subprocess.run(["bash", os.path.join(self.repo, "deploy", "deploy-current.sh"), commit], env=self.env, capture_output=True,
                              text=True, timeout=1500)

    def page(self):
        return urllib.request.urlopen("http://127.0.0.1:%d/" % self.port, timeout=10).read().decode()

    def https(self, path, data=None):
        """a request to the living MVP's https front (its own CA: not verified here), as the browser of this machine sends it"""
        context = ssl.create_default_context()
        context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
        url = "https://localhost:%d%s" % (self.https_port, path)
        request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "Origin": "https://localhost:%d" % self.https_port})
        try:
            with urllib.request.urlopen(request, timeout=10, context=context) as answer:
                return answer.status, answer.read().decode()
        except urllib.error.HTTPError as err:
            return err.code, err.read().decode()

    def login_over(self, scheme):
        body = json.dumps({"user": "owner", "password": PASSWORD}).encode()
        if scheme == "https":
            return self.https("/api/login", body)[0]
        request = urllib.request.Request("http://127.0.0.1:%d/api/login" % self.port, data=body, headers={"Content-Type": "application/json"})
        try:
            return urllib.request.urlopen(request, timeout=10).status
        except urllib.error.HTTPError as err:
            return err.code

    def mia_containers(self):
        return sh("podman", "ps", "-q", "--filter", "label=com.docker.compose.project=" + PROJECT,
                  "--filter", "label=com.docker.compose.service=mia").stdout.split()

    def copy_of_store(self):
        state = dict(line.split("=", 1) for line in read(os.path.join(self.state, "current.env")).splitlines())
        listing = sh("podman", "run", "--rm", "--pull=never", "--network", "none", "-v", "%s:/d:ro" % state["PREV_VOLUME"], base_image(),
                     "sh", "-c", "cd /d/db && find . -name '*.json' | sort").stdout.split()
        return state, listing

    def test_refreshes(self):
        """One command deploys a commit as the living MVP on a copy of the whole data folder, with an https front where the login works; a
        second run replaces the first; a broken commit leaves the previous one running; the source folder is never written (T-LIVE-01, D-753, D-754).

        Example: deploy A -> http and https show dev+A, login 200 over https only; deploy B -> dev+B, one mia container; deploy C (syntax error) -> exit 1, dev+B runs.
        """
        # Given / When: commit A
        done = self.deploy(self.commit_a)
        # Then: it runs, labelled, on a copy of the store
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn('id="app-version">dev+%s<' % self.commit_a, self.page())
        state_a, copied = self.copy_of_store()
        self.assertIn("./mia-store.json", copied)
        self.assertTrue(any(name.startswith("./graphs/") for name in copied), copied)
        self.assertIn("./accounts/owner.json", copied)
        self.assertEqual(len(self.other_files(state_a["PREV_VOLUME"])), len(OTHER_FILES))
        self.assertEqual(self.other_files(state_a["PREV_VOLUME"]), self.other_files(SOURCE))
        self.assertEqual(self.checksums(), self.source_sums)
        # and: the https front answers with the label, the login works there as in the release and is refused over plain http
        status, html = self.https("/")
        self.assertEqual(status, 200)
        self.assertIn('id="app-version">dev+%s<' % self.commit_a, html)
        self.assertEqual(self.login_over("https"), 200)
        self.assertNotEqual(self.login_over("http"), 200)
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

    def test_https_port_of_another_program(self):
        """A https port held by another program stops the refresh before anything is built (D-753).

        Example: a socket listens on the https port -> exit 2, "in use by another program".
        """
        # Given: another program on the https port
        with socket.socket() as other:
            other.bind(("127.0.0.1", 0))
            other.listen()
            env = {**self.env, "MIA_LIVE_HTTPS_PORT": str(other.getsockname()[1]), "MIA_LIVE_PORT": str(free_port()),
                   "MIA_LIVE_PROJECT": PROJECT + "-other"}
            # When: a refresh with that https port
            done = subprocess.run(["bash", os.path.join(self.repo, "deploy", "deploy-current.sh"), self.commit_a], env=env,
                                  capture_output=True, text=True, timeout=120)
        # Then: it does not run
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("in use by another program", done.stdout)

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
