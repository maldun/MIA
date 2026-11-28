"""The commands move-documents and retire of migrate.py (G-V4.GRAPHSTORE.MIGRATION T-02). Run with: python tests/test_migrate_documents.py"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                  # noqa: E402
import migrate                            # noqa: E402
import migration_stores as ms             # noqa: E402
from storage_files import FileBackend     # noqa: E402


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = migrate.main(list(argv))
    return code, out.getvalue().splitlines()


class Commands(unittest.TestCase):
    def setUp(self):
        self.data = tempfile.mkdtemp(prefix="migrate-docs-")
        self.addCleanup(shutil.rmtree, self.data, True)
        ms.review_store(FileBackend(self.data))

    @mark.req("REQ-WFM-209", "REQ-WFM-210")
    def test_the_trial_prints_the_report_and_leaves_the_source(self):
        """Example: move-documents --trial --data D -> exit 0, the row of review, the report files in D/reports/migration; workflows/review unchanged."""
        # Given a data folder with the old review
        before = ms.old_rows(FileBackend(self.data))
        # When the trial command runs
        code, lines = run("move-documents", "--trial", "--data", self.data)
        self.addCleanup(shutil.rmtree, lines[0].split(": ", 1)[1], True)
        # Then it moved on the copy, printed the row and wrote both report files
        self.assertEqual(code, 0)
        self.assertIn("review: steps 17/17, connections 16/16, versions 1/1, differences none", lines)
        self.assertEqual(sorted(n.rsplit("-", 1)[1] for n in os.listdir(os.path.join(self.data, "reports", "migration"))), ["trial.json", "trial.txt"])
        # And the source is as before and has no stored graph
        self.assertEqual((ms.old_rows(FileBackend(self.data)), FileBackend(self.data).ids("graphs")), (before, []))

    @mark.req("REQ-WFM-213", "REQ-WFM-214")
    def test_retire_refuses_a_trial_report_and_removes_with_the_real_one(self):
        """Example: retire --report <trial.json> -> exit 1 "refused: not a real-move report ..."; with <real.json> -> exit 0, no old row."""
        # Given a trial and a real move of the folder
        _, lines = run("move-documents", "--trial", "--data", self.data)
        self.addCleanup(shutil.rmtree, lines[0].split(": ", 1)[1], True)
        code, _ = run("move-documents", "--real", "--data", self.data)
        self.assertEqual(code, 0)
        folder = os.path.join(self.data, "reports", "migration")
        trial, real = (os.path.join(folder, next(n for n in os.listdir(folder) if n.endswith(k))) for k in ("-trial.json", "-real.json"))
        # When retire runs with each report
        refused = run("retire", "--report", trial, "--data", self.data)
        done = run("retire", "--report", real, "--data", self.data)
        # Then the trial report is refused and the real one removes the old row after an archive beside the reports
        self.assertEqual((refused[0], refused[1][0].startswith("refused: not a real-move report")), (1, True))
        self.assertEqual((done[0], done[1][-1]), (0, "removed 1 old records: workflows/review"))
        self.assertEqual((FileBackend(self.data).ids("workflows"), any(n.endswith("-archive.json") for n in os.listdir(folder))), ([], True))

    @mark.req("REQ-WFM-209")
    def test_move_documents_needs_one_mode(self):
        """Example: move-documents --data D without --trial or --real -> a usage error (exit 2)."""
        # Given a data folder
        # When move-documents runs without a mode
        # Then argparse stops it
        with self.assertRaises(SystemExit) as stop, contextlib.redirect_stderr(io.StringIO()):
            migrate.main(["move-documents", "--data", self.data])
        self.assertEqual(stop.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
