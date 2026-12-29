"""V-2 of the G-V4.BUILDER Verify draft (D-945 (2)): a build through the route runs the stored workflow `context.build` through Core, so it leaves
a run record (REQ-CGB-003, OC-5) and the read stage's event is in the run's events (REQ-CGB-037).
Scripted replies only; the Core is wired as web_app.py wires it (no graph store: the pipeline of the library runs on the pipeline runner).
Run with: python tests/test_builder_run_record.py"""
import hashlib
import io
import json
import os
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "helpers"), os.path.join(ROOT, "tests", "helpers", "mocks"), os.path.join(ROOT, "tests", "acceptance")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import builder_fixtures as fx  # noqa: E402
import common_operations  # noqa: E402
import context_builder as cb  # noqa: E402
from markers import mark  # noqa: E402

ORIGIN = "http://127.0.0.1:5999"
DOC = b"Item 01 leads to Item 02. Item 02 is named here.\n"
CONTEXT = {"id": "ctx.t", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "builder target", "nodes": [], "edges": []}


class Reads(unittest.TestCase):
    @mark.req("REQ-CGB-037")
    def test_the_read_stage_leaves_its_event_in_the_runs_events(self):
        """In a run the read stage's event (graph, version, items, tokens) is one of the run's events, not only in the step's output.
        Example: read of ctx.t at version 1 with one item -> run_events() == [{"kind": "context_read", "graph": "ctx.t", "version": 1, ...}]."""
        # Given a registered run and the stage bound as the app binds it, over a store with one confirmed item
        common_operations.reset()
        common_operations.register_run(budget={}, tool_keys={}, door=None, door_tools=None, run_id="v2")
        common_operations.bind("read_context", cb.build_read_context(_Graphs())["read_context"])
        # When the stage runs through the registry, as a workflow node does
        got = common_operations.call("read_context", {"descriptor": {"graph": "ctx.t", "budget": 100}, "question": "alpha"})
        # Then the run's events hold the stage's event
        self.assertEqual(common_operations.run_events(), [dict({"kind": "context_read"}, **got["event"])])
        self.assertEqual((got["event"]["graph"], got["event"]["version"], got["event"]["items"]), ("ctx.t", 1, 1))


class _Graphs:
    def graph_versions(self, graph):
        return [{"version": 1}]

    def read_graph(self, graph, version=None):
        return {"nodes": [{"id": "n1", "data": {"type": "item", "name": "alpha"}}], "edges": []}


class Route(unittest.TestCase):
    def setUp(self):
        import accounts
        import core_stores
        import graph_api_v2
        from call_recording import ScriptedModel
        from core import Core
        from graph_model import GraphModel
        from library import Library
        from run_store import LIBRARY, SKILLS
        from mia_storage import Storage
        self.backend = core_stores.fresh_backend("files", self)
        self.graphs = GraphModel(Storage(self.backend), "owner")
        self.graphs.save_graph(dict(CONTEXT))
        people = Storage(core_stores.fresh_backend("files", self))
        with mock.patch("storage.utc_now", return_value="2026-11-28T10:00:00Z"):
            accounts.create(people, "owner", "pw-owner", "builder-tests")
        self.asked = []

        def reply(messages):
            self.asked.append(messages)
            return json.dumps(fx.f1_model(messages))
        self.core = Core(SKILLS, Library(LIBRARY), tempfile.mkdtemp(prefix="builder-run-"), model=ScriptedModel([reply] * 80))
        self.app = graph_api_v2.create_app(self.backend, people, "files", allowed_origins=(ORIGIN,), build=cb.core_build(self.core))
        self.client = self.app.test_client()
        self.assertEqual(self.client.post("/api/login", json={"user": "owner", "password": "pw-owner"}, headers={"Origin": ORIGIN}).status_code, 200)

    def start(self, name="doc.md", data=DOC, model="light"):
        return self.client.post("/api/builder/runs", data={"file": (io.BytesIO(data), name), "graph": "ctx.t", "model": model},
                                content_type="multipart/form-data", headers={"Origin": ORIGIN})

    def until_done(self, run):
        for _ in range(200):
            state = self.client.get("/api/builder/runs/%s" % run, headers={"Origin": ORIGIN}).get_json()
            if state["state"] != "running":
                return state
            time.sleep(0.05)
        self.fail("the build did not end")

    def runs(self):
        return self.core.run_log.read()

    @mark.req("REQ-CGB-003")
    def test_a_build_leaves_a_run_record_of_the_stored_workflow(self):
        """OC-5: the run record names the workflow `context.build`, its version, the model and the document's name and hash.
        Example: build of F-1.md -> one run, pipeline context.build, version 1, input name F-1.md and the sha256 of its bytes."""
        # Given the owner's session and the text of F-1
        data = fx.f1_text().encode()
        # When the owner builds it through the route
        answer = self.start("F-1.md", data)
        state = self.until_done(answer.get_json()["run"])
        # Then the build is done, and the run log holds one run of the workflow with the document's name and hash
        self.assertEqual((answer.status_code, state["state"]), (202, "done"), state)
        runs = self.runs()
        self.assertEqual(len(runs), 1)
        self.assertEqual((runs[0]["pipeline"], runs[0]["pipeline_version"], runs[0]["model"]), (cb.WORKFLOW, cb.WORKFLOW_VERSION, "light"))
        self.assertEqual((runs[0]["input"]["name"], runs[0]["input"]["sha256"]), ("F-1.md", hashlib.sha256(data).hexdigest()))
        self.assertEqual((state["result"]["workflow"], state["result"]["version"], state["result"]["model"]), (cb.WORKFLOW, cb.WORKFLOW_VERSION, "MP-light"))

    @mark.req("REQ-CGB-003")
    def test_the_record_of_the_route_is_the_record_of_build(self):
        """The workflow's answer is the direct call's record: the route's contract (IF-107) does not change.
        Example: F-1 through the route equals cb.build over the same replies."""
        # Given F-1 and the record of the direct call
        data = fx.f1_text().encode()

        class Direct:
            def chat(self, messages, schema=None, model=None, options=None):
                return {"message": json.dumps(fx.f1_model(messages)), "model": model}
        want = cb.build("F-1.md", data, Direct())
        # When the route builds it
        state = self.until_done(self.start("F-1.md", data).get_json()["run"])
        # Then the records are the same
        self.assertEqual(state["result"], want)

    @mark.req("REQ-CGB-003", "REQ-CGB-013")
    def test_the_full_model_is_the_run_and_the_pin_of_the_record(self):
        """model=full runs the same workflow on the full profile: the run record and the IF-107 record name it.
        Example: model full -> run model "full", record model MP-full, only the items step asked."""
        # When the owner builds with the full model
        state = self.until_done(self.start("F-1.md", fx.f1_text().encode(), model="full").get_json()["run"])
        # Then both records name the full model
        self.assertEqual(state["state"], "done", state)
        self.assertEqual((self.runs()[0]["model"], state["result"]["model"]), ("full", "MP-full"))
        self.assertEqual(state["result"]["unmeasured"], list(cb.KIND_NAMES))

    @mark.req("REQ-CGB-020")
    def test_an_item_of_the_graph_is_matched(self):
        """The graph's items go into the run: a proposal named like an item of the graph names it (`matches`).
        Example: ctx.t holds Item 01 (id n1) -> the proposal Item 01 matches n1."""
        # Given ctx.t with the item Item 01
        saved = self.graphs.save_graph(dict(CONTEXT, categories=[{"id": "item", "fields": [{"name": "name", "input": "text", "required": True}]}],
                                                  nodes=[{"id": "n1", "data": {"type": "item", "name": "Item 01", "source": "owner"}}]))
        self.assertTrue(saved.saved, (saved.rule, saved.detail))
        # When F-1 is built
        state = self.until_done(self.start("F-1.md", fx.f1_text().encode()).get_json()["run"])
        # Then the proposal Item 01 names n1
        self.assertEqual(state["state"], "done", state)
        self.assertEqual([p["matches"] for p in state["result"]["proposals"] if p["kind"] == "item" and p["name"] == "Item 01"], ["n1"])

    @mark.req("REQ-CGB-007", "REQ-CGB-008")
    def test_a_refusal_before_the_run_leaves_no_record(self):
        """IF-106: a document refused before anything starts (unknown format, no text) leaves no run record.
        Example: notes.xyz -> 422 unknown_format, the run log is empty."""
        # When two refused documents are posted
        first, second = self.start("notes.xyz", b"text"), self.start("empty.md", b"   \n")
        # Then both are 422 and the run log holds nothing
        self.assertEqual((first.status_code, second.status_code), (422, 422))
        self.assertEqual(self.runs(), [])


if __name__ == "__main__":
    unittest.main()
