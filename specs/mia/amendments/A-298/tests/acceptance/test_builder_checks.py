"""Acceptance tests of the builder's checks, refusals, duplicates and the record of a run (G-V4.BUILDER, A-292, protected after the plan gate):
TC-CGB-013 to TC-CGB-019, TC-CGB-003 (record fields). Scripted model (TR-BUILDER-003). Red until `context_builder` exists.
Run with: python tests/acceptance/test_builder_checks.py"""
import unittest

from builder_common import RecordingModel, builder
from markers import mark
import builder_fixtures as fx
from if_107_builder_result import problems

DOC = ("Knowledge graph data is kept in Knowledge graphs. Large Language Models (LLMs) read text. A citation is a reference to a source. "
       "Peer review checks a paper. The paper is then published.")


class Checks(unittest.TestCase):
    @mark.req("REQ-CGB-014")
    def test_a_name_must_occur_in_the_document(self):
        """TC-CGB-013: "Zorblax" is refused name_not_in_document; "knowledge  Graph", "knowledge-graphs" and "LLMs" are accepted under the
        spike's name comparison (D-872).
        Example: check({"kind": "item", "name": "LLMs", "quote": ...}, DOC) is None."""
        # Given the document DOC and the four names of the scenario
        cb = builder()
        q = "Large Language Models (LLMs) read text."
        cases = [("Zorblax", "name_not_in_document"), ("knowledge  Graph", None), ("knowledge-graphs", None), ("LLMs", None)]
        for name, want in cases:
            # When the check step checks each name with a quote of the document
            with self.subTest(name=name):
                quote = "Knowledge graph data is kept in Knowledge graphs." if "nowledge" in name else q
                # Then only Zorblax is refused, name_not_in_document
                self.assertEqual(cb.check({"kind": "item", "name": name, "quote": quote}, DOC), want)

    @mark.req("REQ-CGB-015")
    def test_a_definition_or_fact_must_quote_the_document(self):
        """TC-CGB-014: one changed word is refused quote_not_in_document; the exact sentence and the sentence with other case and
        punctuation are accepted.
        Example: "A citation is a reference to a book." gives quote_not_in_document."""
        # Given DOC and three quotes: one changed word, the exact sentence, other case and punctuation
        cb = builder()
        for quote, want in (("A citation is a reference to a book.", "quote_not_in_document"), ("A citation is a reference to a source.", None),
                            ("a citation is a reference, to a source", None)):
            # When the check step checks each quote; Then only the changed word is refused
            with self.subTest(quote=quote):
                self.assertEqual(cb.check({"kind": "fact", "statement": "x", "quote": quote}, DOC), want)
        self.assertEqual(cb.check({"kind": "definition", "term": "citation", "definition": "x", "quote": "A citation is a reference to a source."}, DOC), None)

    @mark.req("REQ-CGB-016")
    def test_an_items_quote_must_be_a_passage_holding_its_name(self):
        """TC-CGB-015: a quote that is no passage gives quote_not_in_document; a quote without the name gives quote_without_name.
        Example: check({"kind": "item", "name": "Peer review", "quote": "Peer review is fun."}, DOC) == "quote_not_in_document"."""
        # Given DOC and the item Peer review
        cb = builder()
        # When its quote is no passage; Then quote_not_in_document
        self.assertEqual(cb.check({"kind": "item", "name": "Peer review", "quote": "Peer review is fun."}, DOC), "quote_not_in_document")
        # When its quote lacks its name; Then quote_without_name
        self.assertEqual(cb.check({"kind": "item", "name": "Peer review", "quote": "A citation is a reference to a source."}, DOC), "quote_without_name")

    @mark.req("REQ-CGB-017")
    def test_both_ends_of_a_relation_in_its_quote(self):
        """TC-CGB-016: both ends in the quote pass; an end only in the next sentence gives relation_ends_not_near_quote (D-872).
        Example: "citation" about "Peer review" with the quote "A citation is a reference to a source." gives relation_ends_not_near_quote."""
        # Given a relation with both ends in its quote and one whose end is only in the next sentence
        cb = builder()
        ok = {"kind": "relation", "source": "Peer review", "relation": "checks", "target": "paper", "quote": "Peer review checks a paper."}
        far = {"kind": "relation", "source": "citation", "relation": "about", "target": "Peer review", "quote": "A citation is a reference to a source."}
        # When the check step checks both; Then the first passes and the second is refused
        self.assertIsNone(cb.check(ok, DOC))
        self.assertEqual(cb.check(far, DOC), "relation_ends_not_near_quote")


class Record(unittest.TestCase):
    def build_f1(self, **kw):
        kw.setdefault("settings", {"measured": fx.BOTH_MEASURED})        # both kinds, independent of today's default (D-882)
        return builder().build("F-1.md", fx.f1_text().encode(), RecordingModel(fx.f1_model), **kw)

    @mark.req("REQ-CGB-018", "IF-107")
    def test_refused_proposals_are_listed_with_their_reason(self):
        """TC-CGB-017: F-1 (AC-1) gives 37 proposals and the 3 refused ones with kind, text, passage and a reason of IF-107; the record
        fits IF-107 v0.
        Example: ("item", "Zorblax", "name_not_in_document")."""
        # Given F-1 with its scripted model; When it is built
        r = self.build_f1()
        # Then the record fits IF-107
        self.assertEqual(problems(r), [])
        # And 37 proposals of the four kinds and the three refused of AC-1
        kinds = [p["kind"] for p in r["proposals"]]
        self.assertEqual({k: kinds.count(k) for k in fx.F1_ACCEPTED}, fx.F1_ACCEPTED)
        self.assertEqual([(x["kind"], x["text"], x["reason"]) for x in r["refused"]], fx.F1_REFUSED)
        self.assertTrue(all(x["passage"] for x in r["refused"]))

    @mark.req("REQ-CGB-017")
    def test_a_bad_reply_refuses_its_chunk_and_the_run_goes_on(self):
        """TC-CGB-017 (edge): a reply that does not fit the schema in chunk 1 is listed as bad_reply; chunk 2's proposals are kept.
        Example: a reply {"wrong": "shape"} for chunk 1 gives a refused entry with reason bad_reply; "Item 25" of chunk 2 is a proposal."""
        # Given a model whose first reply does not fit the schema
        calls = []

        def reply(messages):
            if fx.is_warmup(messages):                   # A-298: the warm-up request is not a chunk
                return fx.f1_model(messages)
            calls.append(1)
            if len(calls) == 1:
                return {"wrong": "shape"}
            return fx.f1_model(messages)
        # When F-1 is built
        r = builder().build("F-1.md", fx.f1_text().encode(), RecordingModel(reply), settings={"measured": fx.BOTH_MEASURED})
        # Then chunk 1 is listed as bad_reply and chunk 2's items are kept
        self.assertIn("bad_reply", [x["reason"] for x in r["refused"]])
        self.assertTrue(any(p["kind"] == "item" and p["name"] == "Item 25" for p in r["proposals"]))

    @mark.req("REQ-CGB-019")
    def test_the_same_name_is_one_proposal_with_both_passages(self):
        """TC-CGB-018: "Item 01" from chunks 1 and 2 is one proposal with its two passages in chunk order.
        Example: passages == ["Item 01 is named here.", "Item 01 comes back later."]."""
        # Given F-1, where Item 01 is named in chunk 1 and again in chunk 2; When it is built
        r = self.build_f1()
        # Then one proposal holds both passages in chunk order
        first = [p for p in r["proposals"] if p["kind"] == "item" and p["name"] == "Item 01"]
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]["passages"], ["Item 01 is named here.", "Item 01 comes back later."])

    @mark.req("REQ-CGB-020")
    def test_a_match_with_the_chosen_graph_is_marked(self):
        """TC-CGB-019: with a chosen graph holding "item 05" (id n5) the proposal "Item 05" carries matches n5; without a graph none does.
        Example: graph_items [("n5", "item 05")] gives "Item 05" matches "n5"."""
        # Given a chosen graph holding item 05; When F-1 is built with and without it
        with_graph = self.build_f1(graph_items=[("n5", "item 05")])
        # Then only the run with the graph marks Item 05 with n5
        self.assertEqual([p["matches"] for p in with_graph["proposals"] if p.get("name") == "Item 05"], ["n5"])
        self.assertTrue(all(p["matches"] is None for p in self.build_f1()["proposals"]))


if __name__ == "__main__":
    unittest.main()
