"""Acceptance test of the read stage inside a workflow (G-V4.BUILDER, A-301, protected once installed): TC-CGB-050 (HR-014, OC-3).
A stored-form workflow (IF-301): the data node `descriptor.context` and the run input `input.question` wired into a step `code.read_context`,
its output into a model step whose template names {{context.text}}, run by the GraphRunner over the toolbox as a stored skill runs
(skill_converter.run_converted's set-up). The store is a fake GraphModel; the model records the prompt it gets. The model step's library node is
a test node in a throw-away copy of library/nodes (no shipped model node reads a context graph yet, D-530).
Run with: python tests/acceptance/test_builder_read_stage.py"""
import json
import os
import shutil
import tempfile
import unittest

from builder_common import REPO, builder
from markers import mark
import builder_fixtures as fx

import common_operations          # noqa: E402  (builder_common put the repository on the path)
import control_flow
import skill_converter
from graph_run import GraphRunner
from mia_agent import Storage
from storage_files import FileBackend
from toolbox import Toolbox
from workflow_library import WorkflowLibrary

STEP = {"id": "view.answer_with_context", "version": 1, "kind": "model", "title": "Answer with the context", "description": "test node of TC-CGB-050",
        "tags": [], "inputs": {"schema": {"type": "object"}}, "outputs": {"schema": {}},
        "body": {"system": "", "schema": None, "template": "Known:\n{{context.text}}\n\nQuestion: {{question}}", "retries": 0, "plain": "answering"},
        "cost": {"seconds": 1}, "safety": {"reads_web": False, "runs_code": False}, "status": "draft", "origin": {"by": "manual", "note": "TC-CGB-050"}}
QUESTION = "alpha beta"


class Graphs:
    """GraphModel's two reading calls over {graph id: [stored graphs]}, version numbers from 1"""
    def __init__(self, graphs):
        self.graphs = graphs

    def graph_versions(self, graph_id):
        return [{"version": n + 1} for n in range(len(self.graphs[graph_id]))]

    def read_graph(self, graph_id, version=None):
        return self.graphs[graph_id][-1 if version is None else version - 1]


class Recording:
    def __init__(self):
        self.prompts = []

    def chat(self, messages, **unused):
        self.prompts.append(messages[-1]["content"])
        return "ok"


def ctx_t():
    """ctx.t: version 1 alpha; version 2 alpha, beta, gamma and two items marked proposed"""
    return Graphs({"ctx.t": [
        {"id": "ctx.t", "nodes": [fx.item("a", "alpha")], "edges": []},
        {"id": "ctx.t", "nodes": [fx.item("a", "alpha"), fx.item("p1", "alpha proposed", proposed=True), fx.item("b", "beta"),
                                  fx.item("g", "gamma"), fx.item("p2", "beta proposed", proposed=True)], "edges": []}]})


def workflow(descriptor):
    data = lambda node_id, value=None: {"id": node_id, "data": {"type": "data", **({"value": value} if value is not None else {})}}      # noqa: E731
    step = lambda node_id, tid: {"id": node_id, "data": {"type": "transform", "toolbox_id": tid}}                                      # noqa: E731
    wire = lambda a, b, name: {"id": "%s>%s" % (a, b), "from": a, "to": b, "data": {"as": name}}                                        # noqa: E731
    return {"id": "t@1", "nodes": [data("input.question"), data("descriptor.context", descriptor), data("descriptor.model", {"model": "light", "options": {}}),
                                   step("step.read", "code.read_context"), data("var.context"), step("step.answer", STEP["id"]), data("var.answer")],
            "edges": [wire("descriptor.context", "step.read", "descriptor"), wire("input.question", "step.read", "question"),
                      wire("step.read", "var.context", "output"), wire("var.context", "step.answer", "context"),
                      wire("input.question", "step.answer", "question"), wire("descriptor.model", "step.answer", "model"),
                      wire("step.answer", "var.answer", "output")]}


class ReadStageInAWorkflow(unittest.TestCase):
    def setUp(self):
        self.lib = tempfile.mkdtemp(prefix="tc-cgb-050-")
        self.addCleanup(shutil.rmtree, self.lib, True)
        shutil.copytree(os.path.join(REPO, "library", "nodes"), os.path.join(self.lib, "nodes"))
        os.makedirs(os.path.join(self.lib, "nodes", STEP["id"]))
        with open(os.path.join(self.lib, "nodes", STEP["id"], "1.json"), "w") as f:
            json.dump(STEP, f)

    def run_once(self, descriptor):
        model, box_dir = Recording(), tempfile.mkdtemp(prefix="tc-cgb-050-box-")
        self.addCleanup(shutil.rmtree, box_dir, True)
        common_operations.reset()
        common_operations.register_model("light", model)
        common_operations.register_run(budget={}, tool_keys={}, door=None, door_tools=None, run_id="tc-cgb-050")
        for name, function in builder().build_read_context(ctx_t()).items():
            common_operations.bind(name, function)
        box = Toolbox(WorkflowLibrary(Storage(FileBackend(box_dir))), lambda account: True, skill_converter._NoEvents())
        box.seed_shipped(os.path.join(self.lib, "nodes"))
        box.seed_controls()
        nodes = skill_converter._latest_nodes(os.path.join(self.lib, "nodes"))
        common_operations.register_control(skill_converter._node_call(box, nodes, {"profile": "light"}), control_flow.Limits(seconds=60))
        graph = workflow(descriptor)
        stages, trust = skill_converter.stages_from_toolbox(graph, box)
        result = GraphRunner(trust).run(graph, stages, {"input.question": QUESTION})
        return result.values["var.context"], model.prompts

    @mark.req("HR-014")
    def test_a_step_reads_the_confirmed_part(self):
        """TC-CGB-050: pinned to version 1, the model step gets alpha; unpinned, the newest version's confirmed items by overlap with the question
        (alpha, beta, then gamma), never an item marked proposed; the read stage's output names graph and version.
        Example: unpinned, the prompt is "Known:\\n[1] alpha\\n[2] beta\\n[3] gamma\\n\\nQuestion: alpha beta"."""
        # Given ctx.t in two versions, a pinned and an unpinned descriptor
        pinned, newest = {"graph": "ctx.t", "version": 1, "budget": 100}, {"graph": "ctx.t", "budget": 100}
        # When the workflow runs once with each
        read_1, prompts_1 = self.run_once(pinned)
        read_2, prompts_2 = self.run_once(newest)
        # Then the step's input holds exactly the hand-computed items, and no proposed item
        self.assertEqual(prompts_1, ["Known:\n[1] alpha\n\nQuestion: alpha beta"])
        self.assertEqual(prompts_2, ["Known:\n[1] alpha\n[2] beta\n[3] gamma\n\nQuestion: alpha beta"])
        self.assertNotIn("proposed", prompts_2[0])
        # And the read stage's event names graph and version
        self.assertEqual((read_1["event"]["graph"], read_1["event"]["version"]), ("ctx.t", 1))
        self.assertEqual((read_2["event"]["graph"], read_2["event"]["version"]), ("ctx.t", 2))
        # And the run's events hold the second run's read as one event of kind context_read (REQ-CGB-037, A-311)
        reads = [e for e in common_operations.run_events() if e.get("kind") == "context_read"]
        self.assertEqual([(e["graph"], e["version"]) for e in reads], [("ctx.t", 2)])


if __name__ == "__main__":
    unittest.main()
