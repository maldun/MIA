"""Mock of IF-301 v6, the header of a context graph, the field language and the eight rules of the context kind (A-225, D-632 to D-634, D-639;
protected; changes by amendment together with the suite). Complexity 1: pure functions, nothing stored, no product code imported.

GraphTablesV6Mock (the record checks; everything else of v2 to v5 from GraphTablesV2Mock):
- fields_to_schema(type_id, fields, need_one_of=None, closed=False) -> JSON schema, ValueError for a list that is not in the field language
- category_schemas(header) -> {category ID: schema} of every category whose field list is in the field language; never raises
- check_record: a header of kind `context` whose categories or relations break rule C0 is schema_break naming its first part, a budget that breaks
  rule C5 schema_break `budget`; the types of the fixed list are those the field lists give (`toolbox_id` a non-empty text, golden 42)
RuleSetV6Mock (the rule set; everything of v4 and v5 from LoaderV5Mock):
- kinds()["context"]["rules"] = header, step_identity, connection_endpoints, duplicate_connection, category, budget, source_note, relation
- rule_report of a context graph reads categories, relations and budget at the top of the stored form

Interpretations this mock fixes where the contract text is short (points for the review of A-225):
- a category without `fields` has the empty field list (as the prototype's header_problem); `name` and other keys of a field are not checked
  beyond the field language (`name` a non-empty text, `input` one of the four kinds);
- a category ID counts as a category of the header for `from` and `to` of a relation when its item has a non-empty text `id`, even when its
  field list is named by C0;
- C7: a connection whose relation is not listed is named whatever its ends are (the ASM-14 exception is about the ends, as in the prototype);
  the ends are checked only when both are existing steps of categories that have a schema (category_schemas);
- C4 to C7 meet a step or connection that is not an object as one with empty data, named by str() of it (as rule 1 and rule 3 do).
Since A-228 (D-652) the contract says it: a field list that contradicts itself (a path through another field, a name given twice or `type`,
`options` not a list, `above` not a finite number, `need_one_of` not a list) is not in the field language.
"""
import copy
import math

from if_301_graph_tables_v2 import GraphTablesV2Mock
from if_301_graph_tables_v4 import TEXT as V4_TEXT, _text
from if_301_graph_tables_v5 import LoaderV5Mock

INPUTS = ("text", "json", "number", "choice")
CONTEXT_RULES = ["header", "step_identity", "connection_endpoints", "duplicate_connection", "category", "budget", "source_note", "relation"]
TEXT = dict(V4_TEXT, **{
    "header": "the graph's categories or relations are not well formed",
    "category": "a step's category is not one of the graph's categories, or its fields do not match the category",
    "budget": "the graph's budget is not a positive number",
    "source_note": "a step or connection has no source note",
    "relation": "a connection's relation is not one of the graph's relations, or it joins categories the relation does not allow",
})


# ---------------------------------------------------------------- the field language

def _leaf(field):
    kind = field.get("input")
    if kind == "text":
        return {"type": "string", **({"minLength": 1} if field.get("required") else {})}
    if kind == "json":
        return {"type": "object"} if field.get("object") else {}
    if kind == "number":
        schema = {"type": "integer" if field.get("whole") else "number"}
        if "above" in field:
            schema["exclusiveMinimum"] = field["above"]
        return schema
    if kind == "choice":
        if "options" in field and not field.get("keep_unknown"):
            return {"enum": list(field["options"])}
        return {"type": "string", **({"minLength": 1} if field.get("required") else {})}
    raise ValueError("not an input of the field language: %r" % (kind,))


def _object_at(schema, parts):
    for part in parts:
        schema = schema.setdefault("properties", {}).setdefault(part, {"type": "object", "properties": {}})
        if "properties" not in schema:
            raise ValueError("the path goes through the field %r (A-228)" % (part,))
    return schema


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _require(schema, parts):
    node = schema
    for part in parts:
        node.setdefault("required", [])
        if part not in node["required"]:
            node["required"].append(part)
        node = node["properties"][part]


def fields_to_schema(type_id, fields, need_one_of=None, closed=False):
    if not isinstance(fields, list) or not isinstance(need_one_of, (list, type(None))):
        raise ValueError("a field list and the need_one_of groups are lists")
    schema = {"type": "object", "properties": {"type": {"const": type_id}}, "required": ["type"]}
    for field in fields:
        if not isinstance(field, dict) or not isinstance(field.get("name"), str) or not field["name"] or field.get("input") not in INPUTS:
            raise ValueError("not a field of the field language: %r" % (field,))
        parts = field["name"].split(".")
        if not all(parts):
            raise ValueError("an empty part in the path %r" % (field["name"],))
        if "options" in field and not isinstance(field["options"], list) or "above" in field and not _finite(field["above"]):
            raise ValueError("options must be a list and above a finite number (A-228): %r" % (field,))
        parent = _object_at(schema, parts[:-1])
        if parts[-1] in parent.setdefault("properties", {}):
            raise ValueError("the field %r is described twice, or is `type` (A-228)" % (field["name"],))
        parent["properties"][parts[-1]] = _leaf(field)
        if field.get("required"):
            _require(schema, parts)
    for group in need_one_of or []:
        if not isinstance(group, dict) or not isinstance(group.get("fields"), list) or not group["fields"] \
                or not all(isinstance(name, str) and name for name in group["fields"]):
            raise ValueError("not a need_one_of group: %r" % (group,))
        paths = [str(name).split(".") for name in group["fields"]]
        prefix = paths[0][:-1]
        if any(path[:-1] != prefix for path in paths):
            raise ValueError("the fields of a group share one parent: %r" % (group["fields"],))
        _object_at(schema, prefix)["anyOf"] = [{"required": [path[-1]]} for path in paths]
        if prefix:
            _require(schema, prefix)
    if closed:
        schema["additionalProperties"] = False
    return schema


def _categories(header):
    cats = header.get("categories", []) if isinstance(header, dict) else []
    return cats if isinstance(cats, list) else []


def category_schemas(header):
    out = {}
    for cat in _categories(header):
        if not isinstance(cat, dict) or not isinstance(cat.get("id"), str) or not cat["id"]:
            continue
        try:
            out[cat["id"]] = fields_to_schema(cat["id"], cat.get("fields", []), cat.get("need_one_of"))
        except (ValueError, TypeError, AttributeError):
            continue
    return out


def header_parts(header):
    """The parts rule C0 names, each once, in the order categories, categories.<id>, relations."""
    parts, ids = [], []
    cats = header.get("categories", [])
    if not isinstance(cats, list):
        parts.append("categories")
        cats = []
    for cat in cats:
        if not isinstance(cat, dict) or not isinstance(cat.get("id"), str) or not cat["id"] or not isinstance(cat.get("fields", []), list) \
                or cat["id"] in ids:
            if "categories" not in parts:
                parts.append("categories")
            if isinstance(cat, dict) and isinstance(cat.get("id"), str) and cat["id"]:
                ids.append(cat["id"])
            continue
        ids.append(cat["id"])
    for cat in cats:
        if isinstance(cat, dict) and isinstance(cat.get("id"), str) and cat["id"] and isinstance(cat.get("fields", []), list):
            try:                                            # a `fields` that is not a list is named by `categories` already (one cause, one item)
                fields_to_schema(cat["id"], cat.get("fields", []), cat.get("need_one_of"))
            except (ValueError, TypeError, AttributeError):
                if "categories.%s" % cat["id"] not in parts:
                    parts.append("categories.%s" % cat["id"])
    rels, names, bad = header.get("relations", []), [], False
    if not isinstance(rels, list):
        bad, rels = True, []
    for rel in rels:
        if (not isinstance(rel, dict) or not isinstance(rel.get("name"), str) or not rel["name"] or rel["name"] in names
                or not all(isinstance(rel.get(end), list) and all(c in ids for c in rel[end]) for end in ("from", "to"))):
            bad = True
        if isinstance(rel, dict) and isinstance(rel.get("name"), str):
            names.append(rel["name"])
    if bad:
        parts.append("relations")
    return parts


def _budget_ok(budget):
    return isinstance(budget, (int, float)) and not isinstance(budget, bool) and math.isfinite(budget) and budget > 0


# ---------------------------------------------------------------- the record checks

FIELD_LISTS = [
    ("data", [{"name": "value", "input": "json"}, {"name": "parameters", "input": "json", "object": True}], None),
    ("transform", [{"name": "toolbox_id", "input": "text", "required": True}], None),
    ("master", [{"name": "toolbox_id", "input": "text", "required": True},
                {"name": "stop.max_repetitions", "input": "number", "whole": True, "above": 0},
                {"name": "stop.max_seconds", "input": "number", "above": 0},
                {"name": "task", "input": "json", "object": True}],
     [{"fields": ["stop.max_repetitions", "stop.max_seconds"]}]),
]
TYPE_SCHEMAS = {type_id: fields_to_schema(type_id, fields, groups, closed=True) for type_id, fields, groups in FIELD_LISTS}


class GraphTablesV6Mock(GraphTablesV2Mock):
    def types(self):
        return {type_id: copy.deepcopy(TYPE_SCHEMAS[type_id]) for type_id in sorted(TYPE_SCHEMAS)}

    def fields_to_schema(self, type_id, fields, need_one_of=None, closed=False):
        return fields_to_schema(type_id, fields, need_one_of, closed)

    def category_schemas(self, header):
        try:
            return category_schemas(header)
        except Exception:       # never raises (IF-301 v6)
            return {}

    def check_record(self, table, record, categories=None, stored=None, record_id=None):
        data = record.get("data") if isinstance(record, dict) else None
        if table == "graph_nodes" and categories is None and isinstance(data, dict) and data.get("type") in TYPE_SCHEMAS:
            categories = TYPE_SCHEMAS           # the fixed list of v6: the schemas its field lists give
        refused = super().check_record(table, record, categories, stored, record_id)
        if refused or table != "graphs" or not isinstance(data, dict) or data.get("kind") != "context":
            return refused
        parts = header_parts(data)
        if parts:
            return {"rule": "schema_break", "detail": parts[0]}
        if "budget" in data and not _budget_ok(data["budget"]):
            return {"rule": "schema_break", "detail": "budget"}
        return None

    def to_object(self, record, categories=None):
        if categories is None:
            refused = self.check_record("graph_nodes", record)
            if refused:
                return {"refused": refused}
        return super().to_object(record, categories)


# ---------------------------------------------------------------- the rule set

def _data(item):
    data = item.get("data") if isinstance(item, dict) else None
    return data if isinstance(data, dict) else {}


def _id(item):
    return _text(item.get("id") if isinstance(item, dict) else item)


def _source_ok(item):
    note = _data(item).get("source")
    return isinstance(note, str) and bool(note.strip())


class RuleSetV6Mock(LoaderV5Mock):
    def kinds(self):
        found = super().kinds()
        found["context"]["rules"] = list(CONTEXT_RULES)
        return found

    def rule_report(self, graph):
        if not isinstance(graph, dict) or self._kind(graph) != "context":
            return super().rule_report(graph)
        found = self._broken(graph)
        report = []
        for rule in CONTEXT_RULES:
            parts = found[rule]
            if parts:
                report.append({"rule": rule, "parts": list(dict.fromkeys(parts)), "text": TEXT[rule]})
        return report

    def _broken(self, graph):
        found = super()._broken(graph)
        if self._kind(graph) != "context":
            return found
        nodes = graph.get("nodes") if isinstance(graph.get("nodes"), list) else []
        edges = graph.get("edges") if isinstance(graph.get("edges"), list) else []
        header = header_parts(graph)
        found["header"] = header
        schemas = category_schemas(graph)
        named = {part.split(".", 1)[1] for part in header if part.startswith("categories.")}
        tables = GraphTablesV6Mock()
        found["category"] = []
        for node in nodes:
            data = _data(node)
            kind = data.get("type")
            if isinstance(kind, str) and kind in named:
                continue                                    # one cause, one item: C0 names the category (ASM-14)
            if not isinstance(kind, str) or kind not in schemas \
                    or tables.check_record("context_nodes", {"id": "g/x", "data": data}, categories=schemas) is not None:
                found["category"].append(_id(node))
        found["budget"] = ["budget"] if "budget" in graph and not _budget_ok(graph["budget"]) else []
        found["source_note"] = [_id(i) for i in nodes + edges if not _source_ok(i)]
        relations = {r["name"]: r for r in graph.get("relations", []) if isinstance(r, dict) and isinstance(r.get("name"), str)} \
            if isinstance(graph.get("relations"), list) else {}
        category_of = {n["id"]: _data(n).get("type") for n in nodes if isinstance(n, dict) and isinstance(n.get("id"), str)}
        found["relation"] = []
        for edge in edges:
            name = _data(edge).get("relation")
            rel = relations.get(name) if isinstance(name, str) else None
            if rel is None:
                found["relation"].append(_id(edge))
                continue
            if "relations" in header or not isinstance(edge, dict):
                continue                                    # C0 names the relations: their ends are not judged again
            start, end = category_of.get(edge.get("from")), category_of.get(edge.get("to"))
            if start in schemas and end in schemas and (start not in rel.get("from", []) or end not in rel.get("to", [])):
                found["relation"].append(_id(edge))
        return found

