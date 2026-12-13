"""IF-408 context graphs of the core (build, confirm, read): the contract suite runs against the mock (stage 1) and the real service (stage 2, skipped until
G-V4.KOKORO.SEAMS builds it). Protected after the Plan gate (A-321). Run with: python tests/acceptance/contract/test_if_408_context_graphs.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider         # noqa: E402
from markers import mark                             # noqa: E402

from if_408_context_graphs import BuilderRefused         # noqa: E402

IF = "IF-408"
DOCUMENT = b"Alpha is first.\nBeta follows alpha.\nGamma ends it.\n"


def _service(subject):
    subject.add_graph("ctx")
    return subject


@contract
class ContextGraphsContract(unittest.TestCase):
    @mark.req("IF-408", "REQ-KOK-016")
    @each_provider(IF)
    def test_build_confirm_read(self, service):
        """TC-IF-408-01 golden 1: a build gives proposals that wait; read_context returns none of them until one is confirmed.
        Example: 3 lines give 3 proposed items; the read returns 0; after confirming p2 it returns 1."""
        # Given: an empty context graph / When: a document is built
        service = _service(service)
        run = service.builder_runs.start("doc.md", DOCUMENT, "ctx", "light", "anna")
        done = service.builder_runs.result(run)
        # Then: three proposals wait, none is read until one is confirmed
        self.assertEqual((done["state"], done["version"], len(done["result"]["proposals"])), ("done", 2, 3))
        self.assertEqual(service.read_context({"graph": "ctx"}, "alpha")["items"], [])
        service.confirm("ctx", "p2")
        self.assertEqual([i["name"] for i in service.read_context({"graph": "ctx"}, "alpha")["items"]], ["Beta follows alpha."])

    @mark.req("IF-408", "REQ-KOK-017")
    @each_provider(IF)
    def test_refused_documents_and_graphs_start_no_run(self, service):
        """TC-IF-408-02 golden 2: a type the builder refuses is 422, an unknown or non-context graph 404, a bad model 422; no run exists.
        Example: "doc.docx" gives BuilderRefused(422); "nowhere" gives 404."""
        # Given: a context graph and a workflow graph
        service = _service(service)
        service.add_graph("plain", kind="workflow")
        # When: a build is started with each refused argument / Then: BuilderRefused with the status of the contract
        for args, status in ((("doc.docx", DOCUMENT, "ctx", "light", "anna"), 422), (("doc.md", DOCUMENT, "nowhere", "light", "anna"), 404),
                             (("doc.md", DOCUMENT, "plain", "light", "anna"), 404), (("doc.md", DOCUMENT, "ctx", "huge", "anna"), 422)):
            with self.subTest(args=args[:1] + args[2:3]):
                with self.assertRaises(BuilderRefused) as caught:
                    service.builder_runs.start(*args)
                self.assertEqual(caught.exception.status, status)

    @mark.req("IF-408", "REQ-KOK-018")
    @each_provider(IF)
    def test_the_budget_and_the_order_of_read_context(self, service):
        """TC-IF-408-03 golden 3: the best word overlap comes first and the smaller budget cuts; a budget below the first item's cost gives nothing.
        Example: items "green pear", "red apple", "red"; question "red apple" gives "red apple", "red", "green pear" (3 + 1 + 3 tokens); a budget of 2 cannot hold the first item (3 tokens)."""
        # Given: three confirmed items and a graph budget / When: the graph is read with a question / Then: best overlap first, cut by the smaller budget
        service.add_graph("ctx", nodes=[{"id": "a", "data": {"name": "green pear"}}, {"id": "b", "data": {"name": "red apple"}},
                                        {"id": "c", "data": {"name": "red"}}], budget=100)
        got = service.read_context({"graph": "ctx"}, "red apple")
        self.assertEqual([i["name"] for i in got["items"]], ["red apple", "red", "green pear"])
        self.assertEqual(got["event"]["tokens"], 3 + 1 + 3)
        none = service.read_context({"graph": "ctx", "budget": 2}, "red apple")
        self.assertEqual((none["items"], none["event"]["tokens"]), ([], 0))

    @mark.req("IF-408", "REQ-KOK-019")
    @each_provider(IF)
    def test_a_read_of_an_unknown_graph_and_a_missing_builder_fail_plainly(self, service):
        """TC-IF-408-04: read_context of an unknown graph is a ValueError; with no builder wired the run is failed with no_builder and the graph keeps its version.
        Example: result(run)["state"] == "failed", graph version stays 1."""
        # Given: no such graph, and a service without a builder / When: read and build are tried / Then: plain failures, the graph unchanged
        with self.assertRaises(ValueError):
            service.read_context({"graph": "nowhere"}, "x")
        service.build = None
        service.add_graph("ctx")
        run = service.builder_runs.start("doc.md", DOCUMENT, "ctx", "light", "anna")
        self.assertEqual((service.builder_runs.result(run)["state"], service.builder_runs.result(run)["error"]), ("failed", "no_builder"))
        self.assertEqual(service.graphs["ctx"]["version"], 1)


if __name__ == "__main__":
    unittest.main()
