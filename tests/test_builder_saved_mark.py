"""V-17 of the G-V4.BUILDER Verify (T-10, A-314): the `proposed` mark of a saved step or connection holds `passage_match`, a deep copy of the
proposal's list, parallel to `passages` (IF-106 v1, REQ-CGB-048). The record is built by hand, so no model and no document are needed.
Run with: python tests/test_builder_saved_mark.py"""
import copy
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "helpers")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import context_builder as cb  # noqa: E402
from markers import mark  # noqa: E402

VERBATIM = {"match": "verbatim", "changes": []}
CHANGED = {"match": "changed", "changes": [{"document": "I", "passage": "i"}, {"document": ".", "passage": ""}]}


def record():
    return {"document": {"name": "a.md", "sha256": "ab" * 32}, "proposals": [
        {"id": "p1", "kind": "item", "name": "Alpha", "passages": ["Alpha is here."], "passage_match": [copy.deepcopy(VERBATIM)]},
        {"id": "p2", "kind": "relation", "source": "Alpha", "relation": "leads_to", "target": "Beta",
         "passages": ["Alpha leads to Beta.", "i see it"], "passage_match": [copy.deepcopy(VERBATIM), copy.deepcopy(CHANGED)]},
    ]}


class SavedMark(unittest.TestCase):
    VERSION = {"version": 1, "header": {"categories": [], "relations": []}, "nodes": [], "edges": []}

    def saved(self, rec):
        return cb.saved_version(self.VERSION, rec, "b1")

    @mark.req("REQ-CGB-048")
    def test_an_item_mark_holds_the_passage_match_parallel_to_the_passages(self):
        """Example: the item of p1 gets passage_match [verbatim] next to its one passage, and original holds it too."""
        rec = record()
        m = self.saved(rec)["nodes"][0]["data"]["proposed"]
        self.assertEqual(m["passage_match"], rec["proposals"][0]["passage_match"])
        self.assertEqual(len(m["passage_match"]), len(m["passages"]))
        self.assertEqual(m["original"]["passage_match"], rec["proposals"][0]["passage_match"])

    @mark.req("REQ-CGB-048")
    def test_a_connection_mark_holds_the_changed_entry_with_its_changes(self):
        """Example: the connection of p2 gets [verbatim, changed with the changes I->i and .->""] for its two passages."""
        rec = record()
        m = self.saved(rec)["edges"][0]["data"]["proposed"]
        self.assertEqual(m["passage_match"], [VERBATIM, CHANGED])
        self.assertEqual(len(m["passage_match"]), len(m["passages"]))
        self.assertEqual(m["original"]["passage_match"], [VERBATIM, CHANGED])

    @mark.req("REQ-CGB-048")
    def test_the_mark_is_a_copy_of_the_record(self):
        """Example: changing the saved entry's changes leaves the record's proposal as it was."""
        rec = record()
        before = copy.deepcopy(rec)
        new = self.saved(rec)
        for m in (new["nodes"][0]["data"]["proposed"], new["edges"][0]["data"]["proposed"]):
            m["passage_match"][0]["match"] = "changed"
            m["passage_match"].append({"match": "verbatim", "changes": []})
        new["edges"][0]["data"]["proposed"]["passage_match"][1]["changes"].clear()
        self.assertEqual(rec, before)


if __name__ == "__main__":
    unittest.main()
