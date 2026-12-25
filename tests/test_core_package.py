"""The core as MIA gets it (G-V4.KOKORO.REPO T-21, T-23; REQ-KOK-050, HR-011): the installed package, its schema files, its packages and the roots an agent
hands in. How the core's own folder builds and installs is checked in MIA-Kokoro. Run with: python tests/test_core_package.py"""
import filecmp
import hashlib
import importlib.metadata
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from core_path import CORE  # noqa: E402
from markers import mark  # noqa: E402

# what an agent does with the installed core alone: its own root with one skill folder, a scripted model, one build
AGENT = '''
import os, sys
import mia_kokoro
from mia_kokoro import kokoro_setup, storage_postgres_constants
assert not any(os.path.abspath(p) == sys.argv[1] for p in sys.path), "MIA on the path"
assert not mia_kokoro.__file__.startswith(sys.argv[1] + os.sep), mia_kokoro.__file__
os.makedirs("skills"); os.makedirs("library")
services = kokoro_setup.build({"data_dir": "data", "skills_dir": "skills", "library_dir": "library"}, model=object())
assert os.path.isdir(os.path.join(os.getcwd(), "data")), "the root is not the working folder"
print(sorted(n for n in os.listdir(storage_postgres_constants.SCHEMA_DIR) if n.endswith(".sql")))
'''


class Installed(unittest.TestCase):
    @mark.req("REQ-KOK-050")
    def test_the_installed_core_needs_the_packages_of_requirements_core(self):
        """Given requirements-core.txt, When the installed core's metadata is read, Then its dependencies are the same pins."""
        with open(os.path.join(REPO, "requirements-core.txt"), encoding="utf-8") as fp:
            pins = [line.split("#")[0].strip() for line in fp if line.split("#")[0].strip()]
        self.assertEqual(sorted(importlib.metadata.requires("mia-kokoro")), sorted(pins))

    @mark.req("REQ-SLY-011")
    def test_the_stack_gets_the_schema_of_the_core(self):
        """Given the installed core's schema files, When deploy/db is compared, Then it holds the same files byte for byte."""
        ours, theirs = os.path.join(CORE, "schema"), os.path.join(REPO, "deploy", "db")
        names = sorted(n for n in os.listdir(ours) if n.endswith(".sql"))
        self.assertTrue(names)
        self.assertEqual(names, sorted(n for n in os.listdir(theirs) if n.endswith(".sql")))
        self.assertEqual(filecmp.cmpfiles(ours, theirs, names, shallow=False), (names, [], []))

    @mark.req("REQ-KOK-050")
    def test_an_agent_builds_on_the_installed_core_with_no_file_of_mia(self):
        """Given the installed core, When an agent builds its services in an empty folder, Then it works, with the schema as package data."""
        work = tempfile.mkdtemp(prefix="kok-pkg-")
        self.addCleanup(shutil.rmtree, work, True)
        done = subprocess.run([sys.executable, "-I", "-c", AGENT, REPO], cwd=work, capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        self.assertEqual(done.stdout.splitlines(), ["['001_records.sql']"])


class Roots(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="kok-root-")
        self.addCleanup(shutil.rmtree, self.root, True)

    @mark.req("REQ-KOK-050")
    def test_a_relative_input_reference_is_read_below_the_root_handed_in(self):
        """Given a file below an agent's root, When a relative reference is read with that root, Then its text is returned."""
        from mia_kokoro.harness_suite import read_reference

        with open(os.path.join(self.root, "in.txt"), "w", encoding="utf-8") as fp:
            fp.write("hello")
        ref = {"path": "in.txt", "sha256": hashlib.sha256(b"hello").hexdigest()}
        self.assertEqual(read_reference(ref, "c1", self.root), "hello")

    @mark.req("REQ-KOK-050")
    def test_the_core_and_its_harness_keep_the_root_handed_in(self):
        """Given a Core made with a root, When a Harness is made on it, Then the harness reads below the same root."""
        from mia_kokoro.core import Core
        from mia_kokoro.harness import Harness
        from mia_kokoro.library import Library

        library = Library(os.path.join(self.root, "library"), None, os.path.join(self.root, "library.sqlite"))
        core = Core(os.path.join(self.root, "skills"), library, os.path.join(self.root, "runs"), root=self.root)
        self.assertEqual(core.root, self.root)
        self.assertEqual(Harness(core).root, self.root)

    @mark.req("REQ-KOK-050")
    def test_the_core_looks_for_no_folder_above_its_package(self):
        """Given the core's modules, When searched, Then none takes the parent of its own folder (MIA hands her root in)."""
        above = re.compile(r"dirname\(\s*(os\.path\.)?dirname\(\s*os\.path\.abspath\(__file__\)|dirname\((here|package)\)|path\.dirname\(HERE\)")
        found, read = [], 0
        for folder, _, files in os.walk(CORE):
            for name in files:
                if name.endswith(".py"):
                    read += 1
                    with open(os.path.join(folder, name), encoding="utf-8") as fp:
                        if above.search(fp.read()):
                            found.append(name)
        self.assertGreater(read, 50)
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
