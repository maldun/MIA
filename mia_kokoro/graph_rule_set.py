# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The rule set of graphs in stored form (N-3.2 Graph tables, IF-301 v4, A-170).

G-V4.GRAPHAPI.RULES T-01, REQ-GTB-033 to REQ-GTB-052. The registry of kinds is the one
place where the rules of a stored graph are written (FR-63, D-404): per kind its rules
in a fixed order, and whether a graph of that kind can run (FR-64).
  workflow: eight rules, local facts first and the cycle last (D-375); the cycle is
            asked only while rules 1 and 3 are kept (Q-5)
  context:  since IF-301 v6 (A-225, REQ-GTB-035) eight rules: `header` first, rules 1,
            3 and 4 of the same definitions (Q-3), then `category`, `budget`,
            `source_note`, `relation`, each cause named by one item only (D-641 (2),
            ASM-14); a context graph cannot run

kinds()                       -> {kind: {"rules": [...], "runs": bool}}, a copy
rule_report(graph)            -> [{"rule", "parts", "text"}], every broken rule in the
                                 registry's order; [] when every rule is kept
run_check(graph, given=None)  -> {"status": "refused" | "ready",
                                  "broken": [{"kind", "rule", "parts", "text", ...}]}
load(graph)                   -> networkx.MultiDiGraph of the well-formed steps and
                                 connections (IF-301 v5, A-187)
order_of(graph)               -> the step IDs, every step after the steps it reads from
                                 (REQ-WFM-166, 167; moved here by A-190)

`graph` is {"kind"?, "nodes": [{"id", "data"}], "edges": [{"id", "from", "to", "data"}]}
with local IDs; no `kind` means workflow (REQ-GTB-038). Any input gives an answer, never
an exception (REQ-GTB-040, D-418 (2)). The document form keeps graph_rules.py (Q-6).
Since IF-301 v5 (G-V4.GRAPHAPI.RUN): rules 1 to 4 read the stored form, where malformed
items are seen; the others and the unsupplied inputs read the loaded graph of `load`
(REQ-GTB-059), its connections in their stored order. Adapted from the prototype
graph_rules_proto.py (reuse map R3). The rules themselves are in graph_rule_checks.
"""

import copy
from collections.abc import Iterable
from typing import Any

import networkx

from . import graph_tables
from .graph_constants import TEXTS
from .graph_rule_checks import (
    Loaded,
    View,
    data_of,
    in_stored_order,
    is_data,
    text_of,
)
from .graph_rule_constants import RULES
from .json_types import Json, is_dict, is_list

__all__ = [
    "KINDS",
    "RULES",
    "TEXTS",
    "kinds",
    "load",
    "order_of",
    "rule_report",
    "run_check",
]

KINDS: dict[str, dict[str, Any]] = {
    "workflow": {
        "rules": [
            "step_identity",
            "step_kind",
            "connection_endpoints",
            "duplicate_connection",
            "adjacency",
            "single_writer",
            "stop_limit",
            "cycle",
        ],
        "runs": True,
    },
    "context": {
        "rules": [
            "header",
            "step_identity",
            "connection_endpoints",
            "duplicate_connection",
            "category",
            "budget",
            "source_note",
            "relation",
        ],
        "runs": False,
    },
}


def kinds() -> dict[str, dict[str, Any]]:
    """The registry of kinds (REQ-GTB-033 to 036).

    A copy, so a caller's change does not reach it.
    """
    return copy.deepcopy(KINDS)


def _graph_kind(graph: Json) -> str | None:
    """The kind of a graph: workflow when it names none.

    None when the kind is not in the registry.
    """
    kind = graph.get("kind", "workflow")
    return kind if isinstance(kind, str) and kind in KINDS else None


def _loaded_id(item: Any) -> str | None:
    value = item.get("id") if is_dict(item) else None
    return value if isinstance(value, str) and value else None


def _steps(nodes: Iterable[Any]) -> tuple[list[str], list[Json]]:
    """(parts of rule 1, the existing steps).

    A step that is not an object, has no non-empty text ID or repeats an earlier ID is
    rule 1.
    """
    bad: list[str] = []
    steps: list[Json] = []
    seen: set[str] = set()
    for node in nodes:
        sid = node.get("id") if is_dict(node) else node
        if is_dict(node) and isinstance(sid, str) and sid and sid not in seen:
            steps.append(node)
        else:
            bad.append(text_of(sid))
        if isinstance(sid, str):
            seen.add(sid)
    return bad, steps


def _well_formed_connection(edge: Any, types: Iterable[str]) -> bool:
    """A connection that is an object with a text ID and ends that name steps."""
    if not is_dict(edge) or _loaded_id(edge) is None:
        return False
    start, end = edge.get("from"), edge.get("to")
    return (
        isinstance(start, str)
        and isinstance(end, str)
        and start in types
        and end in types
    )


def _connections(
    edges: Iterable[Any], types: Iterable[str]
) -> tuple[list[str], list[Json]]:
    """(parts of rule 3, the connections that are objects).

    Rule 3 is a connection that is not an object, whose ID is not a non-empty text
    (A-189: `load` leaves it out, so the rules on the loaded graph would not see it) or
    whose ends name no existing step.
    """
    bad: list[str] = []
    objects: list[Json] = []
    for edge in edges:
        if not _well_formed_connection(edge, types):
            bad.append(text_of(edge.get("id") if is_dict(edge) else edge))
        if is_dict(edge):
            objects.append(edge)
    return bad, objects


def _view(graph: Json) -> View:
    """The stored form read once for the rules that see malformed items (1 to 4).

    And the loaded graph for the others (REQ-GTB-059); `nodes` or `edges` that is not a
    list is rule 1 or rule 3 with that part (D-418 (2)).
    """
    nodes, edges = graph.get("nodes", []), graph.get("edges", [])
    identity: list[str] = []
    endpoints: list[str] = []
    if not is_list(nodes):
        identity, nodes = ["nodes"], []
    if not is_list(edges):
        endpoints, edges = ["edges"], []
    bad_steps, steps = _steps(nodes)
    bad_edges, objects = _connections(edges, {s["id"] for s in steps})
    view: View = {
        "identity": identity + bad_steps,
        "endpoints": endpoints + bad_edges,
        "steps": steps,
        "edges": objects,
        "loaded": load(graph),
    }
    if _graph_kind(graph) == "context":
        # the header is read once, with the functions of the record guard, so the two
        # cannot disagree
        view.update(
            graph=graph,
            all_nodes=nodes,
            all_edges=edges,
            header=graph_tables.header_parts(graph),
            schemas=graph_tables.category_schemas(graph),
        )
    return view


def _item(rule: str, parts: list[Any]) -> Json:
    return {"rule": rule, "parts": parts, "text": TEXTS[rule]}


def rule_report(graph: Any) -> list[Json]:
    """Every broken rule of the graph's kind, in the registry's order.

    Never only the first.

    Requirements: REQ-GTB-037 to 048.
    """
    if not is_dict(graph):
        return [_item("step_identity", ["graph"])]
    kind = _graph_kind(graph)
    if kind is None:
        return [_item("unknown_kind", [text_of(graph.get("kind"))])]
    view = _view(graph)
    report: list[Json] = []
    for rule in KINDS[kind]["rules"]:
        parts = RULES[rule](view)
        if parts:
            # a cycle keeps its first step repeated at the end; other parts are named
            # once
            report.append(
                _item(rule, parts if rule == "cycle" else list(dict.fromkeys(parts)))
            )
    return report


def _is_unsupplied(
    loaded: Loaded,
    connection: tuple[Any, Any, Any, Json],
    given: set[str],
) -> bool:
    """True for a connection that reads a data step with no writer, value or input."""
    source, target, _, attributes = connection
    if loaded.nodes[target]["data"].get("type") not in ("transform", "master"):
        return False
    if not is_data(loaded, source) or attributes["data"].get("role") in (
        "settings",
        "order",
    ):
        return False
    return (
        loaded.in_degree(source) == 0
        and loaded.nodes[source]["data"].get("value") is None
        and source not in given
    )


def _unsupplied(graph: Json, given: set[str]) -> list[Json]:
    """Every input of a transform or master step whose data step has nothing.

    An input is a connection from a data step, not settings or order. The data step has
    no writer, no value other than null in the graph and is not given; in the order of
    the connections, repeats kept (REQ-GTB-051).
    """
    loaded = load(graph)
    return [
        {
            "kind": "input",
            **_item("unsupplied_input", [connection[0]]),
            "step": connection[1],
            "input": connection[0],
        }
        for connection in in_stored_order(loaded)
        if _is_unsupplied(loaded, connection, given)
    ]


def _given_ids(given: Any) -> set[str]:
    """The data step IDs a run gives values for.

    The keys of a mapping, the items of a list or set. Anything else, and any item that
    cannot be an ID, counts as nothing given, so run_check never raises on the caller's
    argument either (IF-301 v4: "never raises"; T-01 finding, D-423).
    """
    try:
        items: list[Any] = list(given or ())
    except TypeError:
        return set()
    return {i for i in items if isinstance(i, str)}


def _cannot_run(graph: Json) -> Json | None:
    """The one item of a graph whose kind is unknown or cannot run, else None."""
    kind = _graph_kind(graph)
    if kind is not None and KINDS[kind]["runs"]:
        return None
    rule = "unknown_kind" if kind is None else "kind_cannot_run"
    return {"kind": "kind", **_item(rule, [text_of(graph.get("kind"))])}


def run_check(graph: Any, given: Any = None) -> Json:
    """What stops a run before its first step, in the order kind, rules, inputs.

    Requirements: REQ-GTB-049 to 051, D-416 (3). A kind that is unknown or cannot run
    is the only item; `given` counts by its keys, so a value of None counts as given.
    """
    if is_dict(graph):
        refused = _cannot_run(graph)
        if refused:
            return {"status": "refused", "broken": [refused]}
    broken = [{"kind": "rule", **r} for r in rule_report(graph)]
    if is_dict(graph):
        broken += _unsupplied(graph, _given_ids(given))
    return {"status": "refused" if broken else "ready", "broken": broken}


def order_of(graph: Any) -> list[Any]:
    """The step IDs of a stored graph, every step after the steps it reads from.

    Requirements: REQ-WFM-166; also used by the run, N-2.4.1; here since A-190,
    REQ-RUN-047. A queue over the loaded graph (D-480): first the steps that read from
    no step, in their stored position, then each step as soon as the last connection
    into it is passed, in the stored order of the connections, so ties go
    first-ready-first (REQ-WFM-167), as before the loaded graph.
    """
    loaded = load(graph)
    open_inputs: dict[Any, int] = dict(loaded.in_degree())
    order = [step for step, count in open_inputs.items() if count == 0]
    for step in order:  # the list grows while it is walked
        successors = sorted(
            loaded.out_edges(step, data="position"), key=lambda edge: edge[2]
        )
        for _, nxt, _ in successors:
            open_inputs[nxt] -= 1
            if open_inputs[nxt] == 0:
                order.append(nxt)
    return order


def _add_steps(loaded: Loaded, nodes: Any) -> None:
    """The well-formed steps as nodes, each ID once."""
    for position, step in enumerate(nodes if is_list(nodes) else []):
        step_id = _loaded_id(step)
        if step_id is not None and step_id not in loaded:
            loaded.add_node(
                step_id, data=copy.deepcopy(data_of(step)), position=position
            )


def _add_connections(loaded: Loaded, edges: Any) -> None:
    """The well-formed connections as edges keyed by their ID, each ID once."""
    seen: set[str] = set()
    for position, connection in enumerate(edges if is_list(edges) else []):
        edge_id = _loaded_id(connection)
        if edge_id is None or edge_id in seen:
            continue
        seen.add(edge_id)
        start, end = connection.get("from"), connection.get("to")
        if (
            isinstance(start, str)
            and isinstance(end, str)
            and start in loaded
            and end in loaded
        ):
            loaded.add_edge(
                start,
                end,
                key=edge_id,
                data=copy.deepcopy(data_of(connection)),
                position=position,
            )


def load(graph: Any) -> Loaded:
    """IF-301 v5 (A-187): the stored form as one networkx MultiDiGraph, from copies.

    Requirements: REQ-GTB-053 to 058. A step is a node keyed by its ID, a connection an
    edge keyed by its ID (two connections between the same steps stay two edges); both
    carry `data` ({} when it is no object, D-481) and `position`, their index in the
    stored form, which orders ties (REQ-WFM-167). Malformed items are left out and
    nothing raises: the rule report names them from the stored form (REQ-GTB-057).
    """
    loaded = networkx.MultiDiGraph()
    if not is_dict(graph):
        return loaded
    loaded.graph.update(
        copy.deepcopy({k: v for k, v in graph.items() if k not in ("nodes", "edges")})
    )
    loaded.graph.setdefault("kind", "workflow")
    _add_steps(loaded, graph.get("nodes"))
    _add_connections(loaded, graph.get("edges"))
    return loaded
