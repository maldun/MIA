"""T-10 (A-312): the quote check of the Context-graph builder says per passage of an accepted proposal whether it stands in the document as given
(TC-CGB-057, REQ-CGB-048, IF-107 v1 `passage_match`) and the run records the counts as one `quote_check` event (TC-CGB-058, REQ-CGB-049).
Scripted replies only. Run with: python tests/test_builder_quote_check.py"""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "helpers")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import context_builder as cb  # noqa: E402
from markers import mark  # noqa: E402

DOC = "Peer review is the evaluation of work by experts. Use `web_timeout` here."
Q1 = "Peer review is the evaluation of work by experts."
Q2 = "peer review is the evaluation of work by experts"
Q3 = "Use web_timeout here."
Q4 = "evaluation by experts"
VERBATIM = {"match": "verbatim", "changes": []}
CASE = {"match": "changed", "changes": [{"document": "P", "passage": "p"}, {"document": ".", "passage": ""}]}
TICKS = {"match": "changed", "changes": [{"document": "`", "passage": ""}, {"document": "`", "passage": ""}]}


class Scripted:
    """a chat that answers the items step with `entities` and `relations`, the definitions step (and the warm-up) with nothing"""

    def __init__(self, entities, relations=()):
        self.entities, self.relations = entities, list(relations)

    def chat(self, messages, schema=None, model=None, options=None, profile=None, **_):
        content = messages[-1]["content"]
        if content.startswith("Extract the important entities"):
            return {"message": json.dumps({"entities": self.entities, "relations": self.relations}), "model": model}
        return {"message": json.dumps({"definitions": [], "facts": []}), "model": model}


class Match(unittest.TestCase):
    @mark.req("REQ-CGB-048")
    def test_a_passage_is_verbatim_or_changed_with_its_differing_characters(self):
        """TC-CGB-057: Example: Q1 verbatim; Q2 changed P -> p and . -> nothing; Q3 against `web_timeout` changed by two backticks."""
        self.assertEqual(cb.passage_match(Q1, DOC), VERBATIM)
        self.assertEqual(cb.passage_match(Q2, DOC), CASE)
        self.assertEqual(cb.passage_match(Q3, DOC), TICKS)
        self.assertEqual(cb.passage_match("Peer   review is the evaluation\nof work by experts.", DOC), VERBATIM)      # white space aside

    @mark.req("REQ-CGB-048")
    def test_a_passage_with_a_word_left_out_stays_refused(self):
        """TC-CGB-057: Example: "evaluation by experts" -> quote_not_in_document, as before A-312."""
        self.assertEqual(cb.check({"name": "experts", "quote": Q4}, DOC), "quote_not_in_document")

    @mark.req("REQ-CGB-048")
    def test_a_quote_inside_a_longer_word_is_changed_not_lost(self):
        """The name comparison has no word boundary, so "view is" passes check() in "review is": the match then names the characters around it.
        Example: "view is the evaluation, of work" in "Peer review is the evaluation of work ..." -> changed by one comma."""
        self.assertIsNone(cb.check({"name": "evaluation", "quote": "view is the evaluation, of work"}, DOC))
        self.assertEqual(cb.passage_match("view is the evaluation, of work", DOC), {"match": "changed", "changes": [{"document": "", "passage": ","}]})

    @mark.req("REQ-CGB-048")
    def test_a_changed_passage_always_names_a_change(self):
        """TC-CGB-057: why `passage_match` has no fallback for an empty `changes` (A-316 task, D-951). Example: every contiguous word run of DOC, cased,
        with a comma, with a word dropped or added, or not in DOC at all -> verbatim, or changed with at least one change."""
        words = DOC.split()
        passages = ["not here at all", "x", "review, is"]
        for i in range(len(words)):
            for j in range(i + 1, min(len(words), i + 6) + 1):
                run = words[i:j]
                passages += [" ".join(run), " ".join(run).upper(), " ".join(run) + ",", "`" + " ".join(run) + "`", " ".join(run[:-1] + ["zz"] + run[-1:]),
                             " ".join(run[1:])]
        for passage in passages:
            got = cb.passage_match(passage, DOC)
            self.assertTrue(got["match"] == "verbatim" and not got["changes"] or got["match"] == "changed" and got["changes"], passage)

    @mark.req("REQ-CGB-048")
    def test_every_proposal_has_one_entry_per_passage_in_order(self):
        """TC-CGB-057: four quotes; the proposal with two passages gets two entries in order; the fourth is refused.
        Example: Peer review [Q1, Q2] -> [verbatim, changed]; web_timeout [Q3] -> [changed]; experts [Q4] refused."""
        # Given four entities with the quotes
        chat = Scripted([{"name": "Peer review", "quote": Q1}, {"name": "web_timeout", "quote": Q3}, {"name": "Peer review", "quote": Q2}, {"name": "experts", "quote": Q4}])
        # When the document is built
        record = cb.build("a.md", DOC.encode(), chat)
        # Then the entries are parallel to the passages
        got = {p["name"]: (p["passages"], p["passage_match"]) for p in record["proposals"]}
        self.assertEqual(got, {"Peer review": ([Q1, Q2], [VERBATIM, CASE]), "web_timeout": ([Q3], [TICKS])})
        self.assertEqual([(r["text"], r["reason"]) for r in record["refused"]], [("experts", "quote_not_in_document")])

    @mark.req("REQ-CGB-048")
    def test_a_relation_has_its_entry(self):
        """Example: a relation whose quote is Q2 -> passage_match [changed]."""
        chat = Scripted([], [{"source": "Peer review", "relation": "is", "target": "evaluation", "quote": Q2}])
        record = cb.build("a.md", DOC.encode(), chat)
        self.assertEqual([p["passage_match"] for p in record["proposals"]], [[CASE]])


class Event(unittest.TestCase):
    @mark.req("REQ-CGB-049")
    def test_a_build_leaves_one_quote_check_event(self):
        """TC-CGB-058: Example: p1 verbatim, p2 changed (backticks), p3 verbatim, p4 verbatim -> one event 3 verbatim, 1 changed, ["p2"].
        The stored workflow runs from the graph store (the converted path, where the run's events are common_operations')."""
        import hashlib
        from call_recording import ScriptedModel
        from core import Core
        from library import Library
        from rules_graphs import converted_skills
        from run_store import LIBRARY, SKILLS, ThrowAwayStore
        # Given four accepted proposals, p2's passage changed, and the stored workflow
        doc = "Alpha is first. Use `beta` here. Gamma is third. Delta is fourth.\n".encode()
        entities = [{"name": "Alpha", "quote": "Alpha is first."}, {"name": "beta", "quote": "Use beta here."},
                    {"name": "Gamma", "quote": "Gamma is third."}, {"name": "Delta", "quote": "Delta is fourth."}]
        reply = lambda messages: json.dumps({"entities": entities, "relations": []} if messages[-1]["content"].startswith("Extract the important entities")  # noqa: E731
                                            else {"definitions": [], "facts": []})
        store = ThrowAwayStore()
        self.addCleanup(store.close)
        store.save(dict(converted_skills())["context_build.md"])
        core = Core(SKILLS, Library(LIBRARY), tempfile.mkdtemp(prefix="quote-check-"), model=ScriptedModel([reply] * 20), graph_store=store)
        # When the build runs through Core
        result = core.run("context_build", {"name": "d.md", "text": doc.decode(), "sha256": hashlib.sha256(doc).hexdigest()}, started_by="command")
        # Then the run's events hold one quote_check event with the counts and the ids
        self.assertEqual(result.status, "done", result.error)
        answer = result.answer if isinstance(result.answer, dict) else json.loads(result.answer)
        self.assertEqual([p["id"] for p in answer["proposals"]], ["p1", "p2", "p3", "p4"])
        self.assertEqual([e for e in result.events if e.get("kind") == "quote_check"], [{"kind": "quote_check", "verbatim": 3, "changed": 1, "proposals": ["p2"]}])


if __name__ == "__main__":
    unittest.main()
