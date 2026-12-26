"""TC-DEPS-006: the packages and the pip of the release image (G-V4.DEPS, A-380; REQ-DEPS-012, 013).
The image is named in MIA_DEPS_IMAGE and counts only when its MIA_VERSION names the commit under test (TR-DEPS-003). Build it with:
  podman build --pull=never -f deploy/Containerfile --build-arg MIA_VERSION=dev+$(git rev-parse --short=8 HEAD) -t localhost/mia:deps .
  MIA_DEPS_IMAGE=localhost/mia:deps python tests/acceptance/deps/test_deps_image.py
Skipped, never passed, without the variable or podman. No network in the containers. Protected after the Plan gate."""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from test_deps_files import CORE, REPO, lock, norm  # noqa: E402  (also puts tests/helpers on the path)
from markers import mark                             # noqa: E402

IMAGE = os.environ.get("MIA_DEPS_IMAGE")


def run(*command):
    return subprocess.run(command, capture_output=True, text=True, check=True, timeout=600).stdout


def inside(script):
    return run("podman", "run", "--rm", "--network=none", "--user", "root", "--pull=never", IMAGE, "sh", "-c", script)


@unittest.skipUnless(IMAGE and shutil.which("podman"), "MIA_DEPS_IMAGE is not set or podman is missing")
class Image(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = json.loads(run("podman", "image", "inspect", IMAGE))[0]["Config"]["Env"]
        head = run("git", "-C", REPO, "rev-parse", "HEAD").strip()
        label = next((e.split("=", 1)[1] for e in env if e.startswith("MIA_VERSION=")), "")
        found = re.search(r"[0-9a-f]{7,40}", label)
        if not found or not head.startswith(found.group(0)):
            raise AssertionError(f"the image was not built from the commit under test: MIA_VERSION={label!r}, HEAD {head[:8]}")

    @mark.req("REQ-DEPS-012")
    def test_the_image_holds_the_lock_and_pip(self):
        """TC-DEPS-006 (REQ-DEPS-012): `pip list` of the image equals the lock's names and versions, plus pip.
        Example: an extra `setuptools` or `onnxruntime==1.32.0` against a lock with 1.31.0 is a finding."""
        # Given: the image
        listed = inside("pip list --format=freeze 2>/dev/null")
        # When: its packages are read
        packages = {norm(a): b for a, b in (line.split("==") for line in listed.split() if "==" in line)}
        # Then: the lock and pip; the core has no version in the lock, it is the commit whose archive the lock names (D-1032; A-392)
        self.assertEqual(packages.pop("pip", None), "26.2.2")
        locked = {n: v for n, (v, _) in lock().items()}
        self.assertIsNotNone(packages.pop(CORE, None), "the image holds no " + CORE)
        commit = inside("python -c 'from mia_kokoro import core_commit; print(core_commit())'").strip()
        self.assertTrue(locked.pop(CORE).endswith("/archive/%s.tar.gz" % commit), "the image holds the core of commit %s, not the lock's" % commit)
        self.assertEqual(packages, locked)

    @mark.req("REQ-DEPS-013")
    def test_there_is_one_pip(self):
        """TC-DEPS-006 (REQ-DEPS-013): every pip metadata folder and pip wheel in the image is 26.2.2.
        Example: `ensurepip/_bundled/pip-25.0.1-py3-none-any.whl` is a finding."""
        # Given: the image's files
        found = inside(r"find / -xdev \( -name 'pip-*.dist-info' -o -name 'pip-*.whl' \) 2>/dev/null || true").split()
        # When: the version of each is read from its name
        versions = {re.search(r"/pip-([\d.]+?)(?:\.dist-info|-py)", path).group(1) for path in found}
        # Then: one version
        self.assertEqual(versions, {"26.2.2"}, found)


if __name__ == "__main__":
    unittest.main()
