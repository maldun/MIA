# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The rules of a stored graph, one function each (N-3.2, IF-301 v4 and v6).

graph_rule_set holds the registry of kinds, which rules each kind has, and the report.
A rule here takes the view of a graph (the stored form read once, the loaded graph, for
a context graph also its header) and gives the parts it names: step or connection IDs.
Any input gives an answer, never an exception (REQ-GTB-040, D-418 (2)).
"""

import math
from collections.abc import Mapping
from typing import Any, Protocol

import networkx

from . import graph_tables
from .graph_constants import STEP_TYPES
from .json_types import Json, is_dict, is_list

View = dict[str, Any]
Loaded = Any  # a networkx.MultiDiGraph; networkx has no type information


class _CycleFinder(Protocol):
    """The call of networkx.find_cycle that rule 8 makes."""

    def find_cycle(self, graph: Any, /) -> list[tuple[Any, ...]]:
        """The edges of a cycle, each starting with its two steps."""
        ...


def text_of(value: Any) -> str:
    """The value as text."""
    return value if isinstance(value, str) else str(value)


def data_of(item: Any) -> Json:
    """The data of a step or connection.

    Data that is not an object counts as empty here (the record checks refuse it on
    save).
    """
    data = item.get("data") if is_dict(item) else None
    return data if is_dict(data) else {}


def type_of(step: Any) -> Any:
    """The type of a step."""
    return data_of(step).get("type")


def key_of(value: Any) -> Any:
    """A value of a connection as a set or dict key.

    Text and numbers as they are, anything else (a list, an object) by its repr, so a
    malformed connection is compared instead of raising (REQ-GTB-040, Verify V-1).
    """
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return ("unhashable", repr(value))


def part_of(item: Any) -> str:
    """The name of a step or connection in a report.

    Its ID, or str() of an item that is not an object (as rules 1 and 3).
    """
    return text_of(item.get("id") if is_dict(item) else item)


def in_stored_order(loaded: Loaded) -> list[tuple[Any, Any, Any, Json]]:
    """The connections of a loaded graph as (start, end, ID, attributes).

    In their stored order: networkx lists them grouped by start step.
    """
    return sorted(
        loaded.edges(keys=True, data=True), key=lambda edge: edge[-1]["position"]
    )


def is_data(loaded: Loaded, step_id: Any) -> bool:
    """True for a data step of the loaded graph."""
    return loaded.nodes[step_id]["data"].get("type") == "data"


# The stop limit is a copy of check_record's in graph_model: importing it would tie
# N-3.2 to N-2.3 (plan T-01 of RULES).
def _limit(value: Any, whole: bool) -> bool:
    """A positive limit.

    A whole number from 1 when `whole` (2.0 counts), else a finite number above 0; a
    boolean is none.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if whole:
        return value >= 1 and (isinstance(value, int) or value.is_integer())
    return value > 0 and (isinstance(value, int) or math.isfinite(value))


def stop_is_valid(stop: Any) -> bool:
    """A valid stop of a master step, as check_record (REQ-WFM-048).

    max_repetitions and/or max_seconds, each one that is there valid.
    """
    if not is_dict(stop) or not ({"max_repetitions", "max_seconds"} & stop.keys()):
        return False
    repetitions_ok = "max_repetitions" not in stop or _limit(
        stop["max_repetitions"], True
    )
    seconds_ok = "max_seconds" not in stop or _limit(stop["max_seconds"], False)
    return repetitions_ok and seconds_ok


# --- the rules of the workflow kind ---------------------------------------------


def step_identity(view: View) -> list[Any]:
    """Rule 1: a step without a good name, or a name used twice."""
    return view["identity"]


def step_kind(view: View) -> list[Any]:
    """Rule 2: a step that is not a data, processing or loop-controlling step."""
    return [s["id"] for s in view["steps"] if type_of(s) not in STEP_TYPES]


def connection_endpoints(view: View) -> list[Any]:
    """Rule 3: a connection to or from a step that does not exist."""
    return view["endpoints"]


def duplicate_connection(view: View) -> list[Any]:
    """Rule 4: the same connection twice, or an ID used twice."""
    seen_keys: set[Any] = set()
    seen_ids: set[Any] = set()
    doubled: list[Any] = []
    for edge in view["edges"]:
        data = data_of(edge)
        key = tuple(
            key_of(v)
            for v in (
                edge.get("from"),
                edge.get("to"),
                data.get("role"),
                data.get("as"),
                data.get("relation"),
            )
        )
        if key in seen_keys or key_of(edge.get("id")) in seen_ids:
            doubled.append(text_of(edge.get("id")))
        seen_keys.add(key)
        seen_ids.add(key_of(edge.get("id")))
    return doubled


def adjacency(view: View) -> list[Any]:
    """Rule 5: a connection that joins two data steps or two steps that are not data."""
    loaded = view["loaded"]
    return [
        key
        for start, end, key, _ in in_stored_order(loaded)
        if is_data(loaded, start) == is_data(loaded, end)
    ]


def single_writer(view: View) -> list[Any]:
    """Rule 6: data steps with more than one writing step.

    In the order of the first connection into each (as v4).
    """
    loaded = view["loaded"]
    written = [end for _, end, _, _ in in_stored_order(loaded) if is_data(loaded, end)]
    return [d for d in dict.fromkeys(written) if len(set(loaded.predecessors(d))) > 1]


def stop_limit(view: View) -> list[Any]:
    """Rule 7: three passes in the order of IF-301 v4.

    Masters without a valid stop, data steps with a session setting, steps with two
    settings connections.
    """
    loaded = view["loaded"]
    steps = list(loaded.nodes(data="data"))
    settings = [
        end
        for _, end, _, attributes in in_stored_order(loaded)
        if attributes["data"].get("role") == "settings"
    ]
    return (
        [
            i
            for i, data in steps
            if data.get("type") == "master" and not stop_is_valid(data.get("stop"))
        ]
        + [
            i
            for i, data in steps
            if data.get("type") == "data" and ({"stop", "session"} & set(data))
        ]
        + [i for i in dict.fromkeys(settings) if settings.count(i) > 1]
    )


def _cycle_edges(cycles: _CycleFinder, loaded: Loaded) -> list[tuple[Any, ...]]:
    # the stubs give find_cycle no result type; the protocol states what it returns
    return cycles.find_cycle(loaded)


def cycle(view: View) -> list[Any]:
    """Rule 8, only while rules 1 and 3 are kept: an order needs known, unique steps.

    Q-5, REQ-GTB-048. The cycle as step IDs, first repeated at the end.
    """
    if view["identity"] or view["endpoints"]:
        return []
    try:
        found = _cycle_edges(networkx, view["loaded"])
    except networkx.NetworkXNoCycle:
        return []
    return [start for start, *_ in found] + [found[0][0]]


# --- the rules of the context kind (IF-301 v6, C0 and C4 to C7) -----------------------


def header(view: View) -> list[Any]:
    """C0: the parts of the header that are not well formed."""
    return view["header"]


def _category_breaks(node: Any, named: set[str], schemas: Mapping[str, Json]) -> bool:
    """True for a step of no category of the header or whose data does not fit it."""
    category = data_of(node).get("type")
    if isinstance(category, str) and category in named:
        return False  # a category C0 names is not named again
    if not isinstance(category, str) or category not in schemas:
        return True
    record = {"id": "g/step", "data": data_of(node)}
    return (
        graph_tables.check_record("context_nodes", record, categories=schemas)
        is not None
    )


def category(view: View) -> list[Any]:
    """C4 (REQ-GTB-069): steps of no category of the header or not fitting it."""
    named = {
        part.split(".", 1)[1]
        for part in view["header"]
        if part.startswith("categories.")
    }
    return [
        part_of(node)
        for node in view["all_nodes"]
        if _category_breaks(node, named, view["schemas"])
    ]


def budget(view: View) -> list[Any]:
    """C5 (REQ-GTB-070)."""
    return [] if graph_tables.budget_ok(view["graph"]) else ["budget"]


def _has_note(item: Any) -> bool:
    note = data_of(item).get("source")
    return isinstance(note, str) and bool(note.strip())


def source_note(view: View) -> list[Any]:
    """C6 (REQ-GTB-071): steps first, then connections."""
    return [
        part_of(i) for i in view["all_nodes"] + view["all_edges"] if not _has_note(i)
    ]


def _relations_by_name(listed: Any) -> dict[str, Json]:
    if not is_list(listed):
        return {}
    return {
        r["name"]: r for r in listed if is_dict(r) and isinstance(r.get("name"), str)
    }


def _relation_breaks(
    edge: Any,
    relations: Mapping[str, Json],
    ends: tuple[Mapping[str, Any], Mapping[str, Json]] | None,
) -> bool:
    """True for an edge of an unlisted relation, or whose ends the relation forbids.

    `ends` is (the category of each step, the schemas) while the ends are judged.
    """
    name = data_of(edge).get("relation")
    relation = relations.get(name) if isinstance(name, str) else None
    if relation is None:
        return True
    if ends is None:
        return False
    category_of, schemas = ends
    start = category_of.get(key_of(edge.get("from")))
    end = category_of.get(key_of(edge.get("to")))
    return (
        start in schemas
        and end in schemas
        and (start not in relation["from"] or end not in relation["to"])
    )


def relation(view: View) -> list[Any]:
    """C7 (REQ-GTB-072): an unlisted relation is named whatever its ends.

    The ends of a listed one are judged only while C0 keeps `relations` and both are
    steps of categories with a schema (an unknown or malformed category is C4's or C0's
    cause).
    """
    relations = _relations_by_name(view["graph"].get("relations"))
    ends = None
    if "relations" not in view["header"]:
        category_of = {s["id"]: data_of(s).get("type") for s in view["steps"]}
        ends = (category_of, view["schemas"])
    return [
        part_of(edge)
        for edge in view["all_edges"]
        if _relation_breaks(edge, relations, ends)
    ]
