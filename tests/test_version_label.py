"""The build label of G-V4 T-LIVE-01 (D-750): `python -m MIA --version` and the About box of the chat page show MIA_VERSION, the value
deploy/build.sh (the tag) and deploy/deploy-current.sh (dev+<commit>) pass into the image.
Run with: python tests/test_version_label.py
"""
import importlib
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import checkout_copy  # noqa: E402  (MIA from a temporary copy: nothing is written into the checkout, D-169)
_LINK_DIR = checkout_copy.use()
os.environ["MIA_VERSION"] = "dev+abc1234"      # read per request, so it is set before the page is fetched


class VersionOption(unittest.TestCase):
    def run_version(self, value):
        env = {k: v for k, v in os.environ.items() if k != "MIA_VERSION"}
        if value is not None:
            env["MIA_VERSION"] = value
        return subprocess.run([sys.executable, "-m", "MIA", "--version"], cwd=_LINK_DIR, env=env, capture_output=True, text=True, timeout=60)

    def test_version_prints_the_label(self):
        """`python -m MIA --version` prints the build label and ends with 0, without starting MIA.

        Example: MIA_VERSION=dev+abc1234 -> "dev+abc1234".
        """
        # Given / When: the label of a living MVP build
        done = self.run_version("dev+abc1234")
        # Then: it is the only output
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "dev+abc1234")

    def test_version_without_label(self):
        """A run from a checkout without a build label says so.

        Example: no MIA_VERSION -> "unversioned".
        """
        # Given / When: no label in the environment
        done = self.run_version(None)
        # Then: the fixed word
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.strip(), "unversioned")


class PageLabel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("MIA_TEST", "1")
        web_app = importlib.import_module("MIA.web_app")
        web_app.play_intro_sound = lambda: None
        cls.html = web_app.app.test_client().get("/").get_data(as_text=True)

    def test_about_box_shows_the_label(self):
        """The About box of the chat page shows the build label.

        Example: MIA_VERSION=dev+abc1234 -> <p class="version" id="app-version">dev+abc1234</p> inside <dialog id="about">.
        """
        # Given / When: the page fetched with the label set
        about = self.html[self.html.index('<dialog id="about"'):]
        about = about[:about.index("</dialog>")]
        # Then: the label is in the About box
        self.assertIn('<p class="version" id="app-version">dev+abc1234</p>', about)


class BuildPassesTheTag(unittest.TestCase):
    def test_release_build_labels_with_its_tag(self):
        """deploy/build.sh passes its tag as the build label; the Containerfile turns it into MIA_VERSION.

        Example: build.sh v0.3.0 -> podman build --build-arg MIA_VERSION="v0.3.0".
        """
        # Given / When: the two files
        with open(os.path.join(REPO, "deploy", "build.sh"), encoding="utf-8") as fp:
            build = fp.read()
        with open(os.path.join(REPO, "deploy", "Containerfile"), encoding="utf-8") as fp:
            containerfile = fp.read()
        # Then: the tag goes in, the image keeps it
        self.assertIn('--build-arg MIA_VERSION="$TAG"', build)
        self.assertIn("ARG MIA_VERSION", containerfile)
        self.assertIn("ENV MIA_VERSION=$MIA_VERSION", containerfile)


if __name__ == "__main__":
    unittest.main()
