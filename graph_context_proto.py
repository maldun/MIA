"""PROTOTYPE round 06 (G-V4.CONTEXT, FR-75; D-632 to D-634): the context kind with its categories, relations and budget in the graph's header.

Header of a context graph (D-632, applying D-429 (3), (4)): next to the fields of every header
  categories  [{id, name, fields, need_one_of?}]   the types of node of this graph; `fields` in the field language of round 05 CP21
  relations   [{name, from: [category], to: [category]}]   the types of connection, each with the categories it may join
  budget      a positive number of tokens, optional
They are versioned with the graph. Re-use is by copy (`copy_definitions`): after the copy they belong to the graph that received them.

fields_to_schema(type_id, fields, need_one_of, closed) -> the JSON schema of a node of that type (D-633: the field list is the only description)
report(graph) -> [{"rule", "parts", "text"}], every broken rule of the seven of D-634 in their fixed order
ContextGraphModel  the product's GraphModel, carrying the header extras and checking each context node against its category (the store's check
                   fed from the header instead of the caller, REQ-GTB-024)
Product modules are wrapped, never changed (run.md of round 06).
"""
import copy
import math

try:
    from . import graph_model, graph_rule_set, graph_tables
except ImportError:
    import graph_model
    import graph_rule_set
    import graph_tables

EXTRAS = ("categories", "relations", "budget")
SOURCE = "source"           # the key of the source note in the data of every node and connection (FR-102, D-634 (6))
RULES = ("step_identity", "connection_endpoints", "duplicate_connection", "category", "budget", "source_note", "relation")
TEXTS = {**{rule: graph_rule_set.TEXTS[rule] for rule in RULES[:3]},
         "category": "a step's category is not one of the graph's categories, or its fields do not match the category",
         "budget": "the graph's budget is not a positive number",
         "source_note": "a step or connection has no source note",
         "relation": "a connection's relation is not one of the graph's relations, or it joins categories the relation does not allow"}
INPUTS = ("text", "json", "number", "choice")


# ---------------------------------------------------------------- the field language (CP21) as JSON schema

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
    raise ValueError("unknown input %r" % (kind,))


def _object_at(schema, parts):
    """the object schema at the path `parts` below `schema`, made on the way"""
    for part in parts:
        props = schema.setdefault("properties", {})
        schema = props.setdefault(part, {"type": "object", "properties": {}})
    return schema


def _require(schema, parts):
    """every object on the way to `parts` is required in its parent"""
    node = schema
    for part in parts:
        if part not in node.setdefault("required", []):
            node["required"].append(part)
        node = node["properties"][part]


def fields_to_schema(type_id, fields, need_one_of=None, closed=False):
    """The JSON schema of a node of type `type_id` whose known fields are `fields` (CP21: name is a path, input text/json/number/choice).
    A required field must be there and, for text, not empty; `need_one_of` groups (whose fields share one parent object) need at least one of them,
    and that parent object must be there; `closed` refuses any key at the top that the list does not name (the workflow types, TYPE_SCHEMAS)."""
    schema = {"type": "object", "properties": {"type": {"const": type_id}}, "required": ["type"]}
    for field in fields:
        parts = field["name"].split(".")
        parent = _object_at(schema, parts[:-1])
        parent.setdefault("properties", {})[parts[-1]] = _leaf(field)
        if field.get("required"):
            _require(schema, parts[:-1])
            if parts[-1] not in parent.setdefault("required", []):
                parent["required"].append(parts[-1])
    for group in need_one_of or []:
        paths = [name.split(".") for name in group["fields"]]
        prefix = paths[0][:-1]
        if any(p[:-1] != prefix for p in paths):
            raise ValueError("need_one_of fields must share one parent: %r" % (group["fields"],))
        parent = _object_at(schema, prefix)
        parent["anyOf"] = [{"required": [p[-1]]} for p in paths]
        if prefix:
            _require(schema, prefix)
    if closed:
        schema["additionalProperties"] = False
    for obj in _objects(schema):
        if "required" in obj and not obj["required"]:
            del obj["required"]
    return schema


def _objects(schema):
    yield schema
    for sub in (schema.get("properties") or {}).values():
        if sub.get("type") == "object" and "properties" in sub:
            yield from _objects(sub)


# ---------------------------------------------------------------- the header

def extras(graph):
    """the header extras of a context graph, as stored (absent keys stay absent)"""
    return {key: copy.deepcopy(graph[key]) for key in EXTRAS if key in graph}


def categories_of(graph):
    return [c for c in graph.get("categories") or [] if isinstance(c, dict)]


def category_schemas(graph):
    """{category id: JSON schema} of a context graph; a category whose field list cannot be turned into a schema is left out (its nodes are then
    refused by the category rule, and header_problem names it)"""
    out = {}
    for cat in categories_of(graph):
        try:
            out[cat["id"]] = fields_to_schema(cat["id"], cat.get("fields") or [], cat.get("need_one_of"))
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return out


def header_problem(graph):
    """None, or {"rule": "schema_break", "detail"} for a header whose categories or relations are not well formed (a record check of the header,
    before the rules): categories a list of objects with a unique non-empty text id and a valid field list, relations a list with unique names and
    from/to lists of known categories. A header without them is an empty list (CP26: the stored headers of today have none)."""
    cats = graph.get("categories", [])
    if not isinstance(cats, list):
        return {"rule": "schema_break", "detail": "categories"}
    ids = []
    for cat in cats:
        if not isinstance(cat, dict) or not isinstance(cat.get("id"), str) or not cat["id"] or not isinstance(cat.get("fields", []), list):
            return {"rule": "schema_break", "detail": "categories"}
        ids.append(cat["id"])
        for field in cat.get("fields", []):
            if not isinstance(field, dict) or not isinstance(field.get("name"), str) or not field["name"] or field.get("input") not in INPUTS:
                return {"rule": "schema_break", "detail": "categories.%s" % cat["id"]}
        try:
            fields_to_schema(cat["id"], cat.get("fields", []), cat.get("need_one_of"))
        except (KeyError, TypeError, ValueError, AttributeError):
            return {"rule": "schema_break", "detail": "categories.%s" % cat["id"]}
    if len(ids) != len(set(ids)):
        return {"rule": "schema_break", "detail": "categories"}
    rels = graph.get("relations", [])
    if not isinstance(rels, list):
        return {"rule": "schema_break", "detail": "relations"}
    names = []
    for rel in rels:
        if (not isinstance(rel, dict) or not isinstance(rel.get("name"), str) or not rel["name"]
                or not all(isinstance(rel.get(end), list) and all(c in ids for c in rel[end]) for end in ("from", "to"))):
            return {"rule": "schema_break", "detail": "relations"}
        names.append(rel["name"])
    if len(names) != len(set(names)):
        return {"rule": "schema_break", "detail": "relations"}
    return None


# ---------------------------------------------------------------- the seven rules (D-634)

def _data(item):
    data = item.get("data") if isinstance(item, dict) else None
    return data if isinstance(data, dict) else {}


def _category(graph):
    schemas = category_schemas(graph)
    bad = []
    for node in graph.get("nodes") or []:
        data = _data(node)
        if not isinstance(data.get("type"), str) or data["type"] not in schemas:
            bad.append(str(node.get("id")))
            continue
        record = {"id": "g/%s" % (node.get("id") or "x"), "data": data}
        if graph_tables.check_record("context_nodes", record, categories=schemas):
            bad.append(str(node.get("id")))
    return bad


def _budget(graph):
    if "budget" not in graph:
        return []
    b = graph["budget"]
    ok = isinstance(b, (int, float)) and not isinstance(b, bool) and math.isfinite(b) and b > 0
    return [] if ok else ["budget"]


def _source_note(graph):
    items = list(graph.get("nodes") or []) + list(graph.get("edges") or [])
    return [str(i.get("id")) for i in items if not (isinstance(_data(i).get(SOURCE), str) and _data(i)[SOURCE].strip())]


def _relation(graph):
    rels = {r["name"]: r for r in graph.get("relations") or [] if isinstance(r, dict) and "name" in r}
    type_of = {n.get("id"): _data(n).get("type") for n in graph.get("nodes") or []}
    known = {c.get("id") for c in categories_of(graph)}
    bad = []
    for edge in graph.get("edges") or []:
        rel = rels.get(_data(edge).get("relation"))
        a, b = edge.get("from"), edge.get("to")
        if rel is None:
            bad.append(str(edge.get("id")))
        # an end whose category is unknown is named by the category rule already (one cause, one item; ASM-14)
        elif (a in type_of and b in type_of and type_of[a] in known and type_of[b] in known
              and (type_of[a] not in rel.get("from", []) or type_of[b] not in rel.get("to", []))):
            bad.append(str(edge.get("id")))
    return bad


_OWN = {"category": _category, "budget": _budget, "source_note": _source_note, "relation": _relation}


def report(graph):
    """Every broken rule of a context graph in the fixed order of D-634; rules 1 to 3 are the product's (graph_rule_set), 4 to 7 this round's.
    Any input gives an answer, never an exception (as REQ-GTB-040)."""
    out = [item for item in graph_rule_set.rule_report({**graph, "kind": "context"})]
    for rule in RULES[3:]:
        try:
            parts = _OWN[rule](graph)
        except Exception:       # noqa: BLE001 -- a malformed graph breaks the rule rather than the check
            parts = ["graph"]
        if parts:
            out.append({"rule": rule, "parts": parts, "text": TEXTS[rule]})
    return out


# ---------------------------------------------------------------- re-use by copy (D-632)

def copy_definitions(target, source, categories, relations=()):
    """(new header extras of `target`, None) with the named categories and relations of `source` copied in, or (None, refusal).
    A category or relation whose ID is already in the target is refused unless it is the same definition (then it is left as it is); a relation is
    copied only when every category it names is in the target after the copy."""
    have = {c["id"]: c for c in categories_of(target)}
    src = {c["id"]: c for c in categories_of(source)}
    cats = [copy.deepcopy(c) for c in categories_of(target)]
    for cid in categories:
        if cid not in src:
            return None, {"error": "not_found", "detail": "category %s" % cid}
        if cid in have:
            if have[cid] != src[cid]:
                return None, {"error": "name_taken", "detail": "category %s" % cid}
            continue
        cats.append(copy.deepcopy(src[cid]))
    known = {c["id"] for c in cats}
    rels = [copy.deepcopy(r) for r in target.get("relations") or []]
    have_r = {r["name"]: r for r in rels}
    src_r = {r["name"]: r for r in source.get("relations") or []}
    for name in relations:
        if name not in src_r:
            return None, {"error": "not_found", "detail": "relation %s" % name}
        rel = src_r[name]
        if not all(c in known for c in rel["from"] + rel["to"]):
            return None, {"error": "missing_category", "detail": "relation %s" % name}
        if name in have_r:
            if have_r[name] != rel:
                return None, {"error": "name_taken", "detail": "relation %s" % name}
            continue
        rels.append(copy.deepcopy(rel))
    out = extras(target)
    out["categories"], out["relations"] = cats, rels
    return out, None


# ---------------------------------------------------------------- the store, with the header extras

class ContextGraphModel(graph_model.GraphModel):
    """GraphModel of the product with the header extras of a context graph kept and read back, the seven rules before a save, and the record check
    of every context node fed with the categories of its graph's header (REQ-GTB-024 asks the caller for them; here the header is the caller)."""

    def save_graph(self, graph):
        if graph.get("kind") == "context":
            problem = header_problem(graph)
            if problem:
                return graph_model.SaveResult(False, None, [], problem["rule"], problem["detail"])
            rules = report(graph)
            if rules:
                return graph_model.SaveResult(False, None, [p for item in rules for p in item["parts"]], None, None, rules)
        return super().save_graph(graph)

    def _first_refusal(self, graph, kind, nodes, edges):
        refused = super()._first_refusal(graph, kind, nodes, edges)
        if refused or kind != "context":
            return refused
        schemas = category_schemas(graph)
        for node in nodes:
            broken = graph_tables.check_record("context_nodes", node, categories=schemas, record_id=node["id"])
            if broken:
                return graph_model.SaveResult(False, None, [], broken["rule"], broken["detail"])
        return None

    def _write(self, graph, kind, nodes, edges):
        # as GraphModel._write, with the extras in the header data (a copy of 12 product lines: Plan puts the header fields per kind in graph_model)
        pins = {}
        for key, table, records in zip(("nodes", "edges"), graph_model.MEMBER_TABLES[kind], (nodes, edges)):
            pins[key] = []
            for record in records:
                latest = self._latest(table, record["id"])
                same = latest is not None and latest["doc"] == record
                pins[key].append({"id": record["id"], "version": latest["version"] if same else self.tables.put(table, record["id"], record, self.author)["version"]})
        data = {"kind": kind, **pins, **{key: graph[key] for key in graph_model.HEADER}, **(extras(graph) if kind == "context" else {})}
        head = self._latest("graphs", graph["id"])
        if head is not None and head["doc"]["data"] == data:
            return graph_model.SaveResult(True, head["version"], [])
        return graph_model.SaveResult(True, self.tables.put("graphs", graph["id"], {"id": graph["id"], "data": data}, self.author)["version"], [])

    def read_graph(self, graph_id, version=None):
        graph = super().read_graph(graph_id, version)
        if not self.real or graph.get("kind") != "context":
            return graph
        data = self.tables.get("graphs", graph_id, version)["doc"]["data"]
        return {**graph, **extras(data)}
