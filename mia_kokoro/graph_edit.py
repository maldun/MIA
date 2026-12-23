# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The edit semantics of stored graphs, with no web framework.

What a drawing cannot hold, the entries that lead from one graph to another (derive),
one entry applied (apply_change), the editor's entries checked by playing them back, a
new version with its record of changes (keep) and the restore of an earlier version.
Out of graph_api_v2 (G-V4.KOKORO prototype, finding 2): the routes of IF-104 v2 and any
other agent's code use this one module, and WorkflowLibrary no longer imports the web
layer to restore a graph.
"""

import json
from collections.abc import Callable
from typing import Any, TypedDict, Unpack

from . import graph_model, graph_rule_set
from .graph_edit_constants import (
    ADD_CONNECTION,
    ADD_STEP,
    CONNECTION_OPS,
    EDITOR_OPS,
    HEADER_FIELDS,
    KEEP_POSITIONAL,
    KIND_HEADER_FIELDS,
    STEP_OPS,
    UNPROCESSABLE,
)
from .json_types import Json, is_dict, is_list
from .keywords import add_positional, check_keywords
from .storage import Storage, StorageError

__all__ = [
    "EDITOR_OPS",
    "HEADER_FIELDS",
    "KIND_HEADER_FIELDS",
    "NotFound",
    "NotFoundError",
    "Refused",
    "RefusedError",
    "apply_change",
    "content",
    "derive",
    "editor_entries",
    "header_of",
    "keep",
    "problems_of",
    "restore_version",
    "stored_call",
]


class NotFoundError(Exception):
    """A graph, or a version of it, that is not stored (REQ-API-049).

    `detail` is "version" for a version.
    """

    def __init__(self, detail: str | None = None) -> None:
        """Make the error with its detail."""
        super().__init__(detail)
        self.detail = detail


# the former name, the same class
NotFound = NotFoundError


def stored_call(call: Callable[..., Any], *args: Any) -> Any:
    """The call of the Storage, its `not_found` as NotFound."""
    try:
        return call(*args)
    except StorageError as err:
        if err.code == "not_found":
            raise NotFoundError() from err
        raise


def problems_of(graph: Json) -> list[Json]:
    """What cannot be drawn (REQ-API-026).

    A connection to a step the graph does not have, a step ID used twice; never a rule
    report (D-425 A).
    """
    seen: set[Any] = set()
    found: list[Json] = []
    for node in graph["nodes"]:
        problem = {"problem": "duplicate_step", "step": node["id"]}
        if node["id"] in seen and problem not in found:
            found.append(problem)
        seen.add(node["id"])
    for edge in graph["edges"]:
        found += _missing_ends(edge, seen)
    return found


def _missing_ends(edge: Json, steps: set[Any]) -> list[Json]:
    return [
        {
            "problem": "missing_step",
            "connection": edge["id"],
            "step": edge[end],
            "end": end,
        }
        for end in ("from", "to")
        if edge[end] not in steps
    ]


class RefusedError(Exception):
    """A save the API refuses; nothing is written.

    The status, the error code and its fields of IF-104 v2.
    """

    def __init__(self, status: int, code: str, **fields: Any) -> None:
        """Make the error with the status, the code and the fields."""
        super().__init__(code)
        self.status, self.code, self.fields = status, code, fields


# the former name, the same class
Refused = RefusedError


def _member(item: Json) -> Json:
    return {"id": item["id"], "data": item.get("data") or {}}


def _link(edge: Json) -> Json:
    return {"from": edge["from"], "to": edge["to"], "data": edge.get("data") or {}}


def header_of(graph: Json) -> Json:
    """What `change_header` entries are about (REQ-API-077).

    The description, then the header fields of the graph's kind.
    """
    kind_fields = KIND_HEADER_FIELDS.get(graph.get("kind", "workflow"), ())
    return {field: graph.get(field) for field in ("description", *kind_fields)}


def content(graph: Json) -> str:
    """What a save compares (REQ-API-033).

    The description and header fields, the steps and the connections, in any order and
    with any order of keys.
    """
    nodes = sorted((_member(n) for n in graph["nodes"]), key=lambda n: str(n["id"]))
    edges = sorted(
        ({**_link(e), "id": e["id"]} for e in graph["edges"]),
        key=lambda e: str(e["id"]),
    )
    return json.dumps(
        {**header_of(graph), "nodes": nodes, "edges": edges}, sort_keys=True
    )


def _entry(op: str, target: Any, old: Any, new: Any) -> Json:
    """An entry of the record of changes, without its number and reason."""
    return {"op": op, "target": target, "before": old, "after": new, "reason": None}


def _removals(steps: Json, links: Json, new_steps: Json, new_links: Json) -> list[Json]:
    """Connections removed, then steps removed, each with its connections."""
    gone = [i for i in steps if i not in new_steps]
    out = [
        _entry("remove_connection", i, e, None)
        for i, e in links.items()
        if i not in new_links and e["from"] not in gone and e["to"] not in gone
    ]
    for i in gone:
        connections = [
            {"id": k, **e} for k, e in links.items() if i in (e["from"], e["to"])
        ]
        entry = _entry("remove_step", i, steps[i], None)
        out.append({**entry, "connections": connections})
    return out


def _step_entries(steps: Json, new_steps: Json) -> list[Json]:
    """Steps added, then steps changed."""
    added = [
        _entry(ADD_STEP, i, None, d) for i, d in new_steps.items() if i not in steps
    ]
    return added + [
        _entry("change_step", i, steps[i], d)
        for i, d in new_steps.items()
        if i in steps and steps[i] != d
    ]


def _connection_entries(links: Json, new_links: Json) -> list[Json]:
    """Connections added and changed."""
    out: list[Json] = []
    for i, e in new_links.items():
        if i not in links:
            out.append(_entry(ADD_CONNECTION, i, None, e))
        elif links[i] != e:
            out.append(_entry("change_connection", i, links[i], e))
    return out


def derive(before: Json, after: Json) -> list[Json]:
    """The entries that lead from one graph to the other, without `n` (REQ-API-037).

    Connections removed, steps removed (each with the connections that go with it),
    steps added, steps changed, then connections added and changed; the order of
    IF-104 v2's mock, so the record plays back. Last one `change_header` per changed
    description or header field (REQ-API-077), so a version REPLAY plays back is never
    without its entry.
    """
    bn = {n["id"]: _member(n)["data"] for n in before["nodes"]}
    an = {n["id"]: _member(n)["data"] for n in after["nodes"]}
    be = {e["id"]: _link(e) for e in before["edges"]}
    ae = {e["id"]: _link(e) for e in after["edges"]}
    out = _removals(bn, be, an, ae) + _step_entries(bn, an)
    out += _connection_entries(be, ae)
    old, new = header_of(before), header_of(after)
    return out + [
        _entry("change_header", field, old.get(field), value)
        for field, value in new.items()
        if old.get(field) != value
    ]


def apply_change(graph: Json, change: Json) -> Json:
    """The graph after one entry of the editor.

    Raises:
        ValueError: If the entry does not fit the graph, its `before` included
            (REQ-API-038, V-4).
    """
    op, target = change["op"], change["target"]
    if op == "change_header":
        return _header_changed(graph, target, change)
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = {e["id"]: e for e in graph["edges"]}
    if change.get("before") != _value_before(op, target, nodes, edges):
        raise ValueError(f"{op} {target}: before is not the stored value")
    # an addition needs a free ID, every other op a stored one
    if op in STEP_OPS and (target in nodes) is (op != ADD_STEP):
        return _step_applied(graph, op, target, change)
    if op in CONNECTION_OPS and (target in edges) is (op != ADD_CONNECTION):
        return _connection_applied(graph, op, target, change)
    raise ValueError(f"{op} {target} does not fit")


def _step_applied(graph: Json, op: str, target: Any, change: Json) -> Json:
    if op == ADD_STEP:
        added = {"id": target, "data": change["after"]}
        return {**graph, "nodes": [*graph["nodes"], added]}
    if op == "remove_step":
        nodes = [n for n in graph["nodes"] if n["id"] != target]
        edges = [e for e in graph["edges"] if target not in (e["from"], e["to"])]
        return {**graph, "nodes": nodes, "edges": edges}
    nodes = [
        {"id": n["id"], "data": change["after"]} if n["id"] == target else n
        for n in graph["nodes"]
    ]
    return {**graph, "nodes": nodes}


def _connection_applied(graph: Json, op: str, target: Any, change: Json) -> Json:
    if op == ADD_CONNECTION:
        added = {"id": target, **_link(change["after"])}
        return {**graph, "edges": [*graph["edges"], added]}
    if op == "remove_connection":
        return {**graph, "edges": [e for e in graph["edges"] if e["id"] != target]}
    edges = [
        {"id": target, **_link(change["after"])} if e["id"] == target else e
        for e in graph["edges"]
    ]
    return {**graph, "edges": edges}


def _header_changed(graph: Json, target: Any, change: Json) -> Json:
    """The graph after a `change_header` entry (REQ-API-078).

    Only a header target of the graph's kind, and only from its stored value.
    """
    stored = header_of(graph)
    if target not in stored or change.get("before") != stored[target]:
        raise ValueError(f"change_header {target} does not fit")
    return {**graph, target: change.get("after")}


def _value_before(op: str, target: Any, nodes: Json, edges: Json) -> Json | None:
    """What an entry's `before` must be.

    The step's data or the connection's ends and data as derive() writes them, none for
    an addition.
    """
    if op in ("remove_step", "change_step") and target in nodes:
        return _member(nodes[target])["data"]
    if op in ("remove_connection", "change_connection") and target in edges:
        return _link(edges[target])
    return None


def _played(current: Json, changes: Any) -> Json:
    """`current` after every entry of the editor, played back in order."""
    if not is_list(changes) or any(
        not is_dict(c) or c.get("op") not in EDITOR_OPS for c in changes
    ):
        raise ValueError("not a list of entries")
    played = current
    for change in changes:
        played = apply_change(played, change)
    return played


def _trimmed(reason: Any) -> str | None:
    """The reason without outer blanks, None when nothing is said."""
    return reason.strip() if isinstance(reason, str) and reason.strip() else None


def editor_entries(current: Json, graph: Json, changes: Any) -> list[Json]:
    """The editor's entries as recorded.

    Only when playing them back on `current` gives `graph`, its header included
    (REQ-API-038, 051, 078).

    Raises:
        Refused: `changes_do_not_match` otherwise.
    """
    try:
        played = _played(current, changes)
    except (ValueError, KeyError, TypeError):
        raise RefusedError(UNPROCESSABLE, "changes_do_not_match") from None
    # the description and header fields too (REQ-API-078)
    if content(played) != content(graph):
        raise RefusedError(UNPROCESSABLE, "changes_do_not_match")
    return [
        {
            "op": c["op"],
            "target": c["target"],
            "before": c.get("before"),
            "after": c.get("after"),
            "reason": _trimmed(c.get("reason")),
        }
        for c in changes
    ]


def restore_version(
    storage: Storage, graph_id: str, version: int, author: str, reason: str | None
) -> Json:
    """The content of `version` as a new version with one `restore` entry.

    The restore route's work, also the restore of a graph item of a snapshot (IF-203 v4,
    REQ-WFM-223); {"version", "restored", "changed"}.

    Raises:
        NotFound: A graph or version that is not stored.
        Refused: A broken rule.
    """
    model = graph_model.GraphModel(storage)
    current = len(stored_call(storage.history, "graphs", graph_id))
    if not 1 <= version <= current:
        raise NotFoundError("version")
    old = model.read_graph(graph_id, version)
    stored = {"graph": model.read_graph(graph_id), "current": current}
    entry = {
        "op": "restore",
        "target": version,
        "before": None,
        "after": None,
        "reason": reason,
    }
    kept = keep(
        storage,
        graph_id,
        stored,
        old,
        author=author,
        kind="restore",
        entries_of=lambda: [entry],
    )
    return {
        "version": kept[0] if kept else current,
        "restored": version,
        "changed": kept is not None,
    }


class KeptAs(TypedDict):
    """What `keep` writes into the record of a change: who, how and its entries."""

    author: str
    kind: str
    entries_of: Callable[[], list[Json]]


def keep(
    storage: Storage,
    graph_id: str,
    stored: Json,
    graph: Json,
    *positional: Any,
    **made: Unpack[KeptAs],
) -> tuple[int, int, bool] | None:
    """Keep `graph` as the version after `stored` with its record of changes.

    `entries_of()` gives the entries and may refuse. The rules come first: a graph that
    breaks one may not even have steps that can be compared (REQ-API-033, 035, 036).

    Returns:
        (new version, number of entries, whether the record was written), or None when
        the content is the same.
    """
    given = add_positional("keep", KEEP_POSITIONAL, positional, made)
    check_keywords("keep", given, (), KeptAs.__required_keys__)
    author, kind, entries_of = given["author"], given["kind"], given["entries_of"]
    rules = graph_rule_set.rule_report(graph)
    if rules:
        raise RefusedError(UNPROCESSABLE, "rules_broken", rules=rules)
    entries = [{"n": n, **e} for n, e in enumerate(entries_of(), 1)]
    if content(graph) == content(stored["graph"]):
        return None
    result = graph_model.GraphModel(storage, author=author).save_graph(graph)
    version = result.version
    if not result.saved or version is None:  # a saved result has its version
        raise RefusedError(
            UNPROCESSABLE, "refused", rule=result.rule, detail=result.detail
        )
    record = {
        "graph": graph_id,
        "version": version,
        "from_version": stored["current"],
        "kind": kind,
        "entries": entries,
    }
    return version, len(entries), _log(storage, graph_id, version, record, author)


def _log(
    storage: Storage, graph_id: str, version: int, record: Json, author: str
) -> bool:
    """Write the record of changes once (REQ-API-039).

    Never over a record with its ID; a record that cannot be written leaves the version
    kept and listed as made before the record (REQ-API-040).
    """
    try:
        # 0: only while no record has this ID
        storage.put(
            "graph_changes",
            f"{graph_id}/{version}",
            record,
            author,
            expected_version=0,
        )
    # `conflict` (a record is there already), a lost connection or a failing disk:
    # the version stays without this record
    except Exception:
        return False
    return True
