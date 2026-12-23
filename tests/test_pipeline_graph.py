"""pipeline_graph.py (G-V2.CONVERT T-CV-03d, FOLDER T-12): the conversion of a pipeline entry into a workflow graph, on small pipelines of its own.
The acceptance test tests/acceptance/test_pipeline_graph.py runs the shipped pipelines; these pin the rules of ID, wire, pick, construct and refusal. Run with: python tests/test_pipeline_graph.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pipeline_graph as pg      # noqa: E402

LIBRARY = {"code.a": {"id": "code.a", "version": 1, "kind": "code", "body": {"function": "a"}},
           "model.m": {"id": "model.m", "version": 1, "kind": "model", "body": {}},
           "tool.t": {"id": "tool.t", "version": 1, "kind": "tool", "body": {"tool": "web_search"}}}


def pipeline(nodes, result="out"):
    return {"id": "p.x", "version": 2, "result": result, "nodes": nodes}


def call(node_id, use="code.a@1", wire=None, output=None):
    node = {"id": node_id, "use": use, "wire": wire or {}}
    if output:
        node["output"] = output
    return node


def reasons(found):
    return [(r["node"], r["reason"]) for r in found["refused"]]


class Calls(unittest.TestCase):
    def test_a_call_reads_its_wires_and_writes_its_output(self):
        """Example: step "a" reads input.claim as "claim" and a literal 5 as "n", writes var.out -> ids step.a, input.claim, literal.a.n, var.out."""
        found = pg.convert(pipeline([call("a", wire={"claim": "$input.claim", "n": 5}, output="out")]), LIBRARY, 120)
        self.assertEqual(found["refused"], [])
        self.assertEqual((found["inputs"], found["result"]), ({"claim": "input.claim"}, "var.out"))
        ids = {n["id"]: n["data"] for n in found["graph"]["nodes"]}
        self.assertEqual(ids["literal.a.n"]["value"], 5)
        edges = {(e["from"], e["to"]): e["data"] for e in found["graph"]["edges"]}
        self.assertEqual(edges[("input.claim", "step.a")]["as"], "claim")
        self.assertEqual(edges[("step.a", "var.out")]["as"], "output")
        self.assertEqual(found["graph"]["id"], "p.x@2")

    def test_a_variable_written_again_is_a_new_version(self):
        """Example: two calls both write "v" -> var.v then var.v#2; a later reader takes var.v#2."""
        found = pg.convert(pipeline([call("a", output="v"), call("b", wire={"x": "$v"}, output="v"), call("c", wire={"x": "$v"}, output="out")]), LIBRARY, 120)
        self.assertEqual(found["refused"], [])
        edges = {(e["from"], e["to"]) for e in found["graph"]["edges"]}
        self.assertIn(("var.v", "step.b"), edges)
        self.assertIn(("var.v#2", "step.c"), edges)

    def test_a_field_of_a_variable_goes_through_a_pick_step(self):
        """Example: "$raw.claims" -> step pick.b.x (code.pick_field) with the settings node {"path": "claims"}."""
        found = pg.convert(pipeline([call("a", output="raw"), call("b", wire={"x": "$raw.claims"}, output="out")]), LIBRARY, 120)
        ids = {n["id"]: n["data"] for n in found["graph"]["nodes"]}
        self.assertEqual(ids["pick.b.x"]["toolbox_id"], pg.PICK)
        self.assertEqual(ids["settings.pick.b.x"]["value"], {"path": "claims"})
        roles = {(e["from"], e["to"]): e["data"] for e in found["graph"]["edges"]}
        self.assertEqual(roles[("settings.pick.b.x", "pick.b.x")], {"role": "settings"})


class Constructs(unittest.TestCase):
    def test_a_loop_is_one_master_node_with_the_largest_max_as_its_stop(self):
        """Example: a loop (max 3) with an inner loop (max 7) -> control.loop master with max_repetitions 7 and max_seconds = the budget."""
        inner = {"id": "inner", "kind": "loop", "max": 7, "body": [call("c", output="out")]}
        outer = {"id": "outer", "kind": "loop", "max": 3, "body": [inner]}
        found = pg.convert(pipeline([outer]), LIBRARY, 90)
        self.assertEqual(found["refused"], [])
        data = {n["id"]: n["data"] for n in found["graph"]["nodes"]}["step.outer"]
        self.assertEqual((data["toolbox_id"], data["type"], data["stop"]), ("control.loop", "master", {"max_seconds": 90, "max_repetitions": 7}))

    def test_a_branch_is_a_plain_transform_and_a_map_without_a_bound_is_noted(self):
        """Example: a branch -> no master type; a map without "max" -> a note naming it."""
        branch = {"id": "br", "kind": "branch", "if": {"ref": "input.q", "op": "true"}, "then": [call("t", output="out")], "else": []}
        found = pg.convert(pipeline([branch]), LIBRARY, 90)
        data = {n["id"]: n["data"] for n in found["graph"]["nodes"]}["step.br"]
        self.assertNotEqual(data.get("type"), "master")
        self.assertEqual(found["notes"], [])
        mapping = {"id": "mp", "kind": "map", "over": "$input.items", "as": "item", "body": [call("m", wire={"x": "$item"}, output="out")]}
        found = pg.convert(pipeline([mapping]), LIBRARY, 90)
        self.assertEqual(found["refused"], [])
        self.assertEqual(found["notes"], ["the map mp has no bound of its own: stopped by max_seconds only"])


class Refusals(unittest.TestCase):
    def test_what_cannot_be_placed_refuses_the_whole_pipeline(self):
        """Example: a missing library node, an unknown kind, an ID used twice, an unknown variable, an unwritten result -> graph None and the reasons."""
        cases = {
            "missing": ([call("a", use="code.zzz@1")], "the library node code.zzz@1 is not available"),
            "kind": ([{"id": "k", "kind": "weird"}], "node kind weird has no place in a graph"),
            "twice": ([call("a", output="out"), call("a")], "the node ID is used twice"),
            "variable": ([call("a", wire={"x": "$ghost"}, output="out")], "the variable ghost is not known at this step"),
            "result": ([call("a", output="other")], "the result variable out is never written"),
        }
        for name, (nodes, reason) in cases.items():
            found = pg.convert(pipeline(nodes), LIBRARY, 120)
            self.assertIsNone(found["graph"], name)
            self.assertIn(reason, [r for _, r in reasons(found)], name)


class Binding(unittest.TestCase):
    def test_bind_skill_adds_the_descriptors_where_a_step_needs_them(self):
        """Example: a model step and a tool step -> descriptor.model {"model": profile, "options"} and descriptor.tool.web_search with edges as model / tool; the input graph is unchanged."""
        found = pg.convert(pipeline([call("m", use="model.m@1", output="x"), call("t", use="tool.t@1", wire={"q": "$x"}, output="out")]), LIBRARY, 120)
        before = len(found["graph"]["nodes"])
        bound = pg.bind_skill(found["graph"], LIBRARY, {"model": {"profile": "light", "options": {"temperature": 0}}}, {"model": {"profile": "full"}})
        self.assertEqual(len(found["graph"]["nodes"]), before)
        data = {n["id"]: n["data"] for n in bound["nodes"]}
        self.assertEqual(data["descriptor.model"]["value"], {"model": "full", "options": {"temperature": 0}})
        self.assertEqual(data["descriptor.tool.web_search"]["value"], {"tool": "web_search", "settings": {}})
        edges = {(e["from"], e["to"]): e["data"]["as"] for e in bound["edges"] if e["from"].startswith("descriptor")}
        self.assertEqual(edges, {("descriptor.model", "step.m"): "model", ("descriptor.tool.web_search", "step.t"): "tool"})

    def test_no_descriptor_is_added_where_no_step_needs_it(self):
        """Example: a graph of code steps only -> no descriptor node."""
        found = pg.convert(pipeline([call("a", output="out")]), LIBRARY, 120)
        bound = pg.bind_skill(found["graph"], LIBRARY, {})
        self.assertEqual(len(bound["nodes"]), len(found["graph"]["nodes"]))


if __name__ == "__main__":
    unittest.main()
