"""tools/check_core_version.py (G-V4.KOKORO.REPO T-23; REQ-KOK-050, REQ-KOK-051): the edge cases TC-KOK-016 does not run, on small made-up trees.
Run with: python tests/test_core_version_tool.py"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "tools", "check_core_version.py")
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark  # noqa: E402

COMMIT = "a" * 40
PIN = "mia-kokoro @ https://github.com/maldun/MIA-Kokoro/archive/%s.tar.gz\n" % COMMIT
ROW = "| %s | D-7 | 2027-01-01 |\n" % COMMIT
DECIDED = "| D-7 | the move | decided by the owner |\n"


class Tool(unittest.TestCase):
    def check(self, requirements=PIN, record=ROW, log=DECIDED):
        root = tempfile.mkdtemp(prefix="core-version-")
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "specs", "mia"))
        for name, text in (("requirements.txt", requirements), ("specs/mia/core-version.md", record), ("specs/mia/review-log.md", log)):
            if text is not None:
                with open(os.path.join(root, name), "w", encoding="utf-8") as handle:
                    handle.write(text)
        done = subprocess.run([sys.executable, "-I", TOOL, "--root", root], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout

    @mark.req("REQ-KOK-051")
    def test_a_recorded_version_is_clean(self):
        """Example: one pin, its row with D-7 and the log's row D-7 -> exit 0."""
        self.assertEqual(self.check()[0], 0)

    @mark.req("REQ-KOK-051")
    def test_a_version_without_its_record_is_named(self):
        """Example: no row, no record file, a row of another commit, or a decision D-70 where only D-7 is logged -> exit 1, the commit printed."""
        for case in ({"record": "# none yet\n"}, {"record": None}, {"record": ROW.replace(COMMIT, "b" * 40)},
                     {"record": ROW.replace("D-7", "D-70")}, {"log": DECIDED.replace("D-7", "D-70")}, {"log": None}):
            with self.subTest(case=case):
                code, out = self.check(**case)
                self.assertEqual(code, 1, out)
                self.assertIn(COMMIT, out)

    @mark.req("REQ-KOK-050")
    def test_the_dependency_file_names_exactly_one_commit(self):
        """Example: no core line, a branch name instead of a commit, two core lines or no file -> exit 1."""
        for text in ("flask==3.1.3\n", PIN.replace(COMMIT, "main"), PIN + PIN.replace(COMMIT, "b" * 40), None):
            with self.subTest(text=text):
                self.assertEqual(self.check(requirements=text)[0], 1)


if __name__ == "__main__":
    unittest.main()
