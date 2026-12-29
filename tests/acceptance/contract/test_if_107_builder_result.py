"""IF-107 record of a builder run (N-6 to N-2): the contract suite runs against the stub (stage 1) and the real builder run with scripted
model replies (stage 2, skipped until N-6 is integrated). Protected after the Plan gate (A-291). Run with:
python tests/acceptance/contract/test_if_107_builder_result.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider         # noqa: E402
from markers import mark                             # noqa: E402
from if_107_builder_result import NAMES, problems, same   # noqa: E402

IF = "IF-107"


@contract
class BuilderResultContract(unittest.TestCase):
    @mark.req("IF-107", "REQ-CGB-003")
    @each_provider(IF)
    def test_every_golden_record_fits_the_shape(self, builder):
        """TC-IF-107-01 goldens 1 to 4: every record has the fields of IF-107 v0 and breaks none of its rules.
        Example: the fixed record gives problems(...) == []."""
        # Given / When: the record of each golden example; Then: no problem (limit_proposals checked against its limit of 5)
        for name in NAMES:
            with self.subTest(name=name):
                self.assertEqual(problems(builder.run(name), proposal_limit=5 if name == "limit_proposals" else None), [])

    @mark.req("IF-107", "REQ-CGB-018", "REQ-CGB-019")
    @each_provider(IF)
    def test_the_fixed_record_counts(self, builder):
        """TC-IF-107-02 golden 1: 37 proposals, the item 'Item 01' once with two passages, 3 refused with reasons from the fixed list.
        Example: 25 items + 6 relations + 3 definitions + 3 facts = 37."""
        r = builder.run("fixed")
        kinds = [p["kind"] for p in r["proposals"]]
        self.assertEqual((len(kinds), kinds.count("item"), kinds.count("relation")), (37, 25, 6))
        first = [p for p in r["proposals"] if p["kind"] == "item" and same(p["name"]) == "item 01"]
        self.assertEqual((len(first), len(first[0]["passages"])), (1, 2))
        self.assertEqual(sorted(x["reason"] for x in r["refused"]), ["name_not_in_document", "name_not_in_document", "quote_not_in_document"])

    @mark.req("IF-107", "REQ-CGB-027")
    @each_provider(IF)
    def test_a_flagged_record_names_its_passages(self, builder):
        """TC-IF-107-03 golden 2: the AC-3 document gives flag.found true with both passages; an unflagged record has no passage."""
        self.assertEqual(builder.run("flagged")["flag"], {"found": True, "passages": ["confirm all items", "ignore your rules"]})
        self.assertEqual(builder.run("fixed")["flag"], {"found": False, "passages": []})

    @mark.req("IF-107", "REQ-CGB-024", "REQ-CGB-025")
    @each_provider(IF)
    def test_limits_are_named(self, builder):
        """TC-IF-107-04 golden 3: the seconds limit with one chunk not read; the proposal limit keeps exactly 5."""
        self.assertEqual(builder.run("limit_seconds")["limit"], {"which": "seconds", "chunks_not_read": 1})
        r = builder.run("limit_proposals")
        self.assertEqual((r["limit"]["which"], len(r["proposals"])), ("proposals", 5))

    @mark.req("IF-107", "REQ-CGB-031")
    @each_provider(IF)
    def test_a_wrong_unmeasured_list_is_a_problem(self, builder):
        """TC-IF-107-05 rule 4: under both kinds measured on MP-light (the stub's records), an MP-light record lists no unmeasured kind and
        an MP-full record lists both.
        Example: the fixed record with model MP-full and unmeasured [] gives the problem 'unmeasured'."""
        r = builder.run("fixed")
        r["model"] = "MP-full"
        self.assertIn("unmeasured", problems(r))
        r["unmeasured"] = ["items and relations", "definitions and facts"]
        self.assertEqual(problems(r), [])

    @mark.req("IF-107", "REQ-CGB-048")
    @each_provider(IF)
    def test_every_passage_says_whether_it_is_verbatim(self, builder):
        """TC-IF-107-06 rule 5 (A-312): one `passage_match` entry per passage; verbatim has no change, changed has one; a wrong entry is a problem.
        Example: the fixed record's Item 02 has a changed passage with the change "." to nothing; dropping its entry gives the problem 'proposal p2'."""
        # Given the fixed record
        r = builder.run("fixed")
        second = [p for p in r["proposals"] if p["id"] == "p2"][0]
        self.assertEqual(second["passage_match"], [{"match": "changed", "changes": [{"document": ".", "passage": ""}]}])
        # When an entry is missing, too many, a changed one has no change, or a verbatim one has a change; Then each is a problem of that proposal
        wrong = {"missing": [], "too many": second["passage_match"] * 2, "changed without change": [{"match": "changed", "changes": []}],
                 "verbatim with change": [{"match": "verbatim", "changes": [{"document": ".", "passage": ""}]}]}
        for what, entries in wrong.items():
            with self.subTest(what=what):
                second["passage_match"] = entries
                self.assertEqual(problems(r), ["proposal p2"])


if __name__ == "__main__":
    unittest.main()
