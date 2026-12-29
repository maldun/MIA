"""
Acceptance test of the `migrate` record of changes (group IF of G-V4.GRAPHSTORE.MIGRATION): TC-RTB-040 (REQ-RTB-040), golden 6 of IF-302 v16
(A-241) and its three broken variants, and the variant without `n` (A-244, V-7b), on the real Record tables. Red until record_tables.py knows the kind `migrate`.

Run with: python tests/acceptance/test_record_changes_migrate.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark          # noqa: E402
import record_tables              # noqa: E402

# golden 6 of IF-302 v16: version 1 of review made by the move from the old workflows/review version 1
GOLDEN_6 = {"graph": "review", "version": 1, "from_version": 0, "kind": "migrate",
            "entries": [{"n": 1, "op": "migrate", "source_table": "workflows", "source_id": "review", "source_version": 1,
                         "source_author": "library", "source_time": "2026-10-28T09:00:00"}]}


class MigrateRecord(unittest.TestCase):
    @mark.req("REQ-RTB-040")
    def test_a_migrate_record_is_accepted_and_a_broken_one_names_its_field(self):
        """TC-RTB-040: golden 6 is valid; without source_version, with from_version 0 on version 2, and with two entries it is rule schema naming
        source_version, from_version and entries.

        Example: validate("graph_changes", golden 6) -> None; with two entries -> {"rule": "schema", "detail": "entries"}.
        """
        # Given: golden 6 and its three variants
        entry = GOLDEN_6["entries"][0]
        no_source_version = dict(GOLDEN_6, entries=[{k: v for k, v in entry.items() if k != "source_version"}])
        zero_on_two = dict(GOLDEN_6, version=2)
        two_entries = dict(GOLDEN_6, entries=[entry, dict(entry, n=2)])
        # When: each is validated
        answers = [record_tables.validate("graph_changes", doc) for doc in (GOLDEN_6, no_source_version, zero_on_two, two_entries)]
        # Then: golden 6 gives None
        self.assertIsNone(answers[0])
        # And: the variants give schema with source_version, from_version, entries
        self.assertEqual(answers[1:], [{"rule": "schema", "detail": "source_version"}, {"rule": "schema", "detail": "from_version"},
                                       {"rule": "schema", "detail": "entries"}])

    @mark.req("REQ-RTB-040")
    def test_a_migrate_entry_without_its_number_names_n(self):
        """TC-RTB-040 (A-244, V-7b): golden 6 with the entry's `n` left out is rule schema naming n.

        Example: validate("graph_changes", golden 6 without n) -> {"rule": "schema", "detail": "n"}.
        """
        # Given: golden 6 whose one entry has no n
        entry = {k: v for k, v in GOLDEN_6["entries"][0].items() if k != "n"}
        # When: it is validated
        answer = record_tables.validate("graph_changes", dict(GOLDEN_6, entries=[entry]))
        # Then: schema with n
        self.assertEqual(answer, {"rule": "schema", "detail": "n"})


if __name__ == "__main__":
    unittest.main()
