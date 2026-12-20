"""Route 8's record check (TD-120's target, D-656) and the context entry (G-V4.CONTEXT T-04): edge cases the acceptance checks do not spell out.
Files backend in a fresh folder per test. Run with: python tests/test_graph_api_context.py"""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "helpers"))

import accounts                              # noqa: E402
import graph_api_v2                          # noqa: E402
import graph_model                           # noqa: E402
import graph_profiles                        # noqa: E402
import graph_rule_set                        # noqa: E402
from markers import mark                     # noqa: E402
from mia_storage import Storage                  # noqa: E402
from storage_files import FileBackend        # noqa: E402

ORIGIN = "http://localhost"


def small(graph_id, kind="workflow", tool="tool.a"):
    return {"id": graph_id, "kind": kind, "context_graph_id": "ctx", "testbench_id": "tb", "description": "small",
            "nodes": [{"id": "var.in", "data": {"type": "data", "value": "x"}}, {"id": "step.a", "data": {"type": "transform", "toolbox_id": tool}}],
            "edges": [{"id": "e1", "from": "var.in", "to": "step.a", "data": {}}]}


def put_raw(backend, table, rid, doc):
    """one record version written around the Storage layer, as a newer program would leave it"""
    backend.append(table, rid, {"id": rid, "version": 1, "author": "newer", "time": "2026-11-29T12:00:01Z", "doc": doc})


class RecordCheckUnit(unittest.TestCase):
    """g.one stored once by anna, demo.one (kind demo, no member tables) written raw, and anna logged in on the provider"""

    def setUp(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        accounts_store = Storage(FileBackend(os.path.join(root, "accounts")))
        accounts.create(accounts_store, "anna", "pw-anna-x", "test")
        self.backend = FileBackend(os.path.join(root, "graphs"))
        self.model = graph_model.GraphModel(Storage(self.backend), author="anna")
        self.model.save_graph(small("g.one"))
        put_raw(self.backend, "graph_nodes", "demo.one/n1", {"id": "demo.one/n1", "data": {"type": "data", "value": 1}})
        put_raw(self.backend, "graphs", "demo.one", {"id": "demo.one", "data": {"kind": "demo", "context_graph_id": "", "testbench_id": "",
                                                                                 "description": "d", "nodes": [{"id": "demo.one/n1", "version": 1}], "edges": []}})
        self.web = graph_api_v2.create_app(self.backend, accounts_store, "files", (ORIGIN,)).test_client()
        self.web.post("/api/login", json={"user": "anna", "password": "pw-anna-x"}, headers={"Origin": ORIGIN})

    def check(self, graph_id, graph):
        answer = self.web.post("/api/v2/graphs/%s/check" % graph_id, json={"graph": graph}, headers={"Origin": ORIGIN})
        return answer.status_code, answer.get_json()

    @mark.req("REQ-WFM-171")
    def test_record_refusal_names_the_first_refused_record(self):
        """The model's public record check gives the rule and detail its save would refuse with, and None for a graph it would keep.

        Example: g.one with step.a's tool "" -> {"rule": "schema_break", "detail": "toolbox_id"}; g.one as stored -> None.
        """
        # Given g.one with its tool emptied, and g.one as stored
        # When the record check runs on both
        found = [self.model.record_refusal(small("g.one", tool="")), self.model.record_refusal(small("g.one"))]
        # Then the emptied tool is named as the save names it; the stored graph has no refusal
        self.assertEqual(found, [{"rule": "schema_break", "detail": "toolbox_id"}, None])
        self.assertEqual(self.model.save_graph(small("g.one", tool="")).rule, "schema_break")

    @mark.req("REQ-API-031")
    def test_a_kind_without_member_tables_gets_no_record_check(self):
        """A kind of the registry the graph model has no tables for is checked by its rules only (A-230 stand-in note: a record check answered 500).

        Example: registry with demo (rule cycle) -> check of demo.one = 200 {"rules": []}; record_refusal of a demo graph -> None.
        """
        # Given the registry with the kind demo and its one rule
        with mock.patch.dict(graph_rule_set.KINDS, {"demo": {"rules": ["cycle"], "runs": False}}):
            # When anna checks demo.one, and the model's record check sees a demo graph
            answer = self.check("demo.one", {"description": "d", "nodes": [{"id": "n1", "data": {"type": "data", "value": 1}}], "edges": []})
            direct = self.model.record_refusal(small("demo.one", kind="demo"))
        # Then the rule report alone is answered, without a refusal and without an error
        self.assertEqual((answer, direct), ((200, {"rules": []}), None))

    @mark.req("REQ-API-031")
    def test_a_broken_rule_hides_the_record_refusal(self):
        """With a rule broken, route 8 answers the rules only, as Keep would refuse with them first (D-657, Q-5).

        Example: g.one with tool "" and step.a twice -> rules [step_identity ...], no `refused`.
        """
        # Given g.one with its tool emptied and its step named twice
        graph = small("g.one", tool="")
        graph["nodes"].append(dict(graph["nodes"][1]))
        # When anna checks it
        status, answer = self.check("g.one", graph)
        # Then the answer has rules and no refusal
        self.assertEqual(status, 200)
        self.assertTrue(answer["rules"], answer)
        self.assertNotIn("refused", answer)


class ContextEntryUnit(unittest.TestCase):

    @mark.req("REQ-API-067")
    def test_the_context_entry_is_editable_without_a_reason(self):
        """CONTEXT's entry replaces EDIT's stand-in: editable, so save and restore no longer refuse it and it carries no reason.

        Example: kinds_answer()["kinds"]["context"] -> editable true, no `reason`; the workflow entry unchanged (editable, three types).
        """
        # Given / When the kinds answer is made
        kinds = graph_profiles.kinds_answer()["kinds"]
        # Then context is editable with no reason, and the workflow profile is as before
        self.assertEqual((kinds["context"]["editable"], "reason" in kinds["context"]), (True, False))
        self.assertEqual([t["type"] for t in kinds["workflow"]["node_types"]], ["data", "transform", "master"])


if __name__ == "__main__":
    unittest.main()
