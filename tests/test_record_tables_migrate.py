"""The `migrate` record of changes of G-V4.GRAPHSTORE.MIGRATION T-01 (IF-302 v16, A-241). Run with: python tests/test_record_tables_migrate.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark      # noqa: E402
from record_tables import validate      # noqa: E402

ENTRY = {"n": 1, "op": "migrate", "source_table": "context_graphs", "source_id": "ctx", "source_version": 3, "source_author": "mia",
         "source_time": "2026-10-28T09:00:00"}
RECORD = {"graph": "ctx", "version": 3, "from_version": 2, "kind": "migrate", "entries": [ENTRY]}


class MigrateRecord(unittest.TestCase):
    @mark.req("REQ-RTB-040")
    def test_each_bad_entry_value_names_its_field(self):
        """Example: source_table "graphs" -> {"rule": "schema", "detail": "source_table"}; source_version True -> detail source_version."""
        # Given a valid migrate record and bad values for each entry field
        bad = (("op", "restore"), ("source_table", "graphs"), ("source_id", ""), ("source_author", None), ("source_version", 0),
               ("source_version", True), ("source_version", 1.0), ("source_time", 5))
        # When each bad value is validated
        # Then the valid record passes and each bad one names its field
        self.assertIsNone(validate("graph_changes", RECORD))
        for field, value in bad:
            entry = dict(ENTRY, **{field: value})
            self.assertEqual(validate("graph_changes", dict(RECORD, entries=[entry])), {"rule": "schema", "detail": field}, (field, value))

    @mark.req("REQ-RTB-040")
    def test_a_migrate_record_without_entries_or_with_a_non_mapping_entry_is_refused(self):
        """Example: entries [] -> detail entries; entries ["x"] -> detail entries."""
        # Given a migrate record with no entry and one with a text entry
        # When they are validated
        # Then both name entries
        self.assertEqual(validate("graph_changes", dict(RECORD, entries=[])), {"rule": "schema", "detail": "entries"})
        self.assertEqual(validate("graph_changes", dict(RECORD, entries=["x"])), {"rule": "schema", "detail": "entries"})

    @mark.req("REQ-RTB-040")
    def test_from_version_zero_only_on_version_one(self):
        """Example: an editor record of version 1 from 0 is valid (v16 allows 0 on version 1 for every kind); from -1 is refused."""
        # Given records with from_version 0 and -1
        editor = {"graph": "g", "version": 1, "from_version": 0, "kind": "editor", "entries": []}
        # When they are validated
        # Then 0 on version 1 passes, -1 does not
        self.assertIsNone(validate("graph_changes", editor))
        self.assertEqual(validate("graph_changes", dict(editor, from_version=-1)), {"rule": "schema", "detail": "from_version"})


if __name__ == "__main__":
    unittest.main()
