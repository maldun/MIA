# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The tables of workflows and context graphs and their validation: IF-301.

Provided to the Storage layer (REQ-GTB-001, REQ-GTB-003). Both tables are versioned and
never deleted (an edit is a new version). A document is valid when graph_rules finds no
broken rule, so the Storage layer refuses a bad edit on write (TB-edit, second line of
defence behind the Backend).
"""

import copy
import json
import math
import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import jsonschema
import referencing
import referencing.exceptions

from . import graph_rules
from .field_language import fields_to_schema
from .field_language import is_number as _number
from .graph_constants import (
    EDGE_TABLES,
    INPUTS,
    MAX_DEPTH,
    MAX_VALIDATORS,
    MAX_VALUES,
    RECORD_TABLES,
    SCOPED,
    TABLES,
    TYPE_FIELDS,
)
from .graph_node_types import ContextNode, DataNode, MasterNode, TransformNode
from .graph_schema_constants import CLASSES, TYPE_SCHEMAS
from .json_types import Json, is_dict, is_list, is_sequence

# the names of the constants and classes stay reachable here
__all__ = [
    "CLASSES",
    "INPUTS",
    "MAX_DEPTH",
    "MAX_VALUES",
    "RECORD_TABLES",
    "SCOPED",
    "TABLES",
    "TYPE_FIELDS",
    "TYPE_SCHEMAS",
    "ContextNode",
    "DataNode",
    "MasterNode",
    "TransformNode",
    "budget_ok",
    "category_schemas",
    "check_record",
    "copy_document",
    "definitions",
    "fields_to_schema",
    "from_document",
    "header_parts",
    "record_definitions",
    "scoped",
    "split_scoped",
    "to_document",
    "to_object",
    "to_record",
    "types",
    "validate",
]

Refusal = Json | None


def definitions() -> dict[str, dict[str, bool]]:
    """The two document tables with their rules (versioned, deletable)."""
    return {table: dict(rules) for table, rules in TABLES.items()}


def validate(table: str, doc: Any) -> Json | None:
    """None for a valid document, else {"rule", "detail"} of the first broken rule.

    A table that is not defined here is a ValueError (ask IF-302).
    """
    if table not in TABLES:
        raise ValueError(f"not a graph table: {table}")
    broken = graph_rules.violation(doc)
    return None if broken is None else {"rule": broken[0], "detail": broken[1]}


_MEMBERS = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "version": {"type": "integer", "minimum": 1},
        },
        "required": ["id", "version"],
    },
}


# --- the header of a context graph (IF-301 v6, D-632) ------------------------------


def _items(header: Any, key: str) -> list[Any]:
    found: Any = header.get(key) if is_dict(header) else None
    return found if is_list(found) else []


def _category_id(category: Any) -> str | None:
    """The ID of a category item when it is a non-empty text, else None.

    Such an ID counts for the ends of a relation (as the v6 mock).
    """
    ok = is_dict(category) and isinstance(category.get("id"), str) and category["id"]
    return category["id"] if ok else None


def _category_schema(category: Json) -> Json:
    """The schema of a category item with an ID, or ValueError.

    A category without `fields` has the empty field list (ASM-15).
    """
    return fields_to_schema(
        category["id"], category.get("fields", []), category.get("need_one_of")
    )


def _try_category_schema(category: Json) -> Json | None:
    """The schema of a category, None where it is none."""
    try:
        return _category_schema(category)
    except ValueError:
        return None


def category_schemas(header: Any) -> dict[str, Json]:
    """IF-301 v6 (REQ-GTB-066): {category ID: schema} of every well-formed category.

    Of a context graph's header (its `data`, or a stored form with the header fields at
    the top); a malformed category is left out, rule `header` names it. Never raises.
    """
    schemas: dict[str, Json] = {}
    for category in _items(header, "categories"):
        schema = _try_category_schema(category) if _category_id(category) else None
        if schema is not None:
            schemas[category["id"]] = schema
    return schemas


def _categories_malformed(header: Json) -> bool:
    categories = header.get("categories", [])
    if not is_list(categories):
        return True
    ids = [_category_id(category) for category in categories]
    if None in ids or len(set(ids)) != len(ids):
        return True
    return any(not is_list(c.get("fields", [])) for c in categories)


def _relation_malformed(relation: Any, ids: Sequence[str], names: list[str]) -> bool:
    """True for a relation without a new name or with an unknown category as an end."""
    if not is_dict(relation):
        return True
    name = relation.get("name")
    if not isinstance(name, str) or not name or name in names:
        return True
    names.append(name)
    return not all(
        is_list(relation.get(end)) and all(c in ids for c in relation[end])
        for end in ("from", "to")
    )


def _relations_malformed(header: Json, ids: Sequence[str]) -> bool:
    relations = header.get("relations", [])
    if not is_list(relations):
        return True
    names: list[str] = []
    return any(_relation_malformed(relation, ids, names) for relation in relations)


def _broken_category_ids(header: Any) -> list[str]:
    """The IDs of the categories whose field list does not make a schema."""
    broken: list[str] = []
    for category in _items(header, "categories"):
        # a `fields` that is no list is named by `categories` already (one cause, one
        # item)
        if _category_id(category) is None or not is_list(category.get("fields", [])):
            continue
        if _try_category_schema(category) is None:
            broken.append(category["id"])
    return broken


def header_parts(header: Json) -> list[str]:
    """The parts of a context graph's header that rule C0 of IF-301 v6 names.

    Each once, in the order `categories`, `categories.<id>`, `relations`
    (REQ-GTB-062, REQ-GTB-068). A header without categories and relations has none
    (ASM-15).
    """
    parts = ["categories"] if _categories_malformed(header) else []
    ids = [cid for cid in map(_category_id, _items(header, "categories")) if cid]
    for category_id in _broken_category_ids(header):
        if f"categories.{category_id}" not in parts:
            parts.append(f"categories.{category_id}")
    return parts + (["relations"] if _relations_malformed(header, ids) else [])


def budget_ok(header: Json) -> bool:
    """True when the header has no budget or a finite number above 0 (rule C5)."""
    return "budget" not in header or (
        _number(header["budget"]) and header["budget"] > 0
    )


def _refusal(rule: str, detail: Any) -> Json:
    return {"rule": rule, "detail": detail}


def _header_refusal(data: Json) -> Refusal:
    """The Storage layer's guard on a context header (REQ-GTB-062).

    The first part rule C0 names, then the budget.
    """
    parts = header_parts(data)
    if parts:
        return _refusal("schema_break", parts[0])
    return None if budget_ok(data) else _refusal("schema_break", "budget")


_RECORD_SCHEMAS = {
    "graph_edges": {"type": "object"},
    "context_edges": {"type": "object"},
    "graphs": {
        "type": "object",
        "properties": {
            "kind": {"enum": ["workflow", "context"]},
            "context_graph_id": {"type": "string"},
            "testbench_id": {"type": "string"},
            "description": {"type": "string"},
            "nodes": _MEMBERS,
            "edges": _MEMBERS,
        },
        "required": [
            "kind",
            "context_graph_id",
            "testbench_id",
            "description",
            "nodes",
            "edges",
        ],
    },
    "skills": {
        "type": "object",
        "properties": {
            "command": {"type": "string"},
            "workflow_graph_id": {"type": "string"},
            "context_graph_id": {"type": "string"},
        },
        "required": ["command", "workflow_graph_id", "context_graph_id"],
    },
}


def _no_remote(uri: str) -> Any:
    raise referencing.exceptions.NoSuchResource(ref=uri)


# A category schema comes from the caller and may hold text of the web: a $ref to a URL
# must never make the checker fetch it (F-17, CLAUDE.md); local references (#/...) are
# resolved inside the schema and keep working.
_NO_REMOTE = referencing.Registry(retrieve=_no_remote)
# keyed by the schema's JSON, so a caller's fresh but equal categories share one
# validator
_validators: dict[str, jsonschema.Draft202012Validator] = {}
_MAX_VALIDATORS = MAX_VALIDATORS


def record_definitions() -> dict[str, dict[str, bool]]:
    """The six record tables, versioned and never deleted.

    The Storage layer keeps the versions from this (REQ-GTB-013).
    """
    return {table: {"versioned": True, "deletable": False} for table in RECORD_TABLES}


def types() -> dict[str, Json]:
    """The type IDs of the fixed list, sorted, each with its JSON schema."""
    return {
        type_id: copy.deepcopy(TYPE_SCHEMAS[type_id])
        for type_id in sorted(TYPE_SCHEMAS)
    }


def _extra_key(error: Any) -> str:
    """The first, in sorted order, of the keys that the schema does not allow."""
    allowed: Mapping[str, Any] = error.schema.get("properties", {})
    patterns: Iterable[str] = error.schema.get("patternProperties", {})
    instance: Iterable[str] = error.instance
    return min(
        k
        for k in instance
        if k not in allowed and not any(re.search(pattern, k) for pattern in patterns)
    )


def _error_path(error: Any) -> tuple[list[str], list[str]]:
    """(order, named): the path of a schema error as text and the path naming the field.

    A missing required key is named by that key but ordered at the path of its object;
    an additional field is named by its own key, the first in sorted order when there
    are several (REQ-GTB-022).
    """
    path = [str(p) for p in error.absolute_path]
    if error.validator == "required":
        missing = next(k for k in error.validator_value if k not in error.instance)
        return path, [*path, missing]
    if error.validator == "additionalProperties":
        # as JSON Schema does: a key is allowed when `properties` names it or a pattern
        # of `patternProperties` matches it somewhere (F-11)
        extra = _extra_key(error)
        return [*path, extra], [*path, extra]
    return path, path


def _validator(schema: Any) -> Any:
    """The validator of a schema, built once: 500 node and 500 edge records in 500 ms.

    A schema that is no schema raises jsonschema.SchemaError (a category of a context
    graph comes from the caller).
    """
    key = json.dumps(schema, sort_keys=True, default=str)
    if key not in _validators:
        if len(_validators) >= _MAX_VALIDATORS:
            _validators.clear()
        jsonschema.Draft202012Validator.check_schema(schema)
        _validators[key] = jsonschema.Draft202012Validator(schema, registry=_NO_REMOTE)
    return _validators[key]


def _too_deep(record: Any) -> bool:
    """True when the record is too deep or has too many values.

    More than MAX_DEPTH levels of objects and lists (REQ-GTB-027) or more than
    MAX_VALUES values, a value counted for every path that reaches it (REQ-GTB-028).
    Iterative, so the check does not hit the recursion limit itself; it stops at the
    first value over a limit, so a record that shares sub-objects (2**30 paths) is
    refused after MAX_VALUES + 1 steps (F-22).
    """
    stack, seen = [(record, 1)], 0
    while stack:
        value, level = stack.pop()
        seen += 1
        if level > MAX_DEPTH or seen > MAX_VALUES:
            return True
        if is_dict(value):
            stack.extend((inner, level + 1) for inner in value.values())
        elif is_sequence(value):  # a tuple counts like a list (F-24)
            stack.extend((inner, level + 1) for inner in value)
    return False


def _broken_path(schema: Any, data: Any) -> str | None:
    """The path of the first field that breaks the schema, in text order (TR-GTB-003).

    None when the schema holds.
    """
    paths = sorted(_error_path(error) for error in _validator(schema).iter_errors(data))
    if not paths:
        return _non_finite_path(data)
    return ".".join(paths[0][1]) or "data"


def _parts_of(item: Any) -> list[tuple[Any, Any]]:
    """The (key, value) parts of a dict, list or tuple; none for anything else."""
    if is_dict(item):
        return list(item.items())
    if is_sequence(item):
        return list(enumerate(item))
    return []


def _non_finite_path(value: Any) -> str | None:
    """The path of the first NaN or infinity in the data, or None.

    Depth first, in the order of the containers. JSON has no such number and a schema's
    bounds let it pass (as in v1, A-60). Iterative, so a legal record is not refused
    because the caller's stack is deep (F-26).
    """
    stack: list[tuple[Any, tuple[str, ...]]] = [(value, ())]
    while stack:
        item, path = stack.pop()
        if isinstance(item, float) and not math.isfinite(item):
            return ".".join(path)
        # reversed: the first part is popped first
        stack.extend(
            (inner, (*path, str(key))) for key, inner in reversed(_parts_of(item))
        )
    return None


def scoped(graph_id: str, local_id: str) -> str:
    """The record ID of a step or connection of a graph: `<graph id>/<local id>`.

    Requirements: REQ-GTB-029, IF-301 v3.
    """
    return f"{graph_id}/{local_id}"


def split_scoped(record_id: Any) -> tuple[str, str] | None:
    """(graph id, local id) of a scoped record ID, cut at the first slash.

    None when either part is empty (REQ-GTB-031).
    """
    graph, sep, local = str(record_id).partition("/")
    return (graph, local) if sep and graph and local else None


def _node_schema(data: Json, categories: Any) -> tuple[Json | None, Refusal]:
    """(schema, None) for a node's JSON field, or (None, refusal).

    The type comes from the fixed list, for a context graph from its categories.
    """
    if "type" not in data:
        return None, _refusal("schema_break", "type")
    known = TYPE_SCHEMAS if categories is None else categories
    if not isinstance(data["type"], str) or data["type"] not in known:
        return None, _refusal("unknown_type", str(data["type"]))
    return known[data["type"]], None


def _context_node_refusal(data: Json, categories: Any) -> Refusal:
    """The refusal for the JSON field of a context node, or None.

    The shape always (a non-empty text type), the category and its schema only when the
    caller passes the categories, because the Storage layer does not know them
    (REQ-GTB-024).
    """
    if not isinstance(data.get("type"), str) or not data["type"]:
        return _refusal("schema_break", "type")
    if categories is None:
        return None
    schema, refused = _node_schema(data, categories)
    if refused:
        return refused
    broken = _broken_path(schema, data)
    return _refusal("schema_break", broken) if broken else None


def _first_member_refusal(
    members: Sequence[Json], kind: str, stored: Any, graph_id: str
) -> Refusal:
    """The first member of another graph or not stored: unscoped_id, unknown_member."""
    for member in members:
        parts = split_scoped(member["id"])
        if parts is None or parts[0] != graph_id:
            return _refusal("unscoped_id", member["id"])
        known = (
            stored.get(kind, {}).get(member["id"], []) if stored is not None else None
        )
        if known is not None and member["version"] not in known:
            return _refusal("unknown_member", member["id"])
    return None


def _check_members(data: Json, stored: Any, graph_id: str) -> Refusal:
    """unscoped_id for a header member of another graph (REQ-GTB-030).

    Checked before unknown_member for a member whose version is not stored; a member
    named twice is record_identity. A header of kind context looks its members up in
    the context tables, one of kind workflow in the workflow tables (REQ-GTB-026).
    """
    tables = (
        ("context_nodes", "context_edges")
        if data["kind"] == "context"
        else ("nodes", "edges")
    )
    for key, kind in zip(("nodes", "edges"), tables, strict=True):
        ids = [member["id"] for member in data[key]]
        if len(ids) != len(set(ids)):
            return _refusal("record_identity", key)
        refused = _first_member_refusal(data[key], kind, stored, graph_id)
        if refused:
            return refused
    return None


def _edge_ends_refusal(table: str, record: Json) -> Refusal:
    """record_identity for an edge record without a text `from` or `to`."""
    if table in EDGE_TABLES:
        for end in ("from", "to"):
            if not isinstance(record.get(end), str) or not record[end]:
                return _refusal("record_identity", end)
    return None


def _identity_refusal(table: str, record: Any, record_id: str | None) -> Refusal:
    """The refusal of a record without a good identity, or None."""
    if not is_dict(record) or not isinstance(record.get("id"), str) or not record["id"]:
        return _refusal("record_identity", "id" if is_dict(record) else "record")
    # a header pins by the ID inside, the storage finds by the record ID (REQ-GTB-021)
    if record_id is not None and record_id != record["id"]:
        return _refusal("record_identity", "id")
    # a step or connection belongs to one graph, its ID says which (REQ-GTB-029)
    if table in SCOPED and split_scoped(record["id"]) is None:
        return _refusal("unscoped_id", record["id"])
    return _edge_ends_refusal(table, record)


def _endpoint_refusal(table: str, record: Json, stored: Any) -> Refusal:
    """unknown_endpoint for an edge that ends in a node that is not stored."""
    if table in EDGE_TABLES and stored is not None:
        nodes = stored.get("context_nodes" if table == "context_edges" else "nodes", {})
        for end in (record["from"], record["to"]):
            if end not in nodes:
                return _refusal("unknown_endpoint", end)
    return None


def _graphs_refusal(table: str, record: Json, data: Json, stored: Any) -> Refusal:
    """The refusal of the members and the header of a graph record, or None."""
    if table != "graphs":
        return None
    refused = _check_members(data, stored, record["id"])
    return refused or (_header_refusal(data) if data["kind"] == "context" else None)


def _data_refusal(
    table: str, record: Json, data: Json, rest: tuple[Any, Any]
) -> Refusal:
    """The refusal of the JSON field of a record: its schema, ends and members."""
    categories, stored = rest
    schema, refused = (
        _node_schema(data, categories)
        if table == "graph_nodes"
        else (_RECORD_SCHEMAS.get(table), None)
    )
    if refused:
        return refused
    broken = _broken_path(schema, data)
    if broken:
        return _refusal("schema_break", broken)
    return _endpoint_refusal(table, record, stored) or _graphs_refusal(
        table, record, data, stored
    )


def _check(
    table: str,
    record: Any,
    categories: Any,
    stored: Any,
    record_id: str | None = None,
) -> Refusal:
    refused = _identity_refusal(table, record, record_id)
    if refused:
        return refused
    data = record.get("data")
    if not is_dict(data) or _too_deep(record):
        return _refusal("schema_break", "data")
    if table == "context_nodes":
        return _context_node_refusal(data, categories)
    return _data_refusal(table, record, data, (categories, stored))


def check_record(
    table: str,
    record: Any,
    categories: Any = None,
    stored: Any = None,
    record_id: str | None = None,
) -> Refusal:
    """None, or {"rule", "detail"} of the first broken rule of a record.

    Of graph_nodes, graph_edges, graphs, skills, context_nodes or context_edges
    (REQ-GTB-010, 011, 016, 019, 020, 021). `record_id` is the ID the caller writes the
    record under: when given and different from the `id` inside the record,
    record_identity names `id`. Pure: it stores nothing and changes neither the record
    nor `stored`. Any record gives a rule or None, never an exception (as A-60); a table
    that is not one of the six is a ValueError.
    """
    if table not in RECORD_TABLES:
        raise ValueError(f"not a record table of the graphs: {table}")
    try:
        return _check(table, record, categories, stored, record_id)
    # only a category's schema comes from the caller: it can be no schema, or hold a
    # reference that cannot be followed without the network (F-17)
    except (jsonschema.SchemaError, referencing.exceptions.Unresolvable):
        return _refusal("schema_break", "type")
    except RecursionError:
        # the validator (or a walk) ran out of stack: the record cannot be checked,
        # which says nothing about the record (F-30)
        return _refusal("schema_break", "data")
    except Exception:
        # a malformed record (for example a header whose members are not objects) is
        # refused, not raised
        return _refusal("record_identity", "record")


def _is_container(value: Any) -> bool:
    """True for exactly a dict, list or tuple (a subclass is left to copy.deepcopy)."""
    return type(value) in (dict, list, tuple)


def _copy_of(value: Any, copies: Mapping[int, Any]) -> Any:
    """The finished copy of a container, or a deepcopy of anything else."""
    return copies[id(value)] if _is_container(value) else copy.deepcopy(value)


def _unfinished_parts(value: Any, copies: Mapping[int, Any]) -> list[Any]:
    """The parts of a container that are containers without a copy yet."""
    parts = value.values() if is_dict(value) else value
    return [part for part in parts if _is_container(part) and id(part) not in copies]


def _copy_container(value: Any, copies: Mapping[int, Any]) -> Any:
    """A copy of a container whose container parts are copied already."""
    if is_dict(value):
        return {
            copy.deepcopy(key): _copy_of(part, copies) for key, part in value.items()
        }
    if is_list(value):
        return [_copy_of(part, copies) for part in value]
    return tuple(_copy_of(part, copies) for part in value)


def copy_document(doc: Any) -> Any:
    """A copy the backend keeps and get hands out.

    copy.deepcopy recurses with several frames per level, so a legal 200-level document
    failed when the caller was already deep in its call stack (F-25). This copy is
    iterative; like deepcopy it copies a container that is named twice once (the copy
    shares it too, so a document of 2**30 paths stays small). Containers never contain
    themselves here: validate refused that before. Whatever is no dict, list or tuple (a
    text, a number, an object of another type) is left to copy.deepcopy, a dict key too
    (a tuple as a key is not a part that is walked: it has no entry in `copies`).
    """
    copies: dict[int, Any] = {}  # id of a finished container -> its copy
    stack = [doc]
    while stack:
        value = stack[-1]
        if not _is_container(value) or id(value) in copies:
            stack.pop()
            continue
        waiting = _unfinished_parts(value, copies)
        if waiting:
            stack.extend(waiting)  # the parts first, then the container itself
            continue
        stack.pop()
        copies[id(value)] = _copy_container(value, copies)
    return _copy_of(doc, copies)


def to_object(record: Json, categories: Any = None) -> Json:
    """{"object": obj} for a node record, or {"refused": {"rule", "detail"}}.

    The rule is that of check_record (REQ-GTB-009, REQ-GTB-010). Nothing in the record
    is executed: a task definition is data only (REQ-GTB-008).
    """
    refused = check_record("graph_nodes", record, categories=categories)
    if refused:
        return {"refused": refused}
    data = copy_document(record["data"])
    if categories is not None:
        return {"object": ContextNode(record["id"], data.pop("type"), data)}
    type_id = data.pop("type")
    return {"object": CLASSES[type_id](record["id"], **data)}


def to_record(obj: Any) -> Json:
    """The node record of an object of a listed class; to_object(to_record(x)) equals x.

    Requirements: REQ-GTB-014. An optional field that is None is left out.
    """
    if isinstance(obj, ContextNode):
        return {
            "id": obj.id,
            "data": dict({"type": obj.type}, **copy.deepcopy(obj.fields)),
        }
    type_id = next((t for t, cls in CLASSES.items() if type(obj) is cls), None)
    if type_id is None:
        raise TypeError(f"not an object of a listed class: {obj!r}")
    data: Json = {"type": type_id}
    data.update(
        {
            name: copy.deepcopy(value)
            for name, value in vars(obj).items()
            if name != "id" and value is not None
        }
    )
    if type_id == "data":
        data.setdefault("parameters", {})
    return {"id": obj.id, "data": data}


# the type of a record and the kind of the same node in the v1 document (REQ-GTB-015); a
# master node has no document form
_KIND_OF_TYPE = {"data": "data", "transform": "process"}
_TYPE_OF_KIND = {kind: type_id for type_id, kind in _KIND_OF_TYPE.items()}


def _document_node(node: Json) -> Json:
    """The v1 document form of a node record, or {"refused": ...}."""
    type_id = node["data"]["type"]
    if type_id == "master":
        return {"refused": _refusal("not_representable", node["id"])}
    if type_id not in _KIND_OF_TYPE:
        return {"refused": _refusal("unknown_type", str(type_id))}
    rest = {
        name: copy.deepcopy(value)
        for name, value in node["data"].items()
        if name != "type"
    }
    return dict({"id": node["id"], "kind": _KIND_OF_TYPE[type_id]}, **rest)


def to_document(nodes: Iterable[Json], edges: Iterable[Json]) -> Json:
    """The v1 document {"nodes", "edges"} of node and edge records of one workflow.

    Or {"refused": {"rule", "detail"}} (REQ-GTB-015). transform becomes kind process,
    data stays data; the other fields of a node go flat beside id and kind, the JSON
    field of an edge under `data` with its id, so from_document gives the records back.
    A master node is not_representable, any other type unknown_type.
    """
    document_nodes: list[Json] = []
    for node in nodes:
        converted = _document_node(node)
        if "refused" in converted:
            return converted
        document_nodes.append(converted)
    document_edges = [
        {
            "id": e["id"],
            "from": e["from"],
            "to": e["to"],
            "data": copy.deepcopy(e["data"]),
        }
        for e in edges
    ]
    return {"document": {"nodes": document_nodes, "edges": document_edges}}


def _node_record(node: Any) -> Json:
    """The record of a v1 document node, or {"refused": ...} for an unknown kind."""
    kind = node.get("kind") if is_dict(node) else None
    if kind not in _TYPE_OF_KIND:
        return {
            "refused": _refusal(
                "node_identity", node.get("id") if is_dict(node) else None
            )
        }
    rest = {
        name: copy.deepcopy(value)
        for name, value in node.items()
        if name not in ("id", "kind")
    }
    return {"id": node["id"], "data": dict({"type": _TYPE_OF_KIND[kind]}, **rest)}


def from_document(doc: Any) -> Json:
    """{"nodes": [...], "edges": [...]} (records) of a v1 document.

    process becomes transform, data stays data. An edge without an id gets e1, e2, ...
    in order. The records are not checked: a v1 process node has no toolbox_id, so its
    record breaks the schema of transform until one is added.
    """
    nodes, edges = (
        (doc.get("nodes"), doc.get("edges")) if is_dict(doc) else (None, None)
    )
    if not is_list(nodes) or not is_list(edges):
        return {"refused": _refusal("node_identity", "nodes and edges must be lists")}
    records: list[Json] = []
    for node in nodes:
        record = _node_record(node)
        if "refused" in record:
            return record
        records.append(record)
    try:
        edge_records = [
            {
                "id": e.get("id", f"e{n + 1}"),
                "from": e["from"],
                "to": e["to"],
                "data": copy.deepcopy(e.get("data", {})),
            }
            for n, e in enumerate(edges)
        ]
    except (AttributeError, KeyError, TypeError):
        return {"refused": _refusal("node_identity", "an edge needs from and to")}
    return {"nodes": records, "edges": edge_records}
