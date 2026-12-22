# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The edit semantics of stored graphs, with no web framework: what a drawing cannot hold, the entries that lead from one graph to another (derive),
one entry applied (apply_change), the editor's entries checked by playing them back, a new version with its record of changes (keep) and the restore
of an earlier version. Out of graph_api_v2 (G-V4.KOKORO prototype, finding 2): the routes of IF-104 v2 and any other agent's code use this one module,
and WorkflowLibrary no longer imports the web layer to restore a graph.
"""
import json

from . import graph_model, graph_rule_set
from .storage import StorageError

EDITOR_OPS = ("add_step", "remove_step", "change_step", "add_connection", "remove_connection", "change_connection", "change_header")      # `restore` is the restore route's
HEADER_FIELDS = ("categories", "relations", "budget")       # IF-104 v3 graph body, in contract order
KIND_HEADER_FIELDS = {"context": HEADER_FIELDS}             # the kinds whose header carries them (IF-301 v6); every other kind has none (REQ-API-076)


class NotFound(Exception):
    """a graph, or a version of it, that is not stored (REQ-API-049); `detail` is "version" for a version"""

    def __init__(self, detail=None):
        super().__init__(detail)
        self.detail = detail


def _stored(call, *args):
    try:
        return call(*args)
    except StorageError as err:
        if err.code == "not_found":
            raise NotFound() from err
        raise


def problems_of(graph):
    """what cannot be drawn (REQ-API-026): a connection to a step the graph does not have, a step ID used twice; never a rule report (D-425 A)"""
    seen, found = set(), []
    for node in graph["nodes"]:
        if node["id"] in seen and {"problem": "duplicate_step", "step": node["id"]} not in found:
            found.append({"problem": "duplicate_step", "step": node["id"]})
        seen.add(node["id"])
    for edge in graph["edges"]:
        found += [{"problem": "missing_step", "connection": edge["id"], "step": edge[end], "end": end} for end in ("from", "to") if edge[end] not in seen]
    return found



class Refused(Exception):
    """a save the API refuses: the status, the error code and its fields of IF-104 v2; nothing is written"""

    def __init__(self, status, code, **fields):
        super().__init__(code)
        self.status, self.code, self.fields = status, code, fields


def _member(item):
    return {"id": item["id"], "data": item.get("data") or {}}


def _link(edge):
    return {"from": edge["from"], "to": edge["to"], "data": edge.get("data") or {}}


def header_of(graph):
    """what `change_header` entries are about: the description, then the header fields of the graph's kind (REQ-API-077)"""
    fields = ("description",) + KIND_HEADER_FIELDS.get(graph.get("kind", "workflow"), ())
    return {field: graph.get(field) for field in fields}


def content(graph):
    """what a save compares: the description and header fields, the steps and the connections, in any order and with any order of keys (REQ-API-033)"""
    return json.dumps({**header_of(graph), "nodes": sorted((_member(n) for n in graph["nodes"]), key=lambda n: str(n["id"])),
                       "edges": sorted(({**_link(e), "id": e["id"]} for e in graph["edges"]), key=lambda e: str(e["id"]))}, sort_keys=True)


def derive(before, after):
    """the entries that lead from one graph to the other, without `n` (REQ-API-037): connections removed, steps removed (each with the connections
    that go with it), steps added, steps changed, then connections added and changed; the order of IF-104 v2's mock, so the record plays back.
    Last one `change_header` per changed description or header field (REQ-API-077), so a version REPLAY plays back is never without its entry."""
    bn, an = {n["id"]: _member(n)["data"] for n in before["nodes"]}, {n["id"]: _member(n)["data"] for n in after["nodes"]}
    be, ae = {e["id"]: _link(e) for e in before["edges"]}, {e["id"]: _link(e) for e in after["edges"]}
    gone = [i for i in bn if i not in an]
    entry = lambda op, target, old, new: {"op": op, "target": target, "before": old, "after": new, "reason": None}      # noqa: E731
    out = [entry("remove_connection", i, e, None) for i, e in be.items() if i not in ae and e["from"] not in gone and e["to"] not in gone]
    out += [{**entry("remove_step", i, bn[i], None), "connections": [{"id": k, **e} for k, e in be.items() if i in (e["from"], e["to"])]} for i in gone]
    out += [entry("add_step", i, None, d) for i, d in an.items() if i not in bn]
    out += [entry("change_step", i, bn[i], d) for i, d in an.items() if i in bn and bn[i] != d]
    for i, e in ae.items():
        if i not in be:
            out.append(entry("add_connection", i, None, e))
        elif be[i] != e:
            out.append(entry("change_connection", i, be[i], e))
    old, new = header_of(before), header_of(after)
    return out + [entry("change_header", field, old.get(field), value) for field, value in new.items() if old.get(field) != value]


def apply_change(graph, change):
    """the graph after one entry of the editor; ValueError when the entry does not fit the graph, its `before` included (REQ-API-038, V-4)"""
    op, target = change["op"], change["target"]
    if op == "change_header":
        return _header_changed(graph, target, change)
    nodes, edges = {n["id"]: n for n in graph["nodes"]}, {e["id"]: e for e in graph["edges"]}
    if change.get("before") != _value_before(op, target, nodes, edges):
        raise ValueError("%s %s: before is not the stored value" % (op, target))
    if op == "add_step" and target not in nodes:
        return {**graph, "nodes": graph["nodes"] + [{"id": target, "data": change["after"]}]}
    if op == "remove_step" and target in nodes:
        return {**graph, "nodes": [n for n in graph["nodes"] if n["id"] != target], "edges": [e for e in graph["edges"] if target not in (e["from"], e["to"])]}
    if op == "change_step" and target in nodes:
        return {**graph, "nodes": [{"id": n["id"], "data": change["after"]} if n["id"] == target else n for n in graph["nodes"]]}
    if op == "add_connection" and target not in edges:
        return {**graph, "edges": graph["edges"] + [{"id": target, **_link(change["after"])}]}
    if op == "remove_connection" and target in edges:
        return {**graph, "edges": [e for e in graph["edges"] if e["id"] != target]}
    if op == "change_connection" and target in edges:
        return {**graph, "edges": [{"id": target, **_link(change["after"])} if e["id"] == target else e for e in graph["edges"]]}
    raise ValueError("%s %s does not fit" % (op, target))


def _header_changed(graph, target, change):
    """the graph after a `change_header` entry: only a header target of the graph's kind, and only from its stored value (REQ-API-078)"""
    stored = header_of(graph)
    if target not in stored or change.get("before") != stored[target]:
        raise ValueError("change_header %s does not fit" % (target,))
    return {**graph, target: change.get("after")}


def _value_before(op, target, nodes, edges):
    """what an entry's `before` must be: the step's data or the connection's ends and data as derive() writes them, none for an addition"""
    if op in ("remove_step", "change_step") and target in nodes:
        return _member(nodes[target])["data"]
    if op in ("remove_connection", "change_connection") and target in edges:
        return _link(edges[target])
    return None


def editor_entries(current, graph, changes):
    """the editor's entries as recorded, when playing them back on `current` gives `graph`, its header included; else `changes_do_not_match`
    (REQ-API-038, 051, 078)"""
    try:
        if not isinstance(changes, list) or any(not isinstance(c, dict) or c.get("op") not in EDITOR_OPS for c in changes):
            raise ValueError("not a list of entries")
        played = current
        for change in changes:
            played = apply_change(played, change)
    except (ValueError, KeyError, TypeError):
        raise Refused(422, "changes_do_not_match") from None
    if content(played) != content(graph):      # the description and header fields too (REQ-API-078)
        raise Refused(422, "changes_do_not_match")
    trimmed = lambda r: r.strip() if isinstance(r, str) and r.strip() else None      # noqa: E731
    return [{"op": c["op"], "target": c["target"], "before": c.get("before"), "after": c.get("after"), "reason": trimmed(c.get("reason"))} for c in changes]



def restore_version(storage, graph_id, version, author, reason):
    """the restore route's work, also the restore of a graph item of a snapshot (IF-203 v4, REQ-WFM-223): the content of `version` as a new version
    with one `restore` entry; {"version", "restored", "changed"}. A graph or version that is not stored is NotFound, a broken rule Refused."""
    model = graph_model.GraphModel(storage)
    current = len(_stored(storage.history, "graphs", graph_id))
    if not 1 <= version <= current:
        raise NotFound("version")
    old = model.read_graph(graph_id, version)
    stored = {"graph": model.read_graph(graph_id), "current": current}
    entry = {"op": "restore", "target": version, "before": None, "after": None, "reason": reason}
    kept = keep(storage, graph_id, stored, old, author, "restore", lambda: [entry])
    return {"version": kept[0] if kept else current, "restored": version, "changed": kept is not None}


def keep(storage, graph_id, stored, graph, author, kind, entries_of):
    """`graph` as the version after `stored` with its record of changes (`entries_of()`, which may refuse); (new version, number of entries,
    whether the record was written), or None when the content is the same. The rules come first: a graph that breaks one may not even have
    steps that can be compared (REQ-API-033, 035, 036)."""
    rules = graph_rule_set.rule_report(graph)
    if rules:
        raise Refused(422, "rules_broken", rules=rules)
    entries = [{"n": n, **e} for n, e in enumerate(entries_of(), 1)]
    if content(graph) == content(stored["graph"]):
        return None
    result = graph_model.GraphModel(storage, author=author).save_graph(graph)
    if not result.saved:
        raise Refused(422, "refused", rule=result.rule, detail=result.detail)
    record = {"graph": graph_id, "version": result.version, "from_version": stored["current"], "kind": kind, "entries": entries}
    return result.version, len(entries), _log(storage, graph_id, result.version, record, author)


def _log(storage, graph_id, version, record, author):
    """write the record of changes once (REQ-API-039): never over a record with its ID; a record that cannot be written leaves the version kept
    and listed as made before the record (REQ-API-040)"""
    try:
        storage.put("graph_changes", "%s/%d" % (graph_id, version), record, author, expected_version=0)      # 0: only while no record has this ID
        return True
    except Exception:      # `conflict` (a record is there already), a lost connection or a failing disk: the version stays without this record
        return False
