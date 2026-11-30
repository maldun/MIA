"""Graphs and data for the checks of G-V4.CONTEXT (test requirements TR-CONTEXT-001 to TR-CONTEXT-003; IF-301 v6, A-225).

- lookup(), other(), CATEGORIES, RELATIONS: the graphs `ctx.lookup` and `ctx.other`, copied word for word from
  `proto_checks/cp26_check_fixtures.py` of `prototype/g-v4` at commit 079eb7e9 (round 06, validated by the owner, D-645; TR-CONTEXT-002).
  The block between the two FIXTURE lines below is that file without its docstring; a change of it is a change of this protected helper.
- TEXT, CONTEXT_RULES: the eight rules of the context kind in the order of REQ-GTB-035, each with its fixed sentence from IF-301 v6.
- golden37_header(), golden37_graph(), golden39_graph(): the golden examples 37 and 39 of IF-301 v6, written out.
- WORKFLOW_FIELD_LISTS: the field lists of the three types of the fixed list, from the table "The fixed list of types" of IF-301 v6 (TC-GTB-062).
- CP26_SAMPLES, GOLDEN_STEPS: the 20 samples of CP26 (same commit) and the workflow steps of the IF-301 golden examples 5, 7, 16, 33, 42.
- generated_steps(): the 1,500 generated steps of TR-CONTEXT-003 (seeds 1 to 500 per workflow type); V5_TYPE_SCHEMAS: TYPE_SCHEMAS of IF-301 v5
  as installed before any schema change, so the recorded counts can be re-counted at any time (answer_counts()).
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)

# ---------------------------------------------------------------- FIXTURE: cp26_check_fixtures.py at 079eb7e9, word for word
import copy

CATEGORIES = [
    {"id": "claim", "name": "claim", "fields": [{"name": "text", "label": "the claim", "input": "text", "required": True},
                                                {"name": "confidence", "label": "how sure (0 to 1)", "input": "number", "above": 0}]},
    {"id": "source", "name": "source", "fields": [{"name": "ref", "label": "where it is", "input": "text", "required": True},
                                                  {"name": "medium", "label": "medium", "input": "choice", "options": ["book", "web", "note"], "required": True}]},
    {"id": "topic", "name": "topic", "fields": [{"name": "title", "label": "title", "input": "text", "required": True}]},
]
RELATIONS = [{"name": "supports", "from": ["source"], "to": ["claim"]},
             {"name": "about", "from": ["claim"], "to": ["topic"]}]


def lookup(gid="ctx.lookup"):
    """the context graph of the lookup skill in small: two claims, a source, a topic; every item with its source note"""
    return {"id": gid, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "what the lookup skill reads",
            "categories": copy.deepcopy(CATEGORIES), "relations": copy.deepcopy(RELATIONS), "budget": 800,
            "nodes": [{"id": "c.boil", "data": {"type": "claim", "text": "water boils at 100 C at sea level", "confidence": 0.9, "source": "owner, 2026-11-28"}},
                      {"id": "c.freeze", "data": {"type": "claim", "text": "water freezes at 0 C", "source": "owner, 2026-11-28"}},
                      {"id": "s.book", "data": {"type": "source", "ref": "Physics for all, p. 12", "medium": "book", "source": "owner's shelf"}},
                      {"id": "t.water", "data": {"type": "topic", "title": "water", "source": "owner"}}],
            "edges": [{"id": "e1", "from": "s.book", "to": "c.boil", "data": {"relation": "supports", "source": "owner"}},
                      {"id": "e2", "from": "c.boil", "to": "t.water", "data": {"relation": "about", "source": "owner"}},
                      {"id": "e3", "from": "c.freeze", "to": "t.water", "data": {"relation": "about", "source": "owner"}}]}


def other(gid="ctx.other"):
    """a second context graph with its own categories: one shared definition (topic), one of its own (person), one relation"""
    return {"id": gid, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "a second graph to copy from",
            "categories": [copy.deepcopy(CATEGORIES[2]),
                           {"id": "person", "name": "person", "fields": [{"name": "name", "label": "name", "input": "text", "required": True}]}],
            "relations": [{"name": "knows_about", "from": ["person"], "to": ["topic"]}],
            "nodes": [{"id": "p.ada", "data": {"type": "person", "name": "Ada", "source": "owner"}},
                      {"id": "t.math", "data": {"type": "topic", "title": "mathematics", "source": "owner"}}],
            "edges": [{"id": "e1", "from": "p.ada", "to": "t.math", "data": {"relation": "knows_about", "source": "owner"}}]}


# ---------------------------------------------------------------- FIXTURE end


# The eight rules of the context kind (REQ-GTB-035) and their sentences (IF-301 v6, "Rules of the stored form"; rules 1, 3, 4 as in v4).
CONTEXT_RULES = ["header", "step_identity", "connection_endpoints", "duplicate_connection", "category", "budget", "source_note", "relation"]
TEXT = {
    "header": "the graph's categories or relations are not well formed",
    "step_identity": "a step has an empty name or a name used twice",
    "connection_endpoints": "a connection leads to or from a step that does not exist",
    "duplicate_connection": "the same connection is there twice",
    "category": "a step's category is not one of the graph's categories, or its fields do not match the category",
    "budget": "the graph's budget is not a positive number",
    "source_note": "a step or connection has no source note",
    "relation": "a connection's relation is not one of the graph's relations, or it joins categories the relation does not allow",
}


def item(rule, parts):
    """one item of a rule report, with its fixed sentence"""
    return {"rule": rule, "parts": list(parts), "text": TEXT[rule]}


def golden37_header():
    """the `data` of the header record of golden 37 (IF-301 v6): one category `topic`, one relation `about`, budget 2000"""
    return {"kind": "context", "nodes": [], "edges": [], "description": "", "context_graph_id": "", "testbench_id": "",
            "categories": [{"id": "topic", "fields": [{"name": "title", "input": "text", "required": True}]}],
            "relations": [{"name": "about", "from": ["topic"], "to": ["topic"]}], "budget": 2000}


def golden37_graph(nodes, edges):
    """a context graph in stored form with the header fields of golden 37 at the top (as read_graph gives them), and these steps and connections"""
    header = golden37_header()
    del header["nodes"], header["edges"]
    return dict({"id": "ctx.a"}, **header, nodes=nodes, edges=edges)


def golden39_graph():
    """golden 39 (IF-301 v6): steps t1 (topic, with title and source note) and c1 (unknown category claim, empty source note), connection e1 t1 -> t1"""
    return golden37_graph([{"id": "t1", "data": {"type": "topic", "title": "water", "source": "book p. 3"}},
                           {"id": "c1", "data": {"type": "claim", "source": ""}}],
                          [{"id": "e1", "from": "t1", "to": "t1", "data": {"relation": "about", "source": "own note"}}])


# The fixed list of types as field lists (IF-301 v6, "The fixed list of types" and "The field language"): (type ID, fields, need_one_of), all closed.
WORKFLOW_FIELD_LISTS = [
    ("data", [{"name": "value", "input": "json"},
              {"name": "parameters", "input": "json", "object": True}], None),
    ("transform", [{"name": "toolbox_id", "input": "text", "required": True}], None),
    ("master", [{"name": "toolbox_id", "input": "text", "required": True},
                {"name": "stop.max_repetitions", "input": "number", "whole": True, "above": 0},
                {"name": "stop.max_seconds", "input": "number", "above": 0},
                {"name": "task", "input": "json", "object": True}],
     [{"fields": ["stop.max_repetitions", "stop.max_seconds"]}]),
]

# The 20 samples of CP26 (proto_checks/cp26_check.py at 079eb7e9, SAMPLES), word for word.
CP26_SAMPLES = [
    {"type": "data"}, {"type": "data", "value": [1, "x"]}, {"type": "data", "parameters": {"a": 1}}, {"type": "data", "parameters": 3}, {"type": "data", "extra": 1},
    {"type": "transform", "toolbox_id": "t"}, {"type": "transform"}, {"type": "transform", "toolbox_id": ""}, {"type": "transform", "toolbox_id": 5},
    {"type": "transform", "toolbox_id": "t", "x": 1},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1}}, {"type": "master", "toolbox_id": "c", "stop": {}}, {"type": "master", "toolbox_id": "c"},
    {"type": "master", "toolbox_id": "c", "stop": {"max_seconds": 0.5}}, {"type": "master", "toolbox_id": "c", "stop": {"max_seconds": 0}},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 0}}, {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1.5}},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1}, "task": {"goal": "x"}},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1, "other": 2}}, {"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}},
]

# The workflow steps of the IF-301 golden examples 5, 7, 16, 33 and 42 (the data of each node record).
GOLDEN_STEPS = [
    {"type": "transform", "toolbox_id": "x"},             # 5, 33
    {"type": "transform"},                                # 7: a required key missing
    {"type": "data", "foo": 1},                           # 16: an extra field
    {"type": "data", "id": "d1"},                         # 16: a key `id` inside data
    {"type": "data"},                                     # 16 without the extra field, 33
    {"type": "transform", "toolbox_id": "t"},             # 36
    {"type": "transform", "toolbox_id": ""},              # 42: the empty tool
]

# TYPE_SCHEMAS of IF-301 v5 (graph_tables.py at the merge 2d7e7503 of goal/v4 into goal/v4.context), before any schema change of A-225.
_V5_STOP = {"type": "object",
            "properties": {"max_repetitions": {"type": "integer", "minimum": 1}, "max_seconds": {"type": "number", "exclusiveMinimum": 0}},
            "anyOf": [{"required": ["max_repetitions"]}, {"required": ["max_seconds"]}]}
V5_TYPE_SCHEMAS = {
    "data": {"type": "object", "properties": {"type": {"const": "data"}, "value": {}, "parameters": {"type": "object"}}, "required": ["type"], "additionalProperties": False},
    "master": {"type": "object", "properties": {"type": {"const": "master"}, "toolbox_id": {"type": "string"}, "stop": _V5_STOP, "task": {"type": "object"}},
               "required": ["type", "toolbox_id", "stop"], "additionalProperties": False},
    "transform": {"type": "object", "properties": {"type": {"const": "transform"}, "toolbox_id": {"type": "string"}}, "required": ["type", "toolbox_id"], "additionalProperties": False},
}

# TR-CONTEXT-003: per field a valid value, an empty one ("" for text and number fields, {} for JSON fields) and one of the wrong JSON kind.
_VALID = {"value": [1, "x"], "parameters": {"a": 1}, "toolbox_id": "tool", "stop.max_repetitions": 3, "stop.max_seconds": 2.5, "task": {"goal": "x"}}
_EMPTY = {"value": {}, "parameters": {}, "toolbox_id": "", "stop.max_repetitions": "", "stop.max_seconds": "", "task": {}}
_WRONG = {"value": "x", "parameters": [], "toolbox_id": 5, "stop.max_repetitions": "3", "stop.max_seconds": "2", "task": []}
_BOUNDARY = (0, 1, -1, 0.5)
_CHOICES = ("present", "absent", "empty", "wrong", "boundary")


def generated_steps():
    """[(seed, data)]: 500 steps per workflow type, made with random.Random(seed) for the seeds 1 to 500 (TR-CONTEXT-003). Each field of the type's
    field list is present, absent, empty, of the wrong JSON kind or a boundary number; the steps of the seeds 10, 20, ... carry the extra field `extra`.
    A dotted field (stop.max_seconds) is placed inside its object, which is there as soon as one of its fields is not absent."""
    steps = []
    for type_id, fields, _ in WORKFLOW_FIELD_LISTS:
        for seed in range(1, 501):
            rng = random.Random(seed)
            data = {"type": type_id}
            for field in fields:
                name = field["name"]
                choice = rng.choice(_CHOICES)
                if choice == "absent":
                    continue
                value = {"present": _VALID, "empty": _EMPTY, "wrong": _WRONG}.get(choice, {}).get(name)
                if choice == "boundary":
                    value = rng.choice(_BOUNDARY)
                if "." in name:
                    parent, leaf = name.split(".", 1)
                    data.setdefault(parent, {})[leaf] = value
                else:
                    data[name] = value
            if seed % 10 == 0:
                data["extra"] = 1
            steps.append((seed, data))
    return steps


def answer_of(check_record, data, schemas=None):
    """`accepted`, or `<rule> <detail>` of check_record for the node record of `data` (with `schemas` as the categories when given)"""
    refused = check_record("graph_nodes", {"id": "g/n", "data": data}, categories=schemas)
    return "accepted" if refused is None else "%s %s" % (refused["rule"], refused["detail"])


def answer_counts(check_record, steps, schemas=None):
    """{type ID: {answer: count}} of the steps"""
    counts = {}
    for _, data in steps:
        per_type = counts.setdefault(data["type"], {})
        answer = answer_of(check_record, data, schemas)
        per_type[answer] = per_type.get(answer, 0) + 1
    return counts


def files_model(test):
    """GraphModel on the real Storage layer over a files store in a new temporary folder, removed after the test (TR-CONTEXT-004)"""
    sys.path.insert(0, REPO)
    import graph_model
    import storage
    from core_stores import fresh_backend
    store = storage.Storage(fresh_backend("files", test))
    return store, graph_model.GraphModel(store, author="owner")
