"""Unit tests of the core's graph services with no web part (G-V4.KOKORO.SEAMS T-03): the builder runs and the context read (REQ-KOK-016 to 019) and the
refusals of a graph change by a direct call (REQ-KOK-032). The protected checks TC-IF-408 and TC-KOK-004 cover the same on the contract; these run on the
services of `kokoro_setup.build` and name the cases the contract does not.
Run with: python tests/test_graph_service.py"""
import os
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "helpers"))

import kokoro_core as kc          # noqa: E402
from graph_edit import NotFound, Refused      # noqa: E402
from graph_service import BuilderRefused      # noqa: E402

DOCUMENT = b"Alpha is first.\nBeta follows alpha.\nGamma ends it.\n"


def one_item_per_line(name, data, graph_items, model="light"):
    """a builder that proposes one item per line, as the IF-107 record the runs save"""
    lines = [x.strip() for x in data.decode().splitlines() if x.strip()]
    proposals = [{"id": "p%d" % n, "kind": "item", "name": line, "passages": [line], "passage_match": [None], "matches": None}
                 for n, line in enumerate(lines, 1)]
    return {"workflow": "context.build", "model": model, "document": {"name": name, "sha256": None}, "proposals": proposals}


def context(graph_id, description="", **header):
    return dict({"id": graph_id, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": description, "categories": [],
                 "relations": [], "nodes": [], "edges": []}, **header)


def wait(runs, run):
    for _ in range(200):
        if runs.result(run)["state"] != "running":
            break
        time.sleep(0.05)
    return runs.result(run)


class Services(unittest.TestCase):
    def setUp(self):
        self.services = kc.build(self, tempfile.mkdtemp(prefix="gs-"))
        self.runs = self.services.builder_runs
        self.runs.build = one_item_per_line
        self.services.graphs.save_graph(context("ctx"))


class BuilderRunsOfTheCore(Services):
    def test_a_build_proposes_and_confirms_nothing_by_itself(self):
        """REQ-KOK-016: after a run the items wait; the read gives none; after the owner's change that removes the mark it gives exactly that one.
        Example: 3 lines give 3 proposals, 0 items read; confirming the second gives 1 item."""
        # Given a context graph and a finished build of a 3-line document
        run = self.runs.start("doc.md", DOCUMENT, "ctx", "light", "anna")
        done = wait(self.runs, run)
        self.assertEqual((done["state"], done["version"], len(done["result"]["proposals"])), ("done", 2, 3))
        # When the graph is read / Then none is read until one is confirmed
        read = self.services.read_context
        self.assertEqual(read({"graph": "ctx"}, "alpha")["items"], [])
        graph = self.services.graphs.read_graph("ctx")
        second = next(n for n in graph["nodes"] if n["data"]["name"] == "Beta follows alpha.")
        second["data"].pop("proposed")
        self.assertTrue(self.services.graphs.save_graph(graph).saved)
        self.assertEqual([i["name"] for i in read({"graph": "ctx"}, "alpha")["items"]], ["Beta follows alpha."])

    def test_a_refused_build_starts_no_run(self):
        """REQ-KOK-017: a type, a graph or a model the builder refuses raises BuilderRefused and leaves no run behind.
        Example: doc.docx 422, nowhere 404, model huge 422; `runs` stays empty."""
        # Given a context graph
        # When each refused build is started / Then its status, and no run
        cases = ((("doc.docx", "ctx", "light"), 422), (("doc.md", "nowhere", "light"), 404), (("doc.md", "ctx", "huge"), 422))
        for (name, graph, model), status in cases:
            with self.subTest(name=name, graph=graph, model=model):
                with self.assertRaises(BuilderRefused) as caught:
                    self.runs.start(name, DOCUMENT, graph, model, "anna")
                self.assertEqual(caught.exception.status, status)
        self.assertEqual(self.runs.runs, {})

    def test_a_build_with_no_builder_fails_and_leaves_the_graph(self):
        """REQ-KOK-019: with no builder wired the run is failed with no_builder and the graph keeps its version.
        Example: version 1 before and after."""
        # Given runs with no builder
        self.runs.build = None
        # When a build is started / Then the run failed and the graph is as it was
        done = wait(self.runs, self.runs.start("doc.md", DOCUMENT, "ctx", "light", "anna"))
        self.assertEqual((done["state"], done["error"]), ("failed", "no_builder"))
        self.assertEqual(self.services.reader.read_graph("ctx")["current"], 1)

    def test_two_runs_on_one_graph_do_not_overwrite_each_other(self):
        """REQ-KOK-016 (IF-408 builder_runs.start): two builds of different documents on one graph give two new versions, both with their items.
        Example: versions 1 -> 3, 2 + 1 items."""
        # Given two builds started one after the other / When both are done / Then the graph holds both documents' items
        first = self.runs.start("a.md", b"One thing.\nTwo things.\n", "ctx", "light", "anna")
        second = self.runs.start("b.md", b"Three things.\n", "ctx", "light", "anna")
        wait(self.runs, first), wait(self.runs, second)
        read = self.services.reader.read_graph("ctx")
        self.assertEqual((read["current"], len(read["graph"]["nodes"])), (3, 3))


class ContextReadOfTheCore(Services):
    def test_the_read_gives_the_best_overlap_first_within_the_smaller_budget(self):
        """REQ-KOK-018: the order is the word overlap with the question, ties keep the graph's order; the smaller of the two budgets cuts.
        Example: green pear, red apple, red; question "red apple": red apple, red, green pear (7 tokens); budget 2 gives none and 0 tokens."""
        # Given three confirmed items and a header budget
        nodes = [{"id": i, "data": {"type": "item", "name": n, "source": "fruit.md: " + n}} for i, n in (("a", "green pear"), ("b", "red apple"), ("c", "red"))]
        graph = context("fruit", budget=100, categories=[{"id": "item", "fields": [{"name": "name", "input": "text", "required": True}]}], nodes=nodes)
        graph["categories"][0]["fields"].append({"name": "source", "input": "text", "required": True})
        self.assertTrue(self.services.graphs.save_graph(graph).saved)
        # When read with a question / Then order and tokens
        got = self.services.read_context({"graph": "fruit"}, "red apple")
        self.assertEqual([i["name"] for i in got["items"]], ["red apple", "red", "green pear"])
        self.assertEqual(got["event"]["tokens"], 3 + 1 + 3)
        # A budget below the first item's cost gives nothing; the header's smaller budget wins over a larger one of the descriptor
        none = self.services.read_context({"graph": "fruit", "budget": 2}, "red apple")
        self.assertEqual((none["items"], none["event"]["tokens"]), ([], 0))
        cut = self.services.read_context({"graph": "fruit", "budget": 1000}, "red apple")
        self.assertEqual(cut["event"]["tokens"], 7)

    def test_a_read_of_a_graph_that_does_not_exist_is_a_plain_value_error(self):
        """REQ-KOK-019: no such graph is a ValueError, not a storage or index error; nothing is created by the read.
        Example: read_context({"graph": "nowhere"}, "x") raises ValueError."""
        # Given a store without the graph / When read / Then ValueError and no graph appears
        with self.assertRaises(ValueError):
            self.services.read_context({"graph": "nowhere"}, "x")
        self.assertEqual([g["id"] for g in self.services.reader.list_graphs()], ["ctx"])


class RefusalsByADirectCall(Services):
    def test_the_refusals_of_a_save_carry_the_codes_and_fields_of_the_contract(self):
        """REQ-KOK-032: a direct call of the writer refuses with the same status, code and fields as the route (IF-104 v3).
        Example: a graph body with no steps list is 422 invalid detail graph; a stale expected_version is 409 conflict with current 1."""
        # Given the stored context graph / When bad saves are sent directly / Then the refusals
        writer = self.services.writer
        refused = []
        for body in ({"graph": {"nodes": "x", "edges": []}}, {"graph": {"nodes": [], "edges": []}, "expected_version": 7}):
            with self.assertRaises(Refused) as caught:
                writer.save("ctx", body, "anna")
            refused.append((caught.exception.status, caught.exception.code, caught.exception.fields))
        self.assertEqual(refused, [(422, "invalid", {"detail": "graph"}), (409, "conflict", {"current": 1})])
        with self.assertRaises(NotFound):
            writer.save("nowhere", {"graph": {"nodes": [], "edges": []}}, "anna")


if __name__ == "__main__":
    unittest.main()
