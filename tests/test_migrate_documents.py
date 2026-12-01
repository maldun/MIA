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

    def test_retire_with_a_report_it_cannot_read_says_so_in_one_line(self):
        """Example: retire --report <missing> or <not JSON> -> exit 1, one line "refused: cannot read the report <path>: ..."; the old rows stay (V-8)."""
        # Given a path that does not exist and a report file that is not JSON
        missing = os.path.join(self.data, "no-such-report.json")
        broken = os.path.join(self.data, "broken.json")
        with open(broken, "w", encoding="utf-8") as f:
            f.write("{not json")
        before = ms.old_rows(FileBackend(self.data))
        # When retire runs with each
        answers = [run("retire", "--report", path, "--data", self.data) for path in (missing, broken)]
        # Then exit 1 and one line naming the report, and every old row is still there
        for (code, lines), path in zip(answers, (missing, broken)):
            self.assertEqual((code, len(lines)), (1, 1))
            self.assertTrue(lines[0].startswith("refused: cannot read the report %s: " % path), lines[0])
        self.assertEqual(ms.old_rows(FileBackend(self.data)), before)

    def test_retire_with_a_report_without_fingerprint_says_so_in_one_line(self):
        """Example: retire --report <{"kind": "real", "moved": ["g"]}> -> exit 1, ["refused: cannot read the report <path>: no fingerprint"];
        the old rows stay (R-2, D-580)."""
        # Given a hand-edited real-move report that lacks its fingerprint
        report = os.path.join(self.data, "no-fingerprint.json")
        with open(report, "w", encoding="utf-8") as f:
            f.write('{"kind": "real", "moved": ["g"]}')
        before = ms.old_rows(FileBackend(self.data))
        # When retire runs with it
        code, lines = run("retire", "--report", report, "--data", self.data)
        # Then exit 1 and exactly the one line, and every old row is still there
        self.assertEqual((code, lines), (1, ["refused: cannot read the report %s: no fingerprint" % report]))
        self.assertEqual(ms.old_rows(FileBackend(self.data)), before)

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


class LibraryOnFilesGraphsInTheDatabase(unittest.TestCase):
    """A-243, D-577: --data together with --database-url = the library on files, the stored graphs in the database (here a second files store
    stands in for the database through open_db)."""

    def setUp(self):
        self.data, self.db = (tempfile.mkdtemp(prefix=p) for p in ("migrate-lib-", "migrate-db-"))
        for folder in (self.data, self.db):
            self.addCleanup(shutil.rmtree, folder, True)
        ms.review_store(FileBackend(self.data))
        self.opened = []

    def open_db(self, url):
        self.opened.append(url)
        return FileBackend(self.db)

    def run_both(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = migrate.main(list(argv) + ["--data", self.data, "--database-url", "postgresql://db/mia"], open_db=self.open_db)
        return code, out.getvalue().splitlines()

    @mark.req("REQ-WFM-229", "REQ-WFM-231")
    def test_the_move_saves_into_the_database_and_retire_removes_on_files(self):
        """Example: move-documents --real --data D --database-url U -> review stored in U, not in D; retire --report R -> workflows of D empty, U as before."""
        # Given the old review in the data folder and an empty database
        # When the real move runs on both
        code, _ = self.run_both("move-documents", "--real")
        # Then the stored review is in the database and the data folder holds no graph
        self.assertEqual((code, FileBackend(self.db).ids("graphs"), FileBackend(self.data).ids("graphs")), (0, ["review"], []))
        # When retire runs with the real report
        folder = os.path.join(self.data, "reports", "migration")
        real = os.path.join(folder, next(n for n in os.listdir(folder) if n.endswith("-real.json")))
        before = sorted(FileBackend(self.db).ids("graphs"))
        done = self.run_both("retire", "--report", real)
        # Then the old row is gone from the data folder and the database is as it was
        self.assertEqual((done[0], FileBackend(self.data).ids("workflows"), sorted(FileBackend(self.db).ids("graphs"))), (0, [], before))
        self.assertEqual(self.opened, ["postgresql://db/mia", "postgresql://db/mia"])

    @mark.req("REQ-WFM-230")
    def test_the_trial_copies_both_stores(self):
        """Example: move-documents --trial --data D --database-url U, U holding g1 -> the trial store holds review and g1; D and U unchanged."""
        # Given a stored graph in the database
        ms.stored(FileBackend(self.db), ms.simple_graph("g1", "one"))
        # When the trial runs on both
        code, lines = self.run_both("move-documents", "--trial")
        copy = lines[0].split(": ", 1)[1]
        self.addCleanup(shutil.rmtree, copy, True)
        # Then the trial store holds both, and the two stores are as before
        self.assertEqual((code, sorted(FileBackend(copy).ids("graphs"))), (0, ["g1", "review"]))
        self.assertEqual((FileBackend(self.data).ids("graphs"), FileBackend(self.db).ids("graphs")), ([], ["g1"]))


if __name__ == "__main__":
    unittest.main()
