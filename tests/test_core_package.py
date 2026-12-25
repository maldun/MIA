"""The core installs on its own (G-V4.KOKORO.REPO T-21; REQ-KOK-050, HR-011): its project file, its package data, the version it reports
and the roots an agent hands in. The install goes into a temporary folder from a copy of `mia_kokoro/` alone; the third-party packages are those of
the test environment, so no network is used.
Run with: python tests/test_core_package.py"""
import filecmp
import hashlib
import inspect
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CORE = os.path.join(REPO, "mia_kokoro")
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark  # noqa: E402

# what an agent does with the installed core alone: its own root with one skill, a scripted model, one run and one stored record
AGENT = '''
import os, sys
sys.path.insert(0, sys.argv[1])
import mia_kokoro
from mia_kokoro import kokoro_setup, storage, storage_postgres_constants
assert mia_kokoro.__file__.startswith(sys.argv[1]), mia_kokoro.__file__
assert not any(os.path.abspath(p) == sys.argv[2] for p in sys.path), "MIA on the path"
os.makedirs("skills"); os.makedirs("library")
services = kokoro_setup.build({"data_dir": "data", "skills_dir": "skills", "library_dir": "library"}, model=object())
assert os.path.isdir(os.path.join(os.getcwd(), "data")), "the root is not the working folder"
print(sorted(n for n in os.listdir(storage_postgres_constants.SCHEMA_DIR) if n.endswith(".sql")))
print(mia_kokoro.core_commit())
'''


def run(*args, **kwargs):
    done = subprocess.run(list(args), capture_output=True, text=True, timeout=300, **kwargs)
    if done.returncode != 0:
        raise AssertionError("%s\n%s%s" % (" ".join(args), done.stdout, done.stderr))
    return done.stdout


def install(source, target):
    run(sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--no-build-isolation", "--no-index", "--target", target, source)


class ProjectFile(unittest.TestCase):
    @mark.req("REQ-KOK-050")
    def test_the_project_file_names_the_packages_of_requirements_core(self):
        """Given requirements-core.txt, When the core's project file is read, Then its dependencies are the same pins and it builds with setuptools."""
        with open(os.path.join(CORE, "pyproject.toml"), "rb") as fp:
            project = tomllib.load(fp)
        with open(os.path.join(REPO, "requirements-core.txt"), encoding="utf-8") as fp:
            pins = [line.strip() for line in fp if line.strip() and not line.startswith("#")]
        self.assertEqual(project["project"]["name"], "mia-kokoro")
        self.assertEqual(sorted(project["project"]["dependencies"]), sorted(pins))
        self.assertEqual(project["build-system"]["build-backend"], "setuptools.build_meta")

    @mark.req("REQ-SLY-011")
    def test_the_stack_gets_the_schema_of_the_core(self):
        """Given the core's schema files, When deploy/db is compared, Then it holds the same files byte for byte."""
        ours, theirs = os.path.join(CORE, "schema"), os.path.join(REPO, "deploy", "db")
        names = sorted(n for n in os.listdir(ours) if n.endswith(".sql"))
        self.assertEqual(names, sorted(n for n in os.listdir(theirs) if n.endswith(".sql")))
        self.assertEqual(filecmp.cmpfiles(ours, theirs, names, shallow=False), (names, [], []))


class Installed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.mkdtemp(prefix="kok-pkg-")
        cls.addClassCleanup(shutil.rmtree, cls.work, True)
        source = os.path.join(cls.work, "source")
        shutil.copytree(CORE, source, ignore=shutil.ignore_patterns("__pycache__"))
        cls.plain = os.path.join(cls.work, "plain")
        install(source, cls.plain)
        # the same folder as the source archive of one commit (D-1037)
        repo = os.path.join(cls.work, "repo")
        shutil.copytree(source, repo, ignore=shutil.ignore_patterns("build", "*.egg-info"))
        git = ("git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false")
        run(*git, "init", "-q")
        run(*git, "add", "-A")
        run(*git, "commit", "-q", "-m", "core")
        cls.commit = run(*git, "rev-parse", "HEAD").strip()
        archive = os.path.join(cls.work, cls.commit + ".tar.gz")
        run(*git, "archive", "--prefix=core/", "-o", archive, "HEAD")
        cls.archived = os.path.join(cls.work, "archived")
        install(archive, cls.archived)

    def agent(self, target):
        cwd = tempfile.mkdtemp(dir=self.work)
        return run(sys.executable, "-I", "-c", AGENT, target, REPO, cwd=cwd).splitlines()

    @mark.req("REQ-KOK-050")
    def test_an_agent_builds_on_the_installed_core_with_no_file_of_mia(self):
        """Given the core installed from a copy of its folder, When an agent builds its services, Then it works, with the schema as package data and no commit to report."""
        self.assertEqual(self.agent(self.plain), ["['001_records.sql']", "None"])

    @mark.req("REQ-KOK-050")
    def test_the_core_installed_from_the_archive_of_a_commit_reports_that_commit(self):
        """Given the source archive of one commit, When the core is installed from it, Then core_commit() is that commit."""
        self.assertEqual(self.agent(self.archived)[1], self.commit)

    @mark.req("REQ-KOK-050")
    def test_a_folder_that_is_not_installed_reports_no_commit(self):
        """Given mia_kokoro inside MIA (not an installed distribution), When asked, Then there is no commit, also in an archive of MIA."""
        import mia_kokoro

        self.assertIsNone(mia_kokoro.core_commit())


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
        found = []
        for folder, _, files in os.walk(CORE):
            for name in files:
                if name.endswith(".py"):
                    with open(os.path.join(folder, name), encoding="utf-8") as fp:
                        if above.search(fp.read()):
                            found.append(name)
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
