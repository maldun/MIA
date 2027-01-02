"""TC-OPR-001 / REQ-OPR-001
Run with: python tests/test_up_fresh.py
"""

import os
import pty
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                         # noqa: E402

PODMAN_STUB = r'''#!/bin/bash
echo "podman $*" >> "$STUB_LOG"
case "$1" in
  ps) echo "mia1" ;;
  exec) case " $* " in *" list "*) echo "$STUB_ACCOUNTS" ;; esac ;;
esac
exit 0
'''
COMPOSE_STUB = r'''#!/bin/bash
echo "compose $*" >> "$STUB_LOG"
exit 0
'''
CURL_STUB = r'''#!/bin/bash
exit 0
'''


class FreshCheckout(unittest.TestCase):
    """The start of `deploy/up.sh` in a fresh checkout on a stub podman, a stub compose and a stub curl (the page answers at once); deploy/.env is what the owner wrote, or none."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = self.tmp.name
        os.makedirs(os.path.join(root, "deploy"))
        os.makedirs(os.path.join(root, "bin"))
        shutil.copy(os.path.join(REPO, "deploy", "up.sh"), os.path.join(root, "deploy"))
        shutil.copy(os.path.join(REPO, "deploy", "setup_cfg.compose.json"), os.path.join(root, "deploy"))
        shutil.copy(os.path.join(REPO, "config.py"), root)
        shutil.copy(os.path.join(REPO, "config_constants.py"), root)
        self.env_file = os.path.join(root, "deploy", ".env")
        for name, text in (("podman", PODMAN_STUB), ("compose", COMPOSE_STUB), ("curl", CURL_STUB)):
            path = os.path.join(root, "bin", name)
            with open(path, "w") as fp:
                fp.write(text)
            os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)
        self.log = os.path.join(root, "calls.log")

    def start(self, *args, accounts="anna"):
        """runs the start of deploy/up.sh (with the given arguments, e.g. db) without a terminal (OLLAMA_URL and SEARXNG_SECRET only from deploy/.env); gives (output, list of recorded calls)"""
        env = dict(os.environ, PATH=os.path.join(self.tmp.name, "bin") + os.pathsep + os.environ["PATH"], STUB_LOG=self.log,
                   STUB_ACCOUNTS=accounts, COMPOSE=os.path.join(self.tmp.name, "bin", "compose"))
        env.pop("OLLAMA_URL", None)
        env.pop("SEARXNG_SECRET", None)
        done = subprocess.run(["bash", os.path.join(self.tmp.name, "deploy", "up.sh"), *args], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              env=env, cwd=self.tmp.name, timeout=60)
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 0, output)
        calls = open(self.log).read().splitlines() if os.path.exists(self.log) else []
        return output, calls

    def env_text(self):
        with open(self.env_file) as fp:
            return fp.read()

    def write_env(self, text):
        with open(self.env_file, "w") as fp:
            fp.write(text)

    @mark.req('REQ-OPR-001')
    def test_an_env_with_only_the_ollama_address_gets_the_searxng_secret(self):
        """TC-OPR-001: a fresh checkout whose one configuration file deploy/.env names only the Ollama address starts: up.sh adds the SearXNG secret and keeps the address.

        Example: .env "OLLAMA_URL=http://host.containers.internal:11434" -> after the start .env also has one SEARXNG_SECRET=<hex>
        """
        # Given: deploy/.env with only the address of an Ollama that runs already
        self.write_env("OLLAMA_URL=http://host.containers.internal:11434\n")
        # When: the stack starts
        output, calls = self.start()
        # Then: the address is kept and exactly one non-empty secret was added
        lines = self.env_text().splitlines()
        self.assertIn("OLLAMA_URL=http://host.containers.internal:11434", lines)
        self.assertEqual(len([line for line in lines if line.startswith("SEARXNG_SECRET=") and len(line) > len("SEARXNG_SECRET=")]), 1, lines)

    @mark.req('REQ-OPR-001')
    def test_an_ollama_address_starts_no_model_server_of_the_stack(self):
        """TC-OPR-001 (D-136): with OLLAMA_URL in deploy/.env the compose call has no ollama profile, so the stack pulls no model.

        Example: .env "OLLAMA_URL=..." -> the compose call does not contain "--profile ollama"
        """
        # Given: deploy/.env with only the address of an Ollama that runs already
        self.write_env("OLLAMA_URL=http://host.containers.internal:11434\n")
        # When: the stack starts
        output, calls = self.start()
        # Then: compose was called without the ollama profile
        compose = [call for call in calls if call.startswith("compose ")]
        self.assertTrue(compose, calls)
        self.assertNotIn("--profile ollama", compose[0])

    @mark.req('REQ-OPR-001')
    def test_a_checkout_without_env_gets_the_secret_once(self):
        """TC-OPR-001: without deploy/.env the first start writes the secret, and a second start does not write it again.

        Example: no .env, start twice -> one SEARXNG_SECRET line
        """
        # Given: a fresh checkout without deploy/.env (setUp)
        # When: the stack starts twice
        self.start()
        output, calls = self.start()
        # Then: the secret is in .env once
        lines = self.env_text().splitlines()
        self.assertEqual(len([line for line in lines if line.startswith("SEARXNG_SECRET=")]), 1, lines)

    @mark.req('REQ-OPR-001')
    def test_the_project_name_in_the_env_is_used(self):
        """TC-OPR-001: MIA_PROJECT in deploy/.env (README "Settings in .env") names the stack that up.sh works on, not only the environment variable.

        Example: .env "MIA_PROJECT=other" -> up.sh looks for the mia container of project other, never of mia
        """
        # Given: deploy/.env with another project name
        self.write_env("OLLAMA_URL=http://host.containers.internal:11434\nMIA_PROJECT=other\n")
        # When: the stack starts
        output, calls = self.start()
        # Then: the containers are looked for in the project other only
        lookups = [call for call in calls if call.startswith("podman ps ")]
        self.assertTrue(lookups, calls)
        self.assertTrue(all("label=com.docker.compose.project=other" in call for call in lookups), lookups)

    @mark.req('REQ-OPR-001')
    def test_the_marker_of_the_offer_gets_a_line_of_its_own(self):
        """TC-OPR-001, Verify finding F6: a hand-written .env without its last newline (secret already there) keeps its last line when up.sh adds the marker of the first-account offer.

        Example: .env "SEARXNG_SECRET=s\nOLLAMA_URL=http://h:11434" (no last newline), no account -> lines "OLLAMA_URL=http://h:11434" and "MIA_FIRST_ACCOUNT_OFFERED=1"
        """
        # Given: deploy/.env with the secret and an address on a last line without newline
        self.write_env("SEARXNG_SECRET=s\nOLLAMA_URL=http://host.containers.internal:11434")
        # When: the stack starts with no account, so the offer leaves its marker
        self.start(accounts="no accounts")
        # Then: the address and the marker are separate lines
        lines = self.env_text().splitlines()
        self.assertIn("OLLAMA_URL=http://host.containers.internal:11434", lines)
        self.assertIn("MIA_FIRST_ACCOUNT_OFFERED=1", lines)

    @mark.req('REQ-OPR-001')
    def test_the_database_password_gets_a_line_of_its_own(self):
        """TC-OPR-001, Verify finding F6: a hand-written .env without its last newline (secret already there) keeps its last line when up.sh db adds the database password.

        Example: .env "SEARXNG_SECRET=s\nOLLAMA_URL=http://h:11434" (no last newline), up.sh db -> lines "OLLAMA_URL=http://h:11434" and "POSTGRES_PASSWORD=<hex>"
        """
        # Given: deploy/.env with the secret and an address on a last line without newline
        self.write_env("SEARXNG_SECRET=s\nOLLAMA_URL=http://host.containers.internal:11434")
        # When: the stack starts with its database
        self.start("db")
        # Then: the address and the password are separate lines
        lines = self.env_text().splitlines()
        self.assertIn("OLLAMA_URL=http://host.containers.internal:11434", lines)
        self.assertTrue(any(line.startswith("POSTGRES_PASSWORD=") for line in lines), lines)

    @mark.req('REQ-OPR-001')
    def test_an_empty_character_folder_is_warned_about_and_the_stack_still_starts(self):
        """TC-OPR-001, D-171: without index.html in the character folder (default ui/godot/build/web) up.sh warns, names the folder and the two ways
        to fill it, and starts the stack all the same.

        Example: no ui/godot/build/web/index.html -> "WARNING ... ui/godot/build/web ... deploy/up.sh character ZIP ... ui/tools/build_web.sh", compose up called
        """
        # Given: a fresh checkout without the character page
        # When: the stack starts
        output, calls = self.start()
        # Then: the warning names the folder and both ways to fill it, and compose was asked to start the stack
        warning = [line for line in output.splitlines() if "WARNING" in line and "index.html" in line]
        self.assertEqual(len(warning), 1, output)
        for text in ("ui/godot/build/web", "deploy/up.sh character", "ui/tools/build_web.sh"):
            self.assertIn(text, warning[0])
        self.assertTrue(any(call.startswith("compose ") and " up " in call + " " for call in calls), calls)

    @mark.req('REQ-OPR-001')
    def test_a_character_folder_with_its_page_gives_no_warning(self):
        """TC-OPR-001, D-171: the default folder with index.html, or MIA_CHARACTER_DIR in deploy/.env naming one, starts without the warning; an empty
        MIA_CHARACTER_DIR is named in the warning.

        Example: ui/godot/build/web/index.html exists -> no warning; MIA_CHARACTER_DIR=/x/empty -> the warning names /x/empty
        """
        # Given: the character page in the default folder
        web = os.path.join(self.tmp.name, "ui", "godot", "build", "web")
        os.makedirs(web)
        open(os.path.join(web, "index.html"), "w").close()
        # When / Then: no warning
        self.assertNotIn("index.html", self.start()[0])
        # Given: deploy/.env names another folder, which is empty
        other = os.path.join(self.tmp.name, "character")
        os.makedirs(other)
        self.write_env("SEARXNG_SECRET=s\nMIA_CHARACTER_DIR=%s\n" % other)
        # When / Then: the warning names that folder
        self.assertIn(other, self.start()[0])
        # Given: that folder gets its page; When / Then: no warning
        open(os.path.join(other, "index.html"), "w").close()
        self.assertNotIn("index.html", self.start()[0])

    @mark.req('REQ-OPR-001')
    def test_voice_fetches_the_kokoro_files_into_the_mounted_folder_and_restarts_mia(self):
        """TC-OPR-001: deploy/up.sh voice runs tools/fetch_kokoro.sh into MIA_KOKORO_DIR (default voice/models/kokoro of the checkout) and restarts the mia container.

        Example: MIA_KOKORO_DIR=/x/k in deploy/.env -> /x/k holds both files, "podman restart mia1" recorded
        """
        # Given: the script in the checkout, a source folder (file://) and a target named in deploy/.env
        with open(os.path.join(self.tmp.name, "bin", "curl"), "w") as fp:       # the stub of the other tests only fakes the page; here the real one fetches file://
            fp.write("#!/bin/bash\nexec %s \"$@\"\n" % shutil.which("curl"))
        tools = os.path.join(self.tmp.name, "tools")
        os.makedirs(tools)
        shutil.copy(os.path.join(REPO, "tools", "fetch_kokoro.sh"), tools)
        src = os.path.join(self.tmp.name, "src")
        os.makedirs(src)
        for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
            with open(os.path.join(src, name), "wb") as fp:
                fp.write(name.encode())
        target = os.path.join(self.tmp.name, "k")
        self.write_env("SEARXNG_SECRET=s\nMIA_KOKORO_DIR=%s\n" % target)
        import hashlib
        os.environ["MIA_KOKORO_BASE_URL"] = "file://" + src
        os.environ["KOKORO_SHA_ONNX"] = hashlib.sha256(b"kokoro-v1.0.onnx").hexdigest()
        os.environ["KOKORO_SHA_VOICES"] = hashlib.sha256(b"voices-v1.0.bin").hexdigest()
        self.addCleanup(lambda: [os.environ.pop(k, None) for k in ("MIA_KOKORO_BASE_URL", "KOKORO_SHA_ONNX", "KOKORO_SHA_VOICES")])
        # When: voice runs
        output, calls = self.start("voice")
        # Then: both files are in the named folder and MIA was restarted
        for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
            self.assertTrue(os.path.isfile(os.path.join(target, name)), output)
        self.assertIn("podman restart mia1", calls)

if __name__ == '__main__':
    unittest.main()
