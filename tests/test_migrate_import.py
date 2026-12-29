"""The command import of migrate.py (G-V4.GRAPHSTORE.MIGRATION T-03). Run with: python tests/test_migrate_import.py"""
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
from graph_model import GraphModel        # noqa: E402
from mia_storage import Storage               # noqa: E402
from storage_files import FileBackend     # noqa: E402


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = migrate.main(list(argv))
    return code, out.getvalue().splitlines()


class ImportCommand(unittest.TestCase):
    def setUp(self):
        self.data = tempfile.mkdtemp(prefix="migrate-import-")
        self.addCleanup(shutil.rmtree, self.data, True)

    @mark.req("REQ-WFM-216", "REQ-WFM-217")
    def test_the_first_import_saves_and_the_second_says_unchanged(self):
        """Example: import verify_claim --data D -> exit 0 "verify_claim: saved verify.single@1 version 1"; again -> "verify_claim: unchanged verify.single@1 version 1"."""
        # Given an empty data folder
        # When the import runs twice
        first = run("import", "verify_claim", "--data", self.data)
        second = run("import", "verify_claim", "--data", self.data)
        # Then the first saves version 1 and the second adds nothing
        self.assertEqual(first, (0, ["verify_claim: saved verify.single@1 version 1"]))
        self.assertEqual(second, (0, ["verify_claim: unchanged verify.single@1 version 1"]))

    @mark.req("REQ-WFM-218")
    def test_a_changed_graph_is_listed_and_saved_only_with_yes(self):
        """Example: stored verify.single@1 with a changed description -> exit 1, "verify_claim: differs ..." and "  graph verify.single@1 changed: description"; with --yes -> saved version 3."""
        # Given the imported graph, changed by hand in a second version
        run("import", "verify_claim", "--data", self.data)
        store = GraphModel(Storage(FileBackend(self.data)), "owner")
        changed = dict(store.read_graph("verify.single@1"), description="edited by hand")
        self.assertTrue(store.save_graph(changed).saved)
        # When the import runs without and with --yes
        listed = run("import", "verify_claim", "--data", self.data)
        agreed = run("import", "verify_claim", "--yes", "--data", self.data)
        # Then the first lists the difference and saves nothing, the second saves version 3
        self.assertEqual(listed[0], 1)
        self.assertEqual(listed[1][0], "verify_claim: differs from verify.single@1 version 2, nothing saved (--yes saves it)")
        self.assertIn("  graph verify.single@1 changed: description", listed[1])
        self.assertEqual(agreed, (0, ["verify_claim: saved verify.single@1 version 3"]))

    @mark.req("REQ-WFM-221")
    def test_a_user_interface_skill_is_refused_and_the_others_still_run(self):
        """Example: import chat verify_claim --data D -> exit 1, "chat: refused, chat stays on the old runner until G-V4.GRAPHAPI.SWITCH", verify_claim saved."""
        # Given an empty data folder
        # When chat and verify_claim are imported in one call
        code, lines = run("import", "chat", "verify_claim", "--data", self.data)
        # Then chat is refused, verify_claim saved, and the exit code says that one was refused
        self.assertEqual(code, 1)
        self.assertEqual(lines, ["chat: refused, chat stays on the old runner until G-V4.GRAPHAPI.SWITCH", "verify_claim: saved verify.single@1 version 1"])

    def test_import_needs_a_skill(self):
        """Example: import --data D -> usage error (exit 2)."""
        # Given an empty data folder
        # When import runs without a skill
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
            run("import", "--data", self.data)
        # Then argparse stops with exit 2
        self.assertEqual(stop.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
