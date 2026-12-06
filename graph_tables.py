"""
The tables of workflows (library entries) and context graphs and their validation: IF-301, provided to the Storage layer (REQ-GTB-001, REQ-GTB-003).

Both tables are versioned and never deleted (an edit is a new version). A document is valid when graph_rules finds no broken rule, so the Storage
layer refuses a bad edit on write (TB-edit, second line of defence behind the Backend).
"""
import copy
import json
import math
import re
from dataclasses import dataclass, field

import jsonschema
import referencing
import referencing.exceptions

try:
    from . import graph_rules
except ImportError:  # used as plain script / in tests
    import graph_rules

TABLES = {"workflows": {"versioned": True, "deletable": False}, "context_graphs": {"versioned": True, "deletable": False}}


def definitions():
    return {table: dict(rules) for table, rules in TABLES.items()}


def validate(table, doc):
    """None for a valid document, else {"rule", "detail"} of the first broken rule. A table that is not defined here is a ValueError (ask IF-302)."""
    if table not in TABLES:
        raise ValueError("not a graph table: %s" % (table,))
    broken = graph_rules.violation(doc)
    return None if broken is None else {"rule": broken[0], "detail": broken[1]}


# IF-301 v2 (A-90, G-V2.STORE): the graphs as separate records (REQ-GTB-005 to REQ-GTB-020).
# A-98: context_nodes and context_edges hold the nodes and edges of context graphs, so the check of a workflow node never sees a category.
RECORD_TABLES = ("graph_nodes", "graph_edges", "graphs", "skills", "context_nodes", "context_edges")

_MEMBERS = {"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string"}, "version": {"type": "integer", "minimum": 1}},
                                       "required": ["id", "version"]}}


# ---------------------------------------------------------------- the field language (IF-301 v6, D-633)
# One description of a type of step: a field list. The schema follows from it, for the fixed list and for the categories of a context graph alike.
INPUTS = ("text", "json", "number", "choice")


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _field_path(field):
    """The parts of a field's name, or ValueError for a field that is not in the field language."""
    if not isinstance(field, dict) or not isinstance(field.get("name"), str) or field.get("input") not in INPUTS:
        raise ValueError("not a field of the field language: %r" % (field,))
    parts = field["name"].split(".")
    if not all(parts):
        raise ValueError("an empty part in the path %r" % (field["name"],))
    # options and above become schema keywords: a wrong value would make a schema that is no schema
    if "options" in field and not isinstance(field["options"], list) or "above" in field and not _number(field["above"]):
        raise ValueError("options must be a list and above a number: %r" % (field,))
    return parts


def _leaf(field):
    """The schema of one field, by its input kind (the table of the field language)."""
    kind = field["input"]
    if kind == "json":
        return {"type": "object"} if field.get("object") else {}
    if kind == "number":
        schema = {"type": "integer" if field.get("whole") else "number"}
        if "above" in field:
            schema["exclusiveMinimum"] = field["above"]
        return schema
    if kind == "choice" and "options" in field and not field.get("keep_unknown"):
        return {"enum": list(field["options"])}
    return dict({"type": "string"}, **({"minLength": 1} if field.get("required") else {}))


def _object_at(schema, parts):
    """The object schema at the path `parts`, made on the way; ValueError for a path through a field that is not such an object."""
    for part in parts:
        properties = schema.setdefault("properties", {})
        schema = properties.setdefault(part, {"type": "object", "properties": {}})
        if "properties" not in schema:
            raise ValueError("the path goes through the field %r" % (part,))
    return schema


def _require(schema, parts):
    """Every part of the path in the `required` of its object, so the objects on the way must be there too."""
    for part in parts:
        required = schema.setdefault("required", [])
        if part not in required:
            required.append(part)
        schema = schema["properties"][part]


def _add_group(schema, group):
    """A need_one_of group: its fields share one parent object, which must be there and hold at least one of them (REQ-GTB-064)."""
    names = group.get("fields") if isinstance(group, dict) else None
    if not isinstance(names, list) or not names or not all(isinstance(name, str) and name for name in names):
        raise ValueError("not a need_one_of group: %r" % (group,))
    paths = [name.split(".") for name in names]
    parent = paths[0][:-1]
    if any(path[:-1] != parent for path in paths):
        raise ValueError("the fields of a group share one parent: %r" % (names,))
    _object_at(schema, parent)["anyOf"] = [{"required": [path[-1]]} for path in paths]
    _require(schema, parent)


def fields_to_schema(type_id, fields, need_one_of=None, closed=False):
    """IF-301 v6 (REQ-GTB-063 to 065): the JSON schema of a node of `type_id` from its field list. Categories are open; `closed` (the fixed list)
    refuses a key at the top that the list does not name. ValueError for a list that is not in the field language. Pure."""
    if not isinstance(fields, list) or not isinstance(need_one_of, (list, type(None))):
        raise ValueError("a field list and the need_one_of groups are lists")
    schema = {"type": "object", "properties": {"type": {"const": type_id}}, "required": ["type"]}
    for field in fields:
        parts = _field_path(field)
        parent = _object_at(schema, parts[:-1])
        if parts[-1] in parent["properties"]:       # a name given twice, `type`, or a leaf where a path needs an object: the list contradicts itself
            raise ValueError("the field %r is described twice" % (field["name"],))
        parent["properties"][parts[-1]] = _leaf(field)
        if field.get("required"):
            _require(schema, parts)
    for group in need_one_of or []:
        _add_group(schema, group)
    if closed:
        schema["additionalProperties"] = False
    return schema


# The fixed list of workflow node types as field lists (REQ-GTB-009, REQ-GTB-011, IF-301 v6); a new type is an amendment of IF-301.
# (type ID, fields, need_one_of); the order of the fields keeps the order of `required` of v5, so a step lacking two fields names the same one.
TYPE_FIELDS = [
    ("data", [{"name": "value", "input": "json"},
              {"name": "parameters", "input": "json", "object": True}], None),
    ("transform", [{"name": "toolbox_id", "input": "text", "required": True}], None),        # not empty since v6 (REQ-GTB-067)
    ("master", [{"name": "toolbox_id", "input": "text", "required": True},
                {"name": "stop.max_repetitions", "input": "number", "whole": True, "above": 0},
                {"name": "stop.max_seconds", "input": "number", "above": 0},
                {"name": "task", "input": "json", "object": True}],
     [{"fields": ["stop.max_repetitions", "stop.max_seconds"]}]),
]
# The JSON field of a node names its type; the types are closed (REQ-GTB-022).
TYPE_SCHEMAS = {type_id: fields_to_schema(type_id, fields, groups, closed=True) for type_id, fields, groups in TYPE_FIELDS}


# ---------------------------------------------------------------- the header of a context graph (IF-301 v6, D-632)

def _items(header, key):
    found = header.get(key, []) if isinstance(header, dict) else []
    return found if isinstance(found, list) else []


def _category_id(category):
    """The ID of a category item when it is a non-empty text, else None; such an ID counts for the ends of a relation (as the v6 mock)."""
    ok = isinstance(category, dict) and isinstance(category.get("id"), str) and category["id"]
    return category["id"] if ok else None


def _category_schema(category):
    """The schema of a category item with an ID, or ValueError; a category without `fields` has the empty field list (ASM-15)."""
    return fields_to_schema(category["id"], category.get("fields", []), category.get("need_one_of"))


def category_schemas(header):
    """IF-301 v6 (REQ-GTB-066): {category ID: schema} of every well-formed category of a context graph's header (its `data`, or a stored form
    with the header fields at the top); a malformed category is left out, rule `header` names it. Never raises."""
    schemas = {}
    for category in _items(header, "categories"):
        if _category_id(category) is not None:
            try:
                schemas[category["id"]] = _category_schema(category)
            except ValueError:
                continue
    return schemas


def _categories_malformed(header):
    categories = header.get("categories", [])
    if not isinstance(categories, list):
        return True
    ids = [_category_id(category) for category in categories]
    return None in ids or len(set(ids)) != len(ids) or any(not isinstance(c.get("fields", []), list) for c in categories)


def _relations_malformed(header, ids):
    relations = header.get("relations", [])
    if not isinstance(relations, list):
        return True
    names = []
    for relation in relations:
        if not isinstance(relation, dict) or not isinstance(relation.get("name"), str) or not relation["name"] or relation["name"] in names:
            return True
        names.append(relation["name"])
        if not all(isinstance(relation.get(end), list) and all(c in ids for c in relation[end]) for end in ("from", "to")):
            return True
    return False


def header_parts(header):
    """The parts of a context graph's header that rule C0 of IF-301 v6 names, each once, in the order `categories`, `categories.<id>`,
    `relations` (REQ-GTB-062, REQ-GTB-068). A header without categories and relations has none (ASM-15)."""
    parts = ["categories"] if _categories_malformed(header) else []
    ids = [cid for cid in map(_category_id, _items(header, "categories")) if cid is not None]
    for category in _items(header, "categories"):
        # a `fields` that is no list is named by `categories` already (one cause, one item)
        if _category_id(category) is not None and isinstance(category.get("fields", []), list):
            try:
                _category_schema(category)
            except ValueError:
                if "categories.%s" % category["id"] not in parts:
                    parts.append("categories.%s" % category["id"])
    return parts + (["relations"] if _relations_malformed(header, ids) else [])


def budget_ok(header):
    """True when the header has no budget or a finite number above 0 (rule C5 of IF-301 v6)."""
    return "budget" not in header or _number(header["budget"]) and header["budget"] > 0


def _header_refusal(data):
    """The Storage layer's guard on a context header (REQ-GTB-062): the first part rule C0 names, then the budget."""
    parts = header_parts(data)
    if parts:
        return _refusal("schema_break", parts[0])
    return None if budget_ok(data) else _refusal("schema_break", "budget")


_RECORD_SCHEMAS = {
    "graph_edges": {"type": "object"},
    "context_edges": {"type": "object"},
    "graphs": {"type": "object",
               "properties": {"kind": {"enum": ["workflow", "context"]}, "context_graph_id": {"type": "string"}, "testbench_id": {"type": "string"},
                              "description": {"type": "string"}, "nodes": _MEMBERS, "edges": _MEMBERS},
               "required": ["kind", "context_graph_id", "testbench_id", "description", "nodes", "edges"]},
    "skills": {"type": "object",
               "properties": {"command": {"type": "string"}, "workflow_graph_id": {"type": "string"}, "context_graph_id": {"type": "string"}},
               "required": ["command", "workflow_graph_id", "context_graph_id"]},
}


def _no_remote(uri):
    raise referencing.exceptions.NoSuchResource(ref=uri)


# A category schema comes from the caller and may hold text of the web: a $ref to a URL must never make the checker fetch it (F-17, CLAUDE.md);
# local references (#/...) are resolved inside the schema and keep working.
_NO_REMOTE = referencing.Registry(retrieve=_no_remote)
_validators = {}                                # keyed by the schema's JSON, so a caller's fresh but equal categories share one validator
_MAX_VALIDATORS = 128                           # bound: a caller with ever new schemas must not grow the cache without end (F-03)
MAX_DEPTH = 200                                 # levels of a record, the record itself is level 1 (REQ-GTB-027)
MAX_VALUES = 100000                             # values of a record, a value reached by two paths counted twice (REQ-GTB-028)


def record_definitions():
    """The six record tables, versioned and never deleted; the Storage layer keeps the versions from this (REQ-GTB-013)."""
    return {table: {"versioned": True, "deletable": False} for table in RECORD_TABLES}


def types():
    """The type IDs of the fixed list, sorted, each with its JSON schema."""
    return {type_id: copy.deepcopy(TYPE_SCHEMAS[type_id]) for type_id in sorted(TYPE_SCHEMAS)}


def _error_path(error):
    """(order, named): the path of a schema error as text and the path that names the broken field. A missing required key is named by that key
    but ordered at the path of its object; an additional field is named by its own key, the first in sorted order when there are several (REQ-GTB-022)."""
    path = [str(p) for p in error.absolute_path]
    if error.validator == "required":
        return path, path + [next(k for k in error.validator_value if k not in error.instance)]
    if error.validator == "additionalProperties":
        # as JSON Schema does: a key is allowed when `properties` names it or a pattern of `patternProperties` matches it somewhere (F-11)
        allowed = error.schema.get("properties", {})
        patterns = error.schema.get("patternProperties", {})
        extra = min(k for k in error.instance if k not in allowed and not any(re.search(pattern, k) for pattern in patterns))
        return path + [extra], path + [extra]
    return path, path


def _validator(schema):
    """The validator of a schema, built once: 500 node and 500 edge records must be checked in 500 ms. A schema that is no schema raises
    jsonschema.SchemaError (a category of a context graph comes from the caller)."""
    key = json.dumps(schema, sort_keys=True, default=str)
    if key not in _validators:
        if len(_validators) >= _MAX_VALIDATORS:
            _validators.clear()
        jsonschema.Draft202012Validator.check_schema(schema)
        _validators[key] = jsonschema.Draft202012Validator(schema, registry=_NO_REMOTE)
    return _validators[key]


def _too_deep(record):
    """True when the record has more than MAX_DEPTH levels of objects and lists (REQ-GTB-027) or more than MAX_VALUES values, a value counted for
    every path that reaches it (REQ-GTB-028). Iterative, so the check does not hit the recursion limit itself; it stops at the first value over
    a limit, so a record that shares sub-objects (2**30 paths) is refused after MAX_VALUES + 1 steps (F-22)."""
    stack, seen = [(record, 1)], 0
    while stack:
        value, level = stack.pop()
        seen += 1
        if level > MAX_DEPTH or seen > MAX_VALUES:
            return True
        if isinstance(value, dict):
            stack.extend((inner, level + 1) for inner in value.values())
        elif isinstance(value, (list, tuple)):          # a tuple counts like a list (F-24)
            stack.extend((inner, level + 1) for inner in value)
    return False


def _broken_path(schema, data):
    """The path of the first field that breaks the schema, in text order of the paths (TR-GTB-003), or None."""
    paths = sorted(_error_path(error) for error in _validator(schema).iter_errors(data))
    if not paths:
        return _non_finite_path(data)
    return ".".join(paths[0][1]) or "data"


def _non_finite_path(value):
    """The path of the first NaN or infinity in the data (depth first, in the order of the containers), or None: JSON has no such number and a
    schema's bounds let it pass (as in v1, A-60). Iterative, so a legal record is not refused because the caller's stack is deep (F-26)."""
    stack = [(value, ())]
    while stack:
        item, path = stack.pop()
        if isinstance(item, float) and not math.isfinite(item):
            return ".".join(path)
        if isinstance(item, dict):
            parts = list(item.items())
        elif isinstance(item, (list, tuple)):
            parts = list(enumerate(item))
        else:
            continue
        stack.extend((inner, path + (str(key),)) for key, inner in reversed(parts))     # reversed: the first part is popped first
    return None


SCOPED = ("graph_nodes", "graph_edges", "context_nodes", "context_edges")


def scoped(graph_id, local_id):
    """The record ID of a step or connection of a graph: `<graph id>/<local id>` (REQ-GTB-029, IF-301 v3)."""
    return "%s/%s" % (graph_id, local_id)


def split_scoped(record_id):
    """(graph id, local id) of a scoped record ID, cut at the first slash, or None when either part is empty (REQ-GTB-031)."""
    graph, sep, local = str(record_id).partition("/")
    return (graph, local) if sep and graph and local else None


def _refusal(rule, detail):
    return {"rule": rule, "detail": detail}


def _node_schema(data, categories):
    """(schema, None) for a node's JSON field, or (None, refusal): the type comes from the fixed list, for a context graph from its categories."""
    if "type" not in data:
        return None, _refusal("schema_break", "type")
    known = TYPE_SCHEMAS if categories is None else categories
    if not isinstance(data["type"], str) or data["type"] not in known:
        return None, _refusal("unknown_type", str(data["type"]))
    return known[data["type"]], None


def _context_node_refusal(data, categories):
    """The refusal for the JSON field of a context node, or None: the shape always (a non-empty text type), the category and its schema only when
    the caller passes the categories, because the Storage layer does not know them (REQ-GTB-024)."""
    if not isinstance(data.get("type"), str) or not data["type"]:
        return _refusal("schema_break", "type")
    if categories is None:
        return None
    schema, refused = _node_schema(data, categories)
    if refused:
        return refused
    broken = _broken_path(schema, data)
    return _refusal("schema_break", broken) if broken else None


def _check_members(data, stored, graph_id):
    """unscoped_id for a header member of another graph (REQ-GTB-030), checked before unknown_member for a member whose version is not stored;
    a member named twice is record_identity.
    A header of kind context looks its members up in the context tables, one of kind workflow in the workflow tables (REQ-GTB-026)."""
    names = ("context_nodes", "context_edges") if data["kind"] == "context" else ("nodes", "edges")
    for key, kind in zip(("nodes", "edges"), names):
        ids = [member["id"] for member in data[key]]
        if len(ids) != len(set(ids)):
            return _refusal("record_identity", key)
        for member in data[key]:
            parts = split_scoped(member["id"])
            if parts is None or parts[0] != graph_id:
                return _refusal("unscoped_id", member["id"])
            if stored is not None and member["version"] not in stored.get(kind, {}).get(member["id"], []):
                return _refusal("unknown_member", member["id"])
    return None


def _check(table, record, categories, stored, record_id=None):
    if not isinstance(record, dict) or not isinstance(record.get("id"), str) or not record["id"]:
        return _refusal("record_identity", "id" if isinstance(record, dict) else "record")
    if record_id is not None and record_id != record["id"]:     # a header pins by the ID inside, the storage finds by the record ID (REQ-GTB-021)
        return _refusal("record_identity", "id")
    if table in SCOPED and split_scoped(record["id"]) is None:     # a step or connection belongs to one graph, its ID says which (REQ-GTB-029)
        return _refusal("unscoped_id", record["id"])
    if table in ("graph_edges", "context_edges"):
        for end in ("from", "to"):
            if not isinstance(record.get(end), str) or not record[end]:
                return _refusal("record_identity", end)
    data = record.get("data")
    if not isinstance(data, dict) or _too_deep(record):
        return _refusal("schema_break", "data")
    if table == "context_nodes":
        return _context_node_refusal(data, categories)
    schema = _RECORD_SCHEMAS.get(table)
    if table == "graph_nodes":
        schema, refused = _node_schema(data, categories)
        if refused:
            return refused
    broken = _broken_path(schema, data)
    if broken:
        return _refusal("schema_break", broken)
    if table in ("graph_edges", "context_edges") and stored is not None:
        nodes = stored.get("context_nodes" if table == "context_edges" else "nodes", {})
        for end in (record["from"], record["to"]):
            if end not in nodes:
                return _refusal("unknown_endpoint", end)
    if table != "graphs":
        return None
    refused = _check_members(data, stored, record["id"])
    return refused or (_header_refusal(data) if data["kind"] == "context" else None)


def check_record(table, record, categories=None, stored=None, record_id=None):
    """None, or {"rule", "detail"} of the first broken rule of a record of graph_nodes, graph_edges, graphs, skills, context_nodes or context_edges (REQ-GTB-010, 011, 016, 019, 020, 021).
    `record_id` is the ID the caller writes the record under: when given and different from the `id` inside the record, record_identity names `id`.
    Pure: it stores nothing and changes neither the record nor `stored`. Any record gives a rule or None, never an exception (as A-60);
    a table that is not one of the six is a ValueError."""
    if table not in RECORD_TABLES:
        raise ValueError("not a record table of the graphs: %s" % (table,))
    try:
        return _check(table, record, categories, stored, record_id)
    # only a category's schema comes from the caller: it can be no schema, or hold a reference that cannot be followed without the network (F-17)
    except (jsonschema.SchemaError, referencing.exceptions.Unresolvable):
        return _refusal("schema_break", "type")
    except RecursionError:                      # the validator (or a walk) ran out of stack: the record cannot be checked, which says nothing about the record (F-30)
        return _refusal("schema_break", "data")
    except Exception:                           # a malformed record (for example a header whose members are not objects) is refused, not raised
        return _refusal("record_identity", "record")


def copy_document(doc):
    """A copy the backend keeps and get hands out. copy.deepcopy recurses with several frames per level, so a legal 200-level document failed when
    the caller was already deep in its call stack (F-25). This copy is iterative; like deepcopy it copies a container that is named twice once
    (the copy shares it too, so a document of 2**30 paths stays small). Containers never contain themselves here: validate refused that before.
    Whatever is no dict, list or tuple (a text, a number, an object of another type) is left to copy.deepcopy, a dict key too (a tuple as a key is
    not a part that is walked: it has no entry in `copies`)."""
    containers = (dict, list, tuple)
    copies = {}                                 # id of a finished container -> its copy

    def done(value):
        return copies[id(value)] if type(value) in containers else copy.deepcopy(value)

    stack = [doc]
    while stack:
        value = stack[-1]
        if type(value) not in containers or id(value) in copies:
            stack.pop()
            continue
        parts = value.values() if type(value) is dict else value
        waiting = [part for part in parts if type(part) in containers and id(part) not in copies]
        if waiting:
            stack.extend(waiting)               # the parts first, then the container itself
            continue
        stack.pop()
        if type(value) is dict:
            copies[id(value)] = {copy.deepcopy(key): done(part) for key, part in value.items()}
        elif type(value) is list:
            copies[id(value)] = [done(part) for part in value]
        else:
            copies[id(value)] = tuple(done(part) for part in value)
    return done(doc)


@dataclass
class DataNode:
    id: str
    value: object = None
    parameters: dict = field(default_factory=dict)


@dataclass
class TransformNode:
    id: str
    toolbox_id: str = ""


@dataclass
class MasterNode:
    id: str
    toolbox_id: str = ""
    stop: dict = field(default_factory=dict)
    task: object = None


@dataclass
class ContextNode:
    """A node of a context graph: its category (type), and the rest of its JSON field."""
    id: str
    type: str
    fields: dict = field(default_factory=dict)


# the class of each type ID (REQ-GTB-009): the type ID alone decides, so a new type is a new class here and a new schema above
CLASSES = {"data": DataNode, "transform": TransformNode, "master": MasterNode}


def to_object(record, categories=None):
    """{"object": obj} for a node record, or {"refused": {"rule", "detail"}} with the rule of check_record (REQ-GTB-009, REQ-GTB-010).
    Nothing in the record is executed: a task definition is data only (REQ-GTB-008)."""
    refused = check_record("graph_nodes", record, categories=categories)
    if refused:
        return {"refused": refused}
    data = copy_document(record["data"])
    if categories is not None:
        return {"object": ContextNode(record["id"], data.pop("type"), data)}
    type_id = data.pop("type")
    return {"object": CLASSES[type_id](record["id"], **data)}


def to_record(obj):
    """The node record of an object of a listed class; to_object(to_record(x)) equals x (REQ-GTB-014). An optional field that is None is left out."""
    if isinstance(obj, ContextNode):
        return {"id": obj.id, "data": dict({"type": obj.type}, **copy.deepcopy(obj.fields))}
    type_id = next((t for t, cls in CLASSES.items() if type(obj) is cls), None)
    if type_id is None:
        raise TypeError("not an object of a listed class: %r" % (obj,))
    data = {"type": type_id}
    data.update({name: copy.deepcopy(value) for name, value in vars(obj).items() if name != "id" and value is not None})
    if type_id == "data":
        data.setdefault("parameters", {})
    return {"id": obj.id, "data": data}


# the type of a record and the kind of the same node in the v1 document (REQ-GTB-015); a master node has no document form
_KIND_OF_TYPE = {"data": "data", "transform": "process"}
_TYPE_OF_KIND = {kind: type_id for type_id, kind in _KIND_OF_TYPE.items()}


def to_document(nodes, edges):
    """The v1 document {"nodes", "edges"} of node and edge records of one workflow, or {"refused": {"rule", "detail"}} (REQ-GTB-015).
    transform becomes kind process, data stays data; the other fields of a node go flat beside id and kind, the JSON field of an edge under
    `data` with its id, so from_document gives the records back. A master node is not_representable, any other type unknown_type."""
    document_nodes = []
    for node in nodes:
        type_id = node["data"]["type"]
        if type_id == "master":
            return {"refused": _refusal("not_representable", node["id"])}
        if type_id not in _KIND_OF_TYPE:
            return {"refused": _refusal("unknown_type", str(type_id))}
        rest = {name: copy.deepcopy(value) for name, value in node["data"].items() if name != "type"}
        document_nodes.append(dict({"id": node["id"], "kind": _KIND_OF_TYPE[type_id]}, **rest))
    document_edges = [{"id": e["id"], "from": e["from"], "to": e["to"], "data": copy.deepcopy(e["data"])} for e in edges]
    return {"document": {"nodes": document_nodes, "edges": document_edges}}


def from_document(doc):
    """{"nodes": [...], "edges": [...]} (records) of a v1 document: process becomes transform, data stays data. An edge without an id gets e1, e2, ...
    in order. The records are not checked: a v1 process node has no toolbox_id, so its record breaks the schema of transform until one is added."""
    nodes, edges = (doc.get("nodes"), doc.get("edges")) if isinstance(doc, dict) else (None, None)
    if not isinstance(nodes, list) or not isinstance(edges, list):
        return {"refused": _refusal("node_identity", "nodes and edges must be lists")}
    records = []
    for node in nodes:
        kind = node.get("kind") if isinstance(node, dict) else None
        if kind not in _TYPE_OF_KIND:
            return {"refused": _refusal("node_identity", node.get("id") if isinstance(node, dict) else None)}
        rest = {name: copy.deepcopy(value) for name, value in node.items() if name not in ("id", "kind")}
        records.append({"id": node["id"], "data": dict({"type": _TYPE_OF_KIND[kind]}, **rest)})
    try:
        edge_records = [{"id": e.get("id", "e%d" % (n + 1)), "from": e["from"], "to": e["to"], "data": copy.deepcopy(e.get("data", {}))}
                        for n, e in enumerate(edges)]
    except (AttributeError, KeyError, TypeError):
        return {"refused": _refusal("node_identity", "an edge needs from and to")}
    return {"nodes": records, "edges": edge_records}
