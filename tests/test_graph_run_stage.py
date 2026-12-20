"""Characterization of the runner of mia_kokoro/graph_run.py: the cases of a Stage that the acceptance tests do not spell out.
Settings, an order edge, `prepare` that does not override a given value, the result forms, a failing node, a trust refusal. No network, no model.
Run with the MIA virtualenv: python tests/test_graph_run_stage.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from graph_model_fakes import data_node, make_edge, make_graph, transform_node  # noqa: E402
from mia_kokoro.graph_run import GraphRunner, Stage  # noqa: E402


def edge(start, end, **data):
    found = make_edge(start, end)
    found["data"] = dict(data)
    return found


def graph(edges, nodes=None):
    return make_graph("g", nodes or [data_node("A", value="a"), transform_node("T"), data_node("B"), data_node("C")], edges)


def run(edges, functions, inputs=None, trust=lambda node_id: "trusted", nodes=None):
    return GraphRunner(trust).run(graph(edges, nodes), functions, inputs or {})


class StageCalls(unittest.TestCase):
    def test_settings_come_from_the_settings_edge_and_inputs_by_name(self):
        seen = []
        stage = Stage(lambda inputs, outputs, node: seen.append((inputs, outputs, node)) or "out")
        edges = [edge("A", "T", **{"as": "x"}), edge("C", "T", role="settings"), edge("T", "B")]
        nodes = [data_node("A", value=1), transform_node("T"), data_node("B", value="old"), data_node("C", value={"k": 2})]
        result = run(edges, {"T": stage}, nodes=nodes)
        self.assertEqual(seen, [({"x": 1}, {"B": "old"}, {"k": 2})])
        self.assertEqual((result.status, result.values["B"]), ("done", "out"))

    def test_an_order_edge_is_no_input_of_a_stage_or_a_plain_function(self):
        seen = []
        edges = [edge("A", "T"), edge("C", "T", role="order"), edge("T", "B")]
        nodes = [data_node("A", value=1), transform_node("T"), data_node("B"), data_node("C", value=9)]
        run(edges, {"T": Stage(lambda inputs, outputs, node: seen.append(inputs))}, nodes=nodes)
        run(edges, {"T": lambda inputs: seen.append(inputs)}, inputs={"A": 1}, nodes=nodes)
        self.assertEqual(seen, [{"A": 1}, {"A": 1}])

    def test_the_run_value_beats_prepare_and_prepare_fills_the_rest(self):
        seen = []
        stage = Stage(lambda inputs, outputs, node: seen.append((inputs, outputs)),
                      prepare=lambda inputs, outputs, node: {"inputs": {"a": "p-a", "b": "p-b"}, "outputs": {"B": "p-B"}})
        edges = [edge("A", "T", **{"as": "a"}), edge("C", "T", **{"as": "b"}), edge("T", "B")]
        run(edges, {"T": stage}, inputs={"A": "given"})
        self.assertEqual(seen, [({"a": "given", "b": "p-b"}, {"B": "p-B"})])

    def test_a_result_with_only_outputs_writes_by_name_and_any_other_goes_to_all(self):
        edges = [edge("A", "T"), edge("T", "B", **{"as": "one"}), edge("T", "C", **{"as": "two"})]
        by_name = run(edges, {"T": Stage(lambda i, o, n: {"outputs": {"one": 1, "two": 2}})})
        self.assertEqual((by_name.values["B"], by_name.values["C"]), (1, 2))
        to_all = run(edges, {"T": Stage(lambda i, o, n: {"outputs": {"one": 1}, "more": 3})})
        self.assertEqual(to_all.values["B"], {"outputs": {"one": 1}, "more": 3})
        self.assertEqual(to_all.values["C"], to_all.values["B"])

    def test_an_unknown_output_name_fails_the_node(self):
        edges = [edge("A", "T"), edge("T", "B")]
        result = run(edges, {"T": Stage(lambda i, o, n: {"outputs": {"nope": 1}})})
        self.assertEqual((result.status, result.named, result.named_status), ("failed", ["T"], None))

    def test_a_plain_function_gets_the_run_values_of_its_inputs_and_writes_to_all_outputs(self):
        edges = [edge("A", "T"), edge("T", "B"), edge("T", "C")]
        result = run(edges, {"T": lambda inputs: sorted(inputs.items())}, inputs={"A": "in"})
        self.assertEqual((result.values["B"], result.values["C"]), ([("A", "in")], [("A", "in")]))

    def test_a_node_that_raises_fails_the_run_and_keeps_the_values_so_far(self):
        def broken(inputs):
            raise RuntimeError("x")
        edges = [edge("A", "T"), edge("T", "B")]
        result = run(edges, {"T": broken}, inputs={"A": "in"})
        self.assertEqual((result.status, result.named, result.values), ("failed", ["T"], {"A": "in"}))


class Refusals(unittest.TestCase):
    def test_an_untrusted_node_refuses_the_run_with_its_status(self):
        result = run([edge("A", "T"), edge("T", "B")], {"T": lambda inputs: 1}, trust=lambda node_id: "untrusted")
        self.assertEqual((result.status, result.named, result.named_status), ("refused", ["T"], "untrusted"))

    def test_an_unknown_trust_status_counts_as_untrusted(self):
        result = run([edge("A", "T"), edge("T", "B")], {"T": lambda inputs: 1}, trust=lambda node_id: "maybe")
        self.assertEqual((result.status, result.named_status), ("refused", "maybe"))

    def test_broken_wiring_of_a_stage_is_refused_without_a_status(self):
        edges = [edge("A", "T"), edge("T", "B", **{"as": "same"}), edge("T", "C", **{"as": "same"})]
        result = run(edges, {"T": Stage(lambda i, o, n: 1)})
        self.assertEqual((result.status, result.named, result.named_status), ("refused", ["T"], None))

    def test_a_rule_break_is_refused_before_the_trust_check(self):
        asked = []
        result = run([edge("A", "B")], {}, trust=lambda node_id: asked.append(node_id) or "untrusted")
        self.assertEqual((result.status, result.named_status, asked), ("refused", None, []))

    def test_the_result_is_a_named_tuple_of_four(self):
        result = run([edge("A", "T"), edge("T", "B")], {"T": lambda inputs: 1})
        self.assertEqual(result._fields, ("status", "named", "named_status", "values"))


if __name__ == "__main__":
    unittest.main()
