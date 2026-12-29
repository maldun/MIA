"""Acceptance tests of the read stage `code.read_context` (G-V4.BUILDER, A-292, protected after the plan gate): TC-CGB-027 to TC-CGB-030.
A fake store of context graphs (TR-BUILDER-002). Red until `context_builder` exists. Run with: python tests/acceptance/test_builder_reading.py"""
import unittest

from builder_common import builder
from markers import mark
import builder_fixtures as fx


def two_versions():
    return fx.FakeContextStore({"ctx.t": [
        {"version": 1, "header": {"budget": 1000}, "nodes": [fx.item("a", "alpha")], "edges": []},
        {"version": 2, "header": {"budget": 1000}, "nodes": [fx.item("a", "alpha"), fx.item("b", "beta")], "edges": []}]})


def names(result):
    return [i["name"] for i in result["items"]]


class Reading(unittest.TestCase):
    @mark.req("REQ-CGB-033", "REQ-CGB-034")
    def test_the_named_version_or_else_the_newest(self):
        """TC-CGB-027: a descriptor naming version 1 gives version 1's items; without a version, version 2's.
        Example: read_context(store, {"graph": "ctx.t", "version": 1, "budget": 100}, "q") gives ["alpha"]."""
        # Given ctx.t in versions 1 and 2
        cb = builder()
        # When the descriptor names version 1; Then version 1's item
        self.assertEqual(names(cb.read_context(two_versions(), {"graph": "ctx.t", "version": 1, "budget": 100}, "alpha beta")), ["alpha"])
        # When it names no version; Then version 2's items and the event names version 2
        got = cb.read_context(two_versions(), {"graph": "ctx.t", "budget": 100}, "alpha beta")
        self.assertEqual(sorted(names(got)), ["alpha", "beta"])
        self.assertEqual((got["event"]["graph"], got["event"]["version"]), ("ctx.t", 2))

    @mark.req("REQ-CGB-035")
    def test_best_word_overlap_first(self):
        """TC-CGB-028: for "how is a citation checked" the order of G-5 is the hand count of the test spec:
        overlaps 1, 2, 0, 1, 1 give the 2nd, then 1st, 4th, 5th in graph order, then the 3rd.
        Example: the first item given is "a citation is checked by a reviewer" (overlap 2)."""
        # Given G-5 and the question of the hand count
        cb = builder()
        # When the read stage reads G-5
        got = cb.read_context(fx.g5_store(), {"graph": "ctx.g5", "budget": 1000}, fx.G5_QUESTION)
        # Then the items come in the hand-counted order
        self.assertEqual(names(got), fx.G5_ORDER)

    @mark.req("REQ-CGB-036", "REQ-CGB-037")
    def test_no_more_than_the_smaller_budget_and_the_event(self):
        """TC-CGB-029: descriptor budget 100, header budget 60; items of 20, 30 and 25 tokens (80, 120, 100 characters, characters / 4):
        the first two fit (50 <= 60, 75 > 60); the event names ctx.t, version 1, 2 items, 50 tokens.
        Example: event == {"graph": "ctx.t", "version": 1, "items": 2, "tokens": 50}."""
        # Given items of 20, 30 and 25 tokens, a descriptor budget of 100 and a header budget of 60
        cb = builder()
        texts = ["a" * 80, "b" * 120, "c" * 100]          # 20, 30 and 25 tokens; no overlap with the question, so graph order
        store = fx.FakeContextStore({"ctx.t": [{"version": 1, "header": {"budget": 60},
                                                 "nodes": [fx.item("n%d" % i, t) for i, t in enumerate(texts)], "edges": []}]})
        # When the read stage reads them
        got = cb.read_context(store, {"graph": "ctx.t", "budget": 100}, "question")
        # Then the first two fit and the event names them
        self.assertEqual(names(got), texts[:2])
        self.assertEqual(got["event"], {"graph": "ctx.t", "version": 1, "items": 2, "tokens": 50})
        # And an empty graph gives no item
        empty = fx.FakeContextStore({"ctx.e": [{"version": 1, "header": {}, "nodes": [], "edges": []}]})
        self.assertEqual(cb.read_context(empty, {"graph": "ctx.e", "budget": 100}, "q")["event"]["items"], 0)

    @mark.req("REQ-CGB-038")
    def test_no_item_marked_proposed(self):
        """TC-CGB-030: of 2 confirmed and 10 proposed items exactly the 2 confirmed are given.
        Example: 2 confirmed and 10 proposed items give the 2 confirmed."""
        # Given 2 confirmed and 10 proposed items
        cb = builder()
        nodes = [fx.item("c1", "kept one"), fx.item("c2", "kept two")] + [fx.item("p%d" % i, "proposed %d" % i, proposed=True) for i in range(10)]
        store = fx.FakeContextStore({"ctx.t": [{"version": 1, "header": {"budget": 1000}, "nodes": nodes, "edges": []}]})
        # When the read stage reads the graph
        got = cb.read_context(store, {"graph": "ctx.t", "budget": 1000}, "kept proposed")
        # Then only the 2 confirmed are given
        self.assertEqual(sorted(names(got)), ["kept one", "kept two"])


if __name__ == "__main__":
    unittest.main()
