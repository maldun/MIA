"""Characterization of mia_kokoro.graph_order.order_steps: the whole graph of three chained steps, and an empty list. No network, no model.
Run with the MIA virtualenv: python tests/test_graph_order.py
"""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mia_kokoro.graph_order import order_steps  # noqa: E402

STEPS = [
    {"id": "s1", "toolbox_id": "t1", "reads": [("d0", "x")], "writes": [("d1", "y")]},
    {"id": "s2", "toolbox_id": "t2", "reads": [("d1", "y")], "writes": [("d2", "z")]},
    {"id": "s3", "toolbox_id": "t3", "reads": [], "writes": []},
]
EXPECTED = {'id': 'g',
 'context_graph_id': 'ctx-g',
 'testbench_id': '',
 'description': 'steps in the listed order',
 'nodes': [{'id': 's1', 'data': {'type': 'transform', 'toolbox_id': 't1'}},
           {'id': 'd0', 'data': {'type': 'data'}},
           {'id': 'd1', 'data': {'type': 'data'}},
           {'id': 's2', 'data': {'type': 'transform', 'toolbox_id': 't2'}},
           {'id': 'd2', 'data': {'type': 'data'}},
           {'id': 'order-s1', 'data': {'type': 'data'}},
           {'id': 's3', 'data': {'type': 'transform', 'toolbox_id': 't3'}},
           {'id': 'order-s2', 'data': {'type': 'data'}}],
 'edges': [{'id': 'd0>s1', 'from': 'd0', 'to': 's1', 'data': {'as': 'x'}},
           {'id': 's1>d1', 'from': 's1', 'to': 'd1', 'data': {'as': 'y'}},
           {'id': 'd1>s2', 'from': 'd1', 'to': 's2', 'data': {'as': 'y'}},
           {'id': 's2>d2', 'from': 's2', 'to': 'd2', 'data': {'as': 'z'}},
           {'id': 's1>order-s1', 'from': 's1', 'to': 'order-s1', 'data': {}},
           {'id': 'order-s1>s2', 'from': 'order-s1', 'to': 's2', 'data': {'role': 'order'}},
           {'id': 's2>order-s2', 'from': 's2', 'to': 'order-s2', 'data': {}},
           {'id': 'order-s2>s3', 'from': 'order-s2', 'to': 's3', 'data': {'role': 'order'}}]}


class OrderSteps(unittest.TestCase):
    def test_three_chained_steps_give_the_whole_graph(self):
        self.assertEqual(order_steps("g", STEPS), EXPECTED)

    def test_the_input_is_not_changed(self):
        before = copy.deepcopy(STEPS)
        order_steps("g", STEPS)
        self.assertEqual(STEPS, before)

    def test_no_steps_give_an_empty_graph(self):
        graph = order_steps("g", [])
        self.assertEqual((graph["nodes"], graph["edges"]), ([], []))
        self.assertEqual(graph["context_graph_id"], "ctx-g")


if __name__ == "__main__":
    unittest.main()
