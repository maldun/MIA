"""
Acceptance tests of the run record of a stored graph with code steps (G-V4.GRAPHAPI.CODE T-03, A-421): TC-CODE-016, record side, with the runs of TC-CODE-006,
007, 009, 012 and 015 through Core (REQ-CODE-006, 007, 009, 012, 015, 016). A skill's stored graph gets one code step; the owner's trust is written beside
the graph, on the storage the graph is read from (D-746). The sandbox is the counting fake of TR-CODE-002, the model is scripted; no code text runs here.
Run with: python tests/acceptance/test_code_step_record.py
"""

import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(REPO, "tests", "helpers", "mocks"))
sys.path.insert(0, os.path.join(REPO, "tests", "acceptance"))

from markers import mark                                              # noqa: E402
from call_recording import Recording, RecordingModel, ScriptedModel   # noqa: E402
from graph_model_fakes import data_node, make_edge, transform_node    # noqa: E402
from rules_graphs import converted_skills                             # noqa: E402
from run_store import INPUTS, LIBRARY, SKILLS, ThrowAwayStore, run_record, scripted_tools   # noqa: E402
from test_code_step_run import CODE_TOOL, OWNER, _Events              # noqa: E402

SKILL = "verify_claim"
PLAIN = dict(converted_skills())[SKILL + ".md"]
GRAPH = PLAIN["id"]


class FakeResult:
    def __init__(self, status, result=None, error=None):
        self.status, self.result, self.error = status, result, error


class FakeSandbox:
    """TR-CODE-002: the interface of sandbox.run with a call count; it never runs the text"""

    def __init__(self):
        self.available, self.calls, self.answer = True, [], FakeResult("ok", 42)

    def run(self, code, data=None, **options):
        self.calls.append((code, data))
        return self.answer


def with_code_step(code_text="result = data['D1'] * 2"):
    """the skill's graph with D1 -> C1 -> D2 beside its own steps, CODE the code text of C1"""
    graph = json.loads(json.dumps(PLAIN))
    graph["nodes"] += [data_node("D1", value=21), data_node("CODE", value=code_text), transform_node("C1", toolbox_id=CODE_TOOL), data_node("D2")]
    graph["edges"] += [make_edge("D1", "C1"), make_edge("C1", "D2"), {"id": "CODE>C1#code", "from": "CODE", "to": "C1", "data": {"role": "code"}}]
    return graph


def claiming_trust(stored):
    """the stored graph with "trusted": true in the data of C1: a claim the save path refuses (the record schema), planted as what the store reads"""
    out = json.loads(json.dumps(stored))
    next(n for n in out["nodes"] if n["id"] == "C1")["data"]["trusted"] = True
    return out


class RunRecordOfCodeSteps(unittest.TestCase):
    def setUp(self):
        self.store = ThrowAwayStore()
        self.addCleanup(self.store.close)
        self.runs = tempfile.mkdtemp(prefix="code-record-")
        self.addCleanup(shutil.rmtree, self.runs, True)
        self.sandbox = FakeSandbox()

    def owner_toolbox(self):
        """the owner's toolbox on the storage the stored graphs are read from, with the code tool trusted"""
        from toolbox import Toolbox
        from workflow_library import WorkflowLibrary
        toolbox = Toolbox(WorkflowLibrary(self.store.tables, is_owner=lambda account: account == OWNER), lambda account: account == OWNER, _Events())
        toolbox.seed_code_tool()
        toolbox.set_trust(CODE_TOOL, "trusted", OWNER)
        return toolbox

    def run_skill(self):
        """the skill run by Core from its stored graph; returns (result, recording, run record)"""
        from core import Core
        from library import Library
        rec = Recording()
        core = Core(SKILLS, Library(LIBRARY), self.runs, model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec), graph_store=self.store,
                    sandbox=self.sandbox)
        result = core.run(SKILL, INPUTS[SKILL], started_by="command")
        return result, rec, run_record(core, result)

    @mark.req("REQ-CODE-015", "REQ-CODE-016")
    def test_the_run_record_names_the_code_steps_with_fingerprint_and_mark(self):
        """TC-CODE-016 (RT-036), record side: the record of a run with a changed trusted step has its current fingerprint and the mark true, of an unchanged one the mark false, without a code step no such field; graph and graph_version as before.

        Example: trusted, then the code text edited: code_steps [{"step": "C1", "fingerprint": <of the edited text>, "changed_since_trusted": true}], graph_version 2.
        """
        # Given: version 1 of the graph with the code step C1, the tool and the step trusted by the owner
        toolbox = self.owner_toolbox()
        self.store.save(with_code_step())
        first = self.store.model.read_graph(GRAPH)
        toolbox.trust_step(first, "C1", OWNER)
        # When: the skill runs, then the code text is edited (version 2) and it runs again
        unchanged, _, before = self.run_skill()
        edited_text = "result = data['D1'] * 3"
        self.store.save(with_code_step(edited_text))
        edited = self.store.model.read_graph(GRAPH)
        changed, _, after = self.run_skill()
        # Then: both runs are done, and the sandbox got the text of each version
        self.assertEqual((unchanged.status, changed.status), ("done", "done"), changed.error)
        self.assertEqual(self.sandbox.calls, [("result = data['D1'] * 2", {"D1": 21}), (edited_text, {"D1": 21})])
        # And: each record names C1 with the fingerprint of what ran and the mark, beside graph and graph_version
        self.assertEqual(before["code_steps"], [{"step": "C1", "fingerprint": toolbox.fingerprint(first, "C1"), "changed_since_trusted": False}])
        self.assertEqual(after["code_steps"], [{"step": "C1", "fingerprint": toolbox.fingerprint(edited, "C1"), "changed_since_trusted": True}])
        self.assertNotEqual(before["code_steps"][0]["fingerprint"], after["code_steps"][0]["fingerprint"])
        self.assertEqual([(r["graph"], r["graph_version"]) for r in (before, after)], [(GRAPH, 1), (GRAPH, 2)])

    @mark.req("REQ-CODE-016")
    def test_a_run_without_a_code_step_has_no_such_field(self):
        """TC-CODE-016, record side: the record of a stored graph without a code step has graph and graph_version and no code_steps.

        Example: verify.single@1 as converted: done, graph_version 1, "code_steps" not in the record.
        """
        # Given: the skill's own graph, without a code step
        self.store.save(PLAIN)
        # When: the skill runs
        result, _, record = self.run_skill()
        # Then: no field code_steps, graph and version as before
        self.assertEqual((result.status, record["graph"], record["graph_version"], "code_steps" in record), ("done", GRAPH, 1, False))

    @mark.req("REQ-CODE-005", "REQ-CODE-006", "REQ-CODE-007", "REQ-CODE-009")
    def test_a_code_step_that_may_not_run_refuses_the_run_of_the_skill(self):
        """TC-CODE-005, 006, 007, 009 through Core: without the tool's entry, without step trust (also when the graph claims it) and without a sandbox the run ends refused, names C1 and the reason, and no step ran; with both trusts it runs.

        Example: step never trusted -> status refused, error with "C1" and "step_untrusted", 0 model calls, 0 sandbox calls, no code_steps in the record.
        """
        # Given: a stored graph whose code step claims trust in its own data, and a storage without the code tool
        self.store.save(with_code_step())
        self.store.plant(GRAPH, claiming_trust)

        def refused(reason):
            # When: the skill runs
            result, rec, record = self.run_skill()
            # Then: refused in the result and in the record, naming the step and why; no model, tool or sandbox call
            self.assertEqual((result.status, record["status"], "code_steps" in record), ("refused", "refused", False))
            for part in ("C1", reason):
                self.assertIn(part, result.error)
            self.assertEqual((rec.model_calls(), rec.tool_calls(), self.sandbox.calls), ([], [], []))

        refused("tool_untrusted")
        # Given: the tool trusted, the step not
        toolbox = self.owner_toolbox()
        refused("step_untrusted")
        # Given: both trusted, no sandbox
        toolbox.trust_step(self.store.model.read_graph(GRAPH), "C1", OWNER)
        self.sandbox.available = False
        refused("no_sandbox")
        # And: the sound twin, with the sandbox back, is done and calls the model and the sandbox
        self.sandbox.available = True
        result, rec, _ = self.run_skill()
        self.assertEqual((result.status, len(self.sandbox.calls)), ("done", 1), result.error)
        self.assertGreaterEqual(len(rec.model_calls()), 1)

    @mark.req("REQ-CODE-012", "REQ-CODE-016")
    def test_a_code_step_the_sandbox_stops_is_named_with_its_reason(self):
        """TC-CODE-012, 016, record side: when the sandbox gives no result the run ends as an error that names the step and what the sandbox said; the record still says what ran.

        Example: the sandbox answers timeout -> status error, error with "C1" and "timeout", code_steps names C1.
        """
        # Given: a trusted code step and a sandbox that stops it
        toolbox = self.owner_toolbox()
        self.store.save(with_code_step())
        toolbox.trust_step(self.store.model.read_graph(GRAPH), "C1", OWNER)
        self.sandbox.answer = FakeResult("timeout", error={"message": "stopped after 10 s"})
        # When: the skill runs
        result, _, record = self.run_skill()
        # Then: an error naming the step and the reason, and the record has the step
        self.assertEqual((result.status, record["status"]), ("error", "error"))
        for part in ("C1", "timeout"):
            self.assertIn(part, result.error)
        self.assertEqual([item["step"] for item in record["code_steps"]], ["C1"])


if __name__ == "__main__":
    unittest.main()
