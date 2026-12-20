"""The migration command (N-3.1 T-05, file side) and the library export and seed commands (T-04): each direction is one command. Run with: python tests/test_migrate.py"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))

import migrate                                    # noqa: E402
from markers import mark                          # noqa: E402
from mia_storage import Storage                       # noqa: E402
from storage_files import FileBackend             # noqa: E402

from test_storage_copy import LOOKUP, tree        # noqa: E402


class Migrate(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.base, True)
        self.data, self.db = os.path.join(self.base, "data"), os.path.join(self.base, "db")
        store = Storage(FileBackend(self.data))
        store.put("workflows", "lookup", LOOKUP, "anna")
        store.put("memory", "m", {"text": "t", "source": "chat"}, "anna")
        self.open_db = lambda url: FileBackend(self.db)           # stands in for the PostgreSQL backend until T-06

    def run_command(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = migrate.main(list(argv), open_db=self.open_db)
        return code, out.getvalue()

    @mark.req("REQ-SLY-007")
    def test_files_to_db_and_back_in_one_command_each_gives_identical_files(self):
        """TC-SLY-007 (file side): the data folder, moved and moved back into an empty folder, is identical file by file."""
        code, text = self.run_command("files-to-db", "--data", self.data, "--database-url", "postgresql://x")
        self.assertEqual(code, 0)
        self.assertIn("copied 2", text)
        back = os.path.join(self.base, "back")
        self.assertEqual(self.run_command("db-to-files", "--data", back, "--database-url", "postgresql://x")[0], 0)
        self.assertEqual(tree(back), tree(self.data))

    @mark.req("REQ-SLY-007")
    def test_a_dry_run_writes_nothing_and_a_second_run_copies_nothing(self):
        code, text = self.run_command("files-to-db", "--data", self.data, "--database-url", "x", "--dry-run")
        self.assertEqual((code, os.path.exists(self.db)), (0, False))
        self.assertIn("dry run", text)
        self.run_command("files-to-db", "--data", self.data, "--database-url", "x")
        self.assertIn("copied 0", self.run_command("files-to-db", "--data", self.data, "--database-url", "x")[1])

    @mark.req("REQ-SLY-007")
    def test_a_conflict_is_reported_with_exit_code_1_and_changes_nothing(self):
        other = Storage(FileBackend(self.db))
        other.put("workflows", "lookup", dict(LOOKUP, note="other"), "carl")
        before = tree(self.db)
        code, text = self.run_command("files-to-db", "--data", self.data, "--database-url", "x")
        self.assertEqual(code, 1)
        self.assertIn("conflict", text)
        self.assertEqual(tree(self.db), before)

    @mark.req("REQ-SLY-004", "REQ-SLY-007")
    def test_a_record_that_put_would_refuse_is_named_and_nothing_is_moved(self):
        """Finding F1: files-to-db validates as put does.
        Example: a data folder with a vote of category "mood" gives exit code 1, "refused: votes/v (category ...)" and an empty database."""
        # Given: a vote written into the data folder past the rules
        FileBackend(self.data).append("votes", "v", {"id": "v", "version": 1, "author": "anna", "time": "2026-01-01T00:00:00Z",
                                                     "doc": {"user": "anna", "subject": "m", "category": "mood", "value": 1}})
        # When: the folder is moved
        code, text = self.run_command("files-to-db", "--data", self.data, "--database-url", "x")
        # Then: refused, with the record and the rule, and nothing written
        self.assertEqual(code, 1)
        self.assertIn("refused: votes/v (category", text)
        self.assertIn("nothing was written", text)
        self.assertFalse(os.path.exists(self.db))

    @mark.req("REQ-SLY-007")
    def test_a_file_that_is_no_history_is_one_line_not_a_traceback(self):
        """Finding F-1 of G-V4.VIEW's Deploy: `--data` named MIA's data folder, whose presets/ holds the preset store's plain files.
        Example: data/presets/no.json = {"name": "no", ...} -> exit 1, "refused: presets/no (not_a_history: ...)", nothing written."""
        # Given: a file in the shape of the preset store (one object, not a list of versions) where a table of the store is read
        os.makedirs(os.path.join(self.data, "presets"))
        with open(os.path.join(self.data, "presets", "no.json"), "w", encoding="utf-8") as f:
            f.write('{"name": "no", "description": "shakes the head", "weights": {}, "bones": {}, "tags": [], "updated": "2026-11-26"}')
        # When: the folder is moved, dry and for real
        for dry in (("--dry-run",), ()):
            code, text = self.run_command("files-to-db", "--data", self.data, "--database-url", "x", *dry)
            # Then: one line naming the file and that it is no history, exit 1, nothing written
            self.assertEqual(code, 1, text)
            self.assertEqual(len(text.strip().splitlines()), 1, text)
            self.assertIn("refused: presets/no (not_a_history", text)
            self.assertIn("nothing was written", text)
            self.assertFalse(os.path.exists(self.db))

    @mark.req("REQ-SLY-007")
    def test_the_database_is_closed_after_a_run_and_after_a_refused_one(self):
        """Finding F4 of the verification (the psycopg ResourceWarning): migrate closes the database it opened.
        Example: files-to-db, then db-to-files into a folder with another history (a conflict): the database was closed twice."""
        # Given: a database stand-in that counts close()
        closed = []

        def open_db(url):
            backend = FileBackend(self.db)
            backend.close = lambda: closed.append(url)
            return backend
        self.open_db = open_db
        Storage(FileBackend(os.path.join(self.base, "other"))).put("workflows", "lookup", dict(LOOKUP, note="other"), "carl")
        # When: one run that copies and one that is refused
        self.assertEqual(self.run_command("files-to-db", "--data", self.data, "--database-url", "x")[0], 0)
        self.assertEqual(self.run_command("db-to-files", "--data", os.path.join(self.base, "other"), "--database-url", "y")[0], 1)
        # Then: both closed their database
        self.assertEqual(closed, ["x", "y"])

    @mark.req("REQ-SLY-009")
    def test_library_export_and_seed_are_one_command_each(self):
        """TC-SLY-009 through the command line: the library of a data folder into a folder and from it into an empty data folder."""
        export = os.path.join(self.base, "library")
        self.assertEqual(self.run_command("library-export", "--data", self.data, "--folder", export)[0], 0)
        fresh = os.path.join(self.base, "fresh")
        self.assertEqual(self.run_command("library-seed", "--data", fresh, "--folder", export)[0], 0)
        self.assertEqual(tree(os.path.join(fresh, "workflows")), tree(os.path.join(self.data, "workflows")))
        self.assertFalse(os.path.exists(os.path.join(fresh, "memory")))

    @mark.req("REQ-SLY-009")
    def test_a_dry_run_of_the_library_commands_writes_nothing(self):
        """Finding F8 of the verification: --dry-run was accepted and ignored by library-export and library-seed.
        Example: library-export --dry-run into a new folder prints "dry run: copied 1 records" and the folder does not exist."""
        # Given: an exported library and an empty data folder
        export, fresh = os.path.join(self.base, "library"), os.path.join(self.base, "fresh")
        self.run_command("library-export", "--data", self.data, "--folder", export)
        # When: both commands run dry into places that do not exist yet
        dry_export = self.run_command("library-export", "--data", self.data, "--folder", os.path.join(self.base, "dry"), "--dry-run")
        dry_seed = self.run_command("library-seed", "--data", fresh, "--folder", export, "--dry-run")
        # Then: both say what they would copy and write nothing
        self.assertEqual((dry_export, dry_seed), ((0, "dry run: copied 1 records, skipped 0, added 0 versions\n"),) * 2)
        self.assertFalse(os.path.exists(os.path.join(self.base, "dry")) or os.path.exists(fresh))

    @mark.req("REQ-SLY-007")
    def test_a_missing_source_folder_or_an_unreachable_database_is_one_line_and_exit_code_1(self):
        """Finding F10 of the verification: no traceback and no "copied 0 records" for a typo.
        Example: files-to-db --data /no/such/folder prints "no such folder: /no/such/folder", exit code 1."""
        # Given: a misspelt folder and a database that cannot be reached
        missing = os.path.join(self.base, "dta")

        def unreachable(url):
            raise migrate.CannotOpen("connection refused")
        # When / Then: each is one line with exit code 1, and nothing is created
        for argv in (["files-to-db", "--data", missing, "--database-url", "x"], ["library-export", "--data", missing, "--folder", self.db],
                     ["library-seed", "--data", self.db, "--folder", missing]):
            self.assertEqual(self.run_command(*argv), (1, "no such folder: %s\n" % missing), argv)
        self.open_db = unreachable
        self.assertEqual(self.run_command("files-to-db", "--data", self.data, "--database-url", "x"),
                         (1, "cannot open the database: connection refused\n"))
        self.assertFalse(os.path.exists(self.db))

    @mark.req("REQ-SLY-007")
    def test_the_real_database_opener_turns_a_refused_connection_into_one_line(self):
        """Finding F10: the PostgreSQL side, with psycopg or without it, ends in one line, not a traceback.
        Example: --database-url postgresql://127.0.0.1:1/x gives exit code 1 and "cannot open the database: ..."."""
        # Given / When: a port where nothing listens, through the real opener
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = migrate.main(["files-to-db", "--data", self.data, "--database-url", "postgresql://u:p@127.0.0.1:1/x?connect_timeout=2"])
        # Then: one line
        self.assertEqual(code, 1)
        self.assertTrue(out.getvalue().startswith("cannot open the database: "), out.getvalue())
        self.assertEqual(out.getvalue().count("\n"), 1)

    @mark.req("REQ-SLY-007")
    def test_a_missing_option_or_direction_is_a_usage_error(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            migrate.main(["files-to-db"], open_db=self.open_db)
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            migrate.main(["sideways"], open_db=self.open_db)


if __name__ == "__main__":
    unittest.main()
