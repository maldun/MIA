"""Acceptance tests of the builder as a stored workflow (G-V4.BUILDER, A-293, protected after the plan gate): TC-CGB-001 to TC-CGB-004.
The skill `context_build` (skills/context_build.md, pipeline `context.build`) is converted as RUN's checks convert every skill
(rules_graphs.converted_skill), stored in a throw-away files store (TR-RUN-009) and run by Core from the store (RUN's path, REQ-RUN-042),
on the scripted model of F-1 (TR-BUILDER-003). Inputs of the skill: {"name", "text", "sha256"} (the build route reads the document first,
REQ-CGB-005 to 008); its answer is the IF-107 record. Red until the skill and its pipeline exist.
Run with: python tests/acceptance/test_builder_workflow.py"""
import hashlib
import json
import os
import tempfile
import unittest

from builder_common import REPO, builder
from markers import mark
import builder_fixtures as fx
from if_107_builder_result import problems
from mia_kokoro.library_constants import DEFAULT_LIBRARY_DIR   # the core's own files (D-1060, A-390)

STEPS = ["read", "flag", "chunk", "map", "merge", "collect"]          # REQ-CGB-002, in this order; the map holds the model steps and the checks


def f1_inputs():
    text = fx.f1_text()
    return {"name": "F-1.md", "text": text, "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}


def scripted():
    from call_recording import ScriptedModel
    return ScriptedModel([lambda messages: json.dumps(fx.f1_model(messages))] * 40)


class StoredWorkflow(unittest.TestCase):
    def setUp(self):
        from run_store import ThrowAwayStore
        self.store = ThrowAwayStore()
        self.addCleanup(self.store.close)
        self.folder = tempfile.mkdtemp(prefix="builder-run-")

    def stored_graph(self):
        from rules_graphs import converted_skills
        graphs = dict(converted_skills())
        self.assertIn("context_build.md", graphs, "the skill context_build (skills/context_build.md, pipeline context.build) is not built yet")
        graph = graphs["context_build.md"]
        self.store.save(graph)
        return graph

    def run_core(self, inputs):
        from call_recording import Recording, RecordingModel
        from core import Core
        from library import Library
        from run_store import SKILLS, LIBRARY, scripted_tools
        rec = Recording()
        core = Core(SKILLS, Library(LIBRARY), self.folder, model=RecordingModel(scripted(), rec), tools=scripted_tools(rec), graph_store=self.store)
        return core.run("context_build", inputs, started_by="command"), core

    @mark.req("REQ-CGB-001")
    def test_the_builder_is_a_stored_workflow(self):
        """TC-CGB-001: context.build is a workflow graph without a broken rule, and a builder run runs it from the store.
        Example: the run record names the stored graph and its version 1."""
        # Given the skill's graph stored in a throw-away store
        import graph_rule_set
        graph = self.stored_graph()
        # Then it is a workflow with no broken rule
        self.assertEqual(graph.get("kind", "workflow"), "workflow")
        self.assertEqual(graph_rule_set.rule_report(graph), [])
        # When Core runs the skill on F-1
        result, core = self.run_core(f1_inputs())
        # Then it ran from the stored graph
        from run_store import run_record
        record = run_record(core, result)
        self.assertEqual((record.get("graph"), record.get("graph_version")), (graph["id"], 1))
        self.assertEqual(result.status, "done")

    @mark.req("REQ-CGB-002", "REQ-CGB-021")
    def test_its_steps_from_the_document_to_the_checked_proposals(self):
        """TC-CGB-002: the pipeline context.build has the steps read, flag, chunk, map (the two model steps and the checks), merge, collect,
        and the merge reads what the checks passed.
        Example: the ids of the top-level nodes are read, flag, chunk, map, merge, collect."""
        # Given the library entry of the pipeline
        path = os.path.join(DEFAULT_LIBRARY_DIR, "pipelines", "context.build")
        self.assertTrue(os.path.isdir(path), "the pipeline context.build is not built yet")
        latest = sorted(os.listdir(path), key=lambda n: int(n.split(".")[0]))[-1]
        pipeline = json.load(open(os.path.join(path, latest), encoding="utf-8"))
        # When its nodes are listed
        ids = [n["id"] for n in pipeline["nodes"]]
        # Then the six steps in order, the map holding both model steps and the checks
        self.assertEqual(ids, STEPS)
        body = [n.get("use", "") for n in pipeline["nodes"][3].get("body", [])]
        self.assertEqual(sum(1 for u in body if u.startswith("view.")), 2)
        self.assertTrue(any(u.startswith("check.") or u.startswith("code.") for u in body))
        # And the merge reads the output of the map
        self.assertIn(pipeline["nodes"][3]["output"], json.dumps(pipeline["nodes"][4].get("wire", {})))

    @mark.req("REQ-CGB-003")
    def test_a_run_is_recorded_like_any_run(self):
        """TC-CGB-003: the run's answer is an IF-107 record naming MP-light and the document with its SHA-256; the run record holds the
        skill, the stored graph and version and the inputs with name and hash.
        Example: answer["document"]["sha256"] == the SHA-256 of F-1's text."""
        # Given the stored graph and F-1
        self.stored_graph()
        inputs = f1_inputs()
        # When Core runs the skill
        result, core = self.run_core(inputs)
        # Then the answer is an IF-107 record of MP-light on F-1
        answer = result.answer if isinstance(result.answer, dict) else json.loads(result.answer)
        self.assertEqual(problems(answer, measured=builder().MEASURED), [])        # the record follows the code's pairs (D-882)
        self.assertEqual((answer["model"], answer["document"]["name"], answer["document"]["sha256"]), ("MP-light", "F-1.md", inputs["sha256"]))
        # And the run record names the skill and the inputs
        from run_store import run_record
        record = run_record(core, result)
        self.assertEqual(record["skill"], "context_build")
        self.assertIn(inputs["sha256"], json.dumps(record["input"]))

    @mark.req("REQ-CGB-004")
    def test_the_workflow_writes_into_no_context_graph(self):
        """TC-CGB-004: two context graphs in the store keep their versions after builder runs on F-1 and on F-3.
        Example: ctx.t stays at version 1, ctx.u at version 3."""
        # Given ctx.t at version 1 and ctx.u at version 3 beside the stored workflow
        self.stored_graph()
        base = {"kind": "context", "context_graph_id": "", "testbench_id": "", "description": "", "nodes": [], "edges": []}
        self.store.save(dict(base, id="ctx.t"))
        for n in range(3):
            self.store.save(dict(base, id="ctx.u", description="version %d" % (n + 1)))
        # When the workflow runs on F-1 and on F-3
        self.run_core(f1_inputs())
        self.run_core({"name": "F-3.md", "text": fx.F3_TEXT, "sha256": hashlib.sha256(fx.F3_TEXT.encode()).hexdigest()})
        # Then neither context graph has a new version
        self.assertEqual([v["version"] for v in self.store.graph_versions("ctx.t")], [1])
        self.assertEqual([v["version"] for v in self.store.graph_versions("ctx.u")], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
