# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The graph rules of FR-7, shared by the Graph tables and the workflow management.

Requirements: REQ-GTB-002. A workflow or context graph is
{"nodes": [{"id", "kind": "process" | "data", "session": bool,
            "stop": {"max_cycles", "max_seconds"}}],
 "edges": [{"from", "to"}]}.

  R1  node_identity               every node has a unique, non-empty text id and a kind;
                                  every edge joins two known ids
  R2  adjacent_data_nodes         no edge joins two data nodes (two processes that read
                                  the same input share one data node)
  R3  adjacent_process_nodes      no edge joins two process nodes
  R4  session_stopping_criterion  a session node has a max_cycles or max_seconds, and
                                  each one given is an integer >= 1 (not a bool, D-160)
  R5  cycle                       the graph is a DAG; a cycle is reported by its ids,
                                  the first repeated at the end

violation() reports the first broken rule it finds: node identity of the nodes, then
each edge in turn (its identity, then the adjacency rules), then the sessions, then the
cycle. So the order R1..R5 holds per edge, not across the whole graph; a fixed rule
order is FB-02 (D-160).
"""

from collections.abc import Iterator, Mapping, Sequence
from typing import Any

from .graph_constants import NODE_KINDS as KINDS
from .json_types import Json, is_dict, is_list

Violation = tuple[str, Any] | None

_ON_PATH = 1  # the state of a node on the current path of the cycle search
_FINISHED = 2


def _node_violation(nodes: Sequence[Any], kind: dict[str, Json]) -> Violation:
    """The first node without a good identity; fills `kind` with the nodes by id."""
    for node in nodes:
        nid = node.get("id") if is_dict(node) else None
        if (
            not nid
            or not isinstance(nid, str)
            or nid in kind
            or node.get("kind") not in KINDS
        ):
            return "node_identity", nid
        kind[nid] = node
    return None


def _edge_violation(edges: Sequence[Any], kind: Mapping[str, Json]) -> Violation:
    """The first edge that has no known ends or joins two nodes of one kind."""
    for edge in edges:
        a, b = (edge.get("from"), edge.get("to")) if is_dict(edge) else (None, None)
        if (
            not isinstance(a, str)
            or not isinstance(b, str)
            or a not in kind
            or b not in kind
        ):
            return "node_identity", f"{a}->{b}"
        if kind[a]["kind"] == kind[b]["kind"]:
            rule = (
                "adjacent_data_nodes"
                if kind[a]["kind"] == "data"
                else "adjacent_process_nodes"
            )
            return rule, f"{a}->{b}"
    return None


def _session_violation(kind: Mapping[str, Json]) -> Violation:
    """The first session node that has no good stop."""
    for nid, node in kind.items():
        is_session = node["kind"] == "process" and node.get("session")
        if is_session and not _stops(node.get("stop") or {}):
            return "session_stopping_criterion", nid
    return None


def violation(doc: Any) -> Violation:
    """Return (rule, detail) for the first broken rule, or None for a valid graph."""
    nodes = doc.get("nodes") if is_dict(doc) else None
    edges = doc.get("edges") if is_dict(doc) else None
    if not is_list(nodes) or not is_list(edges):
        return "node_identity", "nodes and edges must be lists"
    kind: dict[str, Json] = {}
    found = (
        _node_violation(nodes, kind)
        or _edge_violation(edges, kind)
        or _session_violation(kind)
    )
    if found:
        return found
    cycle = _cycle(list(kind), edges)
    return ("cycle", cycle) if cycle else None


def _stops(stop: Any) -> bool:
    """A session stops when it has a limit and every limit given is a positive integer.

    The stop must be a dict with at least one limit, and every limit given is a
    positive integer (D-160); null is not given. A malformed stop is a broken rule, not
    an exception (TB-edit), and the cost estimate multiplies by max_cycles only after
    this check.
    """
    if not is_dict(stop):
        return False
    given = [
        stop[key] for key in ("max_cycles", "max_seconds") if stop.get(key) is not None
    ]
    return bool(given) and all(_positive_integer(limit) for limit in given)


def _positive_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _open_successor(successors: Iterator[str], state: Mapping[str, int]) -> str | None:
    """The next successor that is not finished (on the path or not yet seen)."""
    for nxt in successors:
        if state.get(nxt) != _FINISHED:
            return nxt
    return None


def _walk(
    start: str,
    out: Mapping[str, list[str]],
    state: dict[str, int],
    path: list[str],
) -> list[str] | None:
    """Depth first from one start node, iterative; a cycle found, else None."""
    stack = [(start, iter(out[start]))]
    state[start] = _ON_PATH
    path.append(start)
    while stack:
        node, successors = stack[-1]
        nxt = _open_successor(successors, state)
        if nxt is None:
            state[node] = _FINISHED
            path.pop()
            stack.pop()
        elif state.get(nxt) == _ON_PATH:
            first = path.index(nxt)
            return [*path[first:], nxt]
        else:
            state[nxt] = _ON_PATH
            path.append(nxt)
            stack.append((nxt, iter(out[nxt])))
    return None


def _cycle(ids: Sequence[str], edges: Sequence[Json]) -> list[str] | None:
    """A cycle as a list of ids with the first repeated at the end, or None.

    Iterative, so a long chain does not hit the recursion limit.
    """
    out: dict[str, list[str]] = {i: [] for i in ids}
    for edge in edges:
        out[edge["from"]].append(edge["to"])
    state: dict[str, int] = {}
    path: list[str] = []
    for start in ids:
        if start not in state:
            found = _walk(start, out, state, path)
            if found:
                return found
    return None
