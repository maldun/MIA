# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Order rule of the converted skills (G-V2.CONVERT, task T-CV-03c, A-123 P4, D-251).

The old runner runs the steps of a pipeline in the order of the pipeline; a graph orders
independent nodes by what they read. `order_steps(graph_id, steps)` builds a graph of
data and transform nodes from an ordered list of steps and lets each step read an extra
data node written by the step before it, over an edge with `role: "order"`, so that
`order_of` gives the listed order. The runner uses such an edge for the order only
(REQ-RUN-035). A step is {"id", "toolbox_id", "reads": [(data node id, name)],
"writes": [(data node id, name)]}; the name is the `as` field of the edge. Every step
after the first is chained, also when data flow already forces the order: simple, and
the graph rules (alternation, one writer per data node) hold either way. The input is
not changed.
"""

from collections.abc import Mapping, Sequence
from typing import Any

Json = dict[str, Any]


class _Builder:
    """The nodes and edges of the graph while the steps are added."""

    def __init__(self) -> None:
        self.nodes: dict[str, Json] = {}
        self.edges: list[Json] = []

    def data(self, node_id: str) -> None:
        self.nodes.setdefault(node_id, {"id": node_id, "data": {"type": "data"}})

    def edge(self, start: str, end: str, **fields: str) -> None:
        self.edges.append(
            {"id": f"{start}>{end}", "from": start, "to": end, "data": fields}
        )

    def add_step(self, step: Mapping[str, Any], previous: str | None) -> None:
        step_id = step["id"]
        self.nodes[step_id] = {
            "id": step_id,
            "data": {"type": "transform", "toolbox_id": step["toolbox_id"]},
        }
        for node_id, name in step["reads"]:
            self.data(node_id)
            self.edge(node_id, step_id, **{"as": name})
        for node_id, name in step["writes"]:
            self.data(node_id)
            self.edge(step_id, node_id, **{"as": name})
        if previous is not None:
            # the extra data node is written by the previous step and only read for
            # the order
            order_id = "order-" + previous
            self.data(order_id)
            self.edge(previous, order_id)
            self.edge(order_id, step_id, role="order")


def order_steps(graph_id: str, steps: Sequence[Mapping[str, Any]]) -> Json:
    """The graph of the steps, each one chained to the step before it."""
    builder = _Builder()
    previous = None
    for step in steps:
        builder.add_step(step, previous)
        previous = step["id"]
    return {
        "id": graph_id,
        "context_graph_id": "ctx-" + graph_id,
        "testbench_id": "",
        "description": "steps in the listed order",
        "nodes": list(builder.nodes.values()),
        "edges": builder.edges,
    }
