"""
Characterization of storage, storage_files, storage_postgres and core_tables (G-V4.KOKORO.FOLDER T-14 step 2, REQ-KOK-046 to 049).
The gate cleanup restructured the four modules (nesting, cognitive complexity, annotations, constants); the behaviour must stay byte for byte, the
messages and codes of StorageError included (they are an interface, IF-102). Every function runs over a fixed corpus here and its result is compared
with a digest taken from the code before the cleanup. A digest that differs names the function whose output changed. No network, no database: the
PostgreSQL backend runs against a scripted connection. No model.
Run with the MIA virtualenv: python tests/test_storage_characterization.py            (print the digests: ... --print)
"""
import hashlib
import json
import logging
import os
import re
import shutil
import sys
import tempfile
import threading
import unittest
from collections.abc import Mapping
from contextlib import contextmanager
from types import SimpleNamespace
from unittest import mock

import psycopg

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from mia_kokoro import core_tables, storage, storage_files, storage_postgres    # noqa: E402


def plain(value):
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=repr)
    return repr(value)


def outcome(call):
    """what a call returns, or what it raises: type, text and the fields of a StorageError"""
    try:
        return ["ok", call()]
    except storage.StorageError as error:
        return ["StorageError", str(error), error.code, error.rule, error.detail]
    except Exception as error:
        return [type(error).__name__, str(error)]


def nested(levels, leaf=0, kind=list):
    value = leaf
    for _ in range(levels):
        value = [value] if kind is list else {"k": value}
    return value


def W(v=None, **extra):
    """a valid document of the table workflows"""
    return dict({"nodes": [], "edges": [], "v": v}, **extra)


def cyclic_list():
    out = []
    out.append(out)
    return out


def cyclic_dict():
    out = {}
    out["me"] = {"again": [out]}
    return out


def shared(width, times):
    """one list of `width` numbers named `times` times: the size counts every path"""
    block = list(range(width))
    return [block] * times


def unstorable_corpus():
    big_dict = {str(i): i for i in range(50)}
    values = {
        "none": None, "int": 7, "text": "abc", "nul": "a\x00b", "float": 1.5, "nan": float("nan"), "inf": float("inf"), "-inf": -float("inf"),
        "bool": True, "empty_list": [], "empty_dict": {}, "tuple": (1, 2, (3,)), "dict": {"a": [1, {"b": 2}]},
        "nul_in_list": [1, ["x\x00"]], "nul_in_key": {"a\x00": 1}, "nan_in_dict": {"a": {"b": [float("nan")]}},
        "nan_and_nul": ["x\x00", float("nan")], "nul_and_nan": [float("nan"), "x\x00"],
        "cyclic_list": cyclic_list(), "cyclic_dict": cyclic_dict(), "cyclic_and_nul": ["x\x00", cyclic_list()],
        "depth_199": nested(199), "depth_200": nested(200), "depth_201": nested(201), "depth_900": nested(900),
        "dict_depth_200": nested(199, kind=dict), "dict_depth_201": nested(200, kind=dict),
        "big_dict": big_dict, "values_99999": list(range(99999)), "values_100000": list(range(100000)), "values_100001": list(range(100001)),
        "shared_small": shared(10, 10), "shared_exact": shared(99, 1010), "shared_over": shared(1000, 1000), "shared_deep": [nested(50)] * 40 + [nested(150)],
        "dict_keys_not_counted": {str(i): 1 for i in range(100000)}, "dict_keys_over": {str(i): 1 for i in range(100001)},
        "same_twice": (lambda x: [x, x, {"x": x}])([1, [2]]),
        "container_of_scalars_shared": (lambda x: {"a": x, "b": x})({"n": 1}),
    }
    out = {}
    for name, value in values.items():
        for depth in (True, False):
            for size in (True, False):
                out["%s:%s:%s" % (name, depth, size)] = outcome(lambda: storage._unstorable(value, depth, size))
        out["refuse:" + name] = outcome(lambda: storage.refuse_unstorable(value))
    out["refuse:several"] = outcome(lambda: storage.refuse_unstorable("a", "b\x00", float("nan")))
    out["refuse:several_ok"] = outcome(lambda: storage.refuse_unstorable("a", 1, [2]))
    out["refuse:none"] = outcome(lambda: storage.refuse_unstorable())
    out["refuse:flags"] = outcome(lambda: storage.refuse_unstorable(nested(300), check_depth=False))
    out["refuse:flags_size"] = outcome(lambda: storage.refuse_unstorable(list(range(100001)), check_size=False))
    return out


def names_corpus():
    out = {}
    for record_id, author in (("r", "a"), (3, "a"), (None, "a"), ("r\x00", "a"), ("r", "a\x00"), ("r", float("nan")), ("r", None), ("", ""), (b"x", "a"), ("é/ü", "ä")):
        out["%r/%r" % (record_id, author)] = outcome(lambda: storage.check_names(record_id, author))
    return out


def core_docs():
    """documents of every core table: a valid one, the variants each rule refuses, and non-mappings"""
    ok = {
        "runs": {"workflow": "w", "workflow_version": 1, "model_pin": "m", "benchmark_version": 1},
        "source_trust": {"x": 1},
        "workflow_meta": {"status": "draft"},
        "reports": {"task": "t", "skill": "s", "skill_version": 1, "question": "q", "account": "a", "model_pin": "m", "report": "r"},
        "skill_runs": {"run": "r", "skill": "s", "skill_version": 1, "account": "a", "started": "t", "state": "x"},
        "transform_meta": {"trust": "trusted", "lifecycle": "draft"},
        "transforms": {"id": "t", "version": 1},
        "current_versions": {"version": 3},
        "snapshots": {"name": "n", "time": "t", "author": "a", "items": [], "pins": {}},
        "arrangements": {"graph": "g", "positions": {"s": {"x": 1, "y": 2}}},
        "graph_changes": {"graph": "g", "version": 2, "from_version": 1, "kind": "editor", "entries": []},
    }
    docs = {}
    for table, doc in ok.items():
        docs[table + ":ok"] = (table, doc)
        for bad in (None, [], "text", 3, [doc]):
            docs["%s:%s" % (table, type(bad).__name__)] = (table, bad)
        for field in core_tables.REQUIRED.get(table, ()):
            docs["%s:without_%s" % (table, field)] = (table, {k: v for k, v in doc.items() if k != field})
        docs[table + ":extra"] = (table, dict(doc, extra=[1, 2]))
    variants = {
        "workflow_meta": {"status": ["draft", "tested", "trusted", "retired", "other", None, 1, ["draft"]]},
        "transform_meta": {"trust": ["untrusted", "trusted", "x", None, ["trusted"]], "lifecycle": ["draft", "tested", "retired", "trusted", None, {}]},
        "transforms": {"id": ["", "a", 1, None], "version": [0, 1, 2, True, 1.0, "1", -1, None]},
        "current_versions": {"version": [0, 1, 2, True, 1.0, "1", None]},
        "snapshots": {"name": ["", "a", 1], "items": [[], "x", {}, None, [1]], "pins": [{}, [], "x", None]},
        "arrangements": {"graph": ["", "g", None], "positions": [{}, [], None, {"s": {"x": 1}}, {"s": {"x": 1, "y": True}}, {"s": {"x": 1, "y": 2.0}}, {"s": {"x": 1, "y": 2, "z": 3}},
                                                                 {"s": [1, 2]}, {1: {"x": 1, "y": 2}}, {"s": {"x": 1, "y": 2}, "t": {"x": 0, "y": -5}}, {"s": {"x": 1, "y": 2}, "t": 5}]},
        "graph_changes": {"graph": ["", "g", 1], "version": [0, 1, 2, True, 1.5, None], "from_version": [-1, 0, 1, 2, True, "0", None], "kind": ["editor", "derived", "restore", "migrate", "x", None],
                          "entries": [[], "x", None, {}, [{"op": "x"}]]},
    }
    for table, fields in variants.items():
        for field, values in fields.items():
            for i, value in enumerate(values):
                docs["%s:%s:%d" % (table, field, i)] = (table, dict(ok[table], **{field: value}))
    for version in (1, 2):
        for from_version in (0, 1, 2):
            docs["graph_changes:fv:%d:%d" % (version, from_version)] = ("graph_changes", dict(ok["graph_changes"], version=version, from_version=from_version))
    entry = {"n": None, "op": "migrate", "source_table": "workflows", "source_id": "w", "source_version": 2, "source_author": "a", "source_time": "t"}
    migrate = dict(ok["graph_changes"], kind="migrate")
    docs["migrate:ok"] = ("graph_changes", dict(migrate, entries=[entry]))
    docs["migrate:ok_context"] = ("graph_changes", dict(migrate, entries=[dict(entry, source_table="context_graphs", n="anything")]))
    docs["migrate:none"] = ("graph_changes", dict(migrate, entries=[]))
    docs["migrate:two"] = ("graph_changes", dict(migrate, entries=[entry, entry]))
    docs["migrate:not_dict"] = ("graph_changes", dict(migrate, entries=["x"]))
    for field in entry:
        docs["migrate:without_" + field] = ("graph_changes", dict(migrate, entries=[{k: v for k, v in entry.items() if k != field}]))
    for field, values in {"n": [1], "op": ["x", None], "source_table": ["skills", None, ["workflows"]], "source_id": ["", 1, None], "source_version": [0, 1, True, 1.0, "1"],
                          "source_author": ["", 1], "source_time": ["", 1, None]}.items():
        for i, value in enumerate(values):
            docs["migrate:%s:%d" % (field, i)] = ("graph_changes", dict(migrate, entries=[dict(entry, **{field: value})]))
    docs["migrate:order_of_checks"] = ("graph_changes", dict(migrate, entries=[{"op": "x", "source_table": "y"}]))
    docs["migrate:entries_not_list_kind_other"] = ("graph_changes", dict(ok["graph_changes"], entries="x"))
    return docs


def core_tables_corpus():
    out = {"TABLES": core_tables.TABLES, "REQUIRED": core_tables.REQUIRED, "WORKFLOW_STATUS": core_tables.WORKFLOW_STATUS, "TRANSFORM_TRUST": core_tables.TRANSFORM_TRUST,
           "TRANSFORM_LIFECYCLE": core_tables.TRANSFORM_LIFECYCLE, "CHANGE_KINDS": core_tables.CHANGE_KINDS, "MIGRATE_SOURCES": core_tables.MIGRATE_SOURCES,
           "definitions": core_tables.definitions()}
    defs = core_tables.definitions()
    defs["runs"]["versioned"] = "changed"
    out["definitions_are_copies"] = [core_tables.definitions()["runs"], defs["runs"]]
    for name, (table, doc) in core_docs().items():
        out["validate:" + name] = outcome(lambda: core_tables.validate(table, doc))
    for table in ("nothing", "", None, "workflows", "graph_nodes"):
        out["validate:table:%r" % (table,)] = outcome(lambda: core_tables.validate(table, {}))
    numbers = (0, 1, 2, -1, True, False, 1.0, 0.0, "1", None, [1], 10 ** 30)
    for value in numbers:
        for least in (0, 1, 2):
            out["whole:%r:%d" % (value, least)] = outcome(lambda: core_tables._whole_number(value, least))
    places = ({"x": 1, "y": 2}, {"x": 1}, {"x": 1, "y": 2, "z": 3}, {"x": 1.0, "y": 2}, {"x": True, "y": 2}, {"x": 1, "y": None}, [], None, "xy", {"x": -5, "y": 0}, {}, {"a": 1, "b": 2})
    for i, place in enumerate(places):
        out["place:%d" % i] = outcome(lambda: core_tables._is_place(place))
    entry = {"n": 0, "op": "migrate", "source_table": "workflows", "source_id": "w", "source_version": 1, "source_author": "a", "source_time": "t"}
    for i, entries in enumerate(([entry], [], [entry, entry], ["x"], [None], [{}], [dict(entry, op="x")], [dict(entry, n=None)], (entry,), "x", None, 5)):
        out["migrate_entries:%d" % i] = outcome(lambda: core_tables._migrate_entries(entries))
    return out


# ---------------------------------------------------------------------------------------------------------------- storage

class MemBackend:
    """what a backend offers (versions, append, ids, remove) in a dict; the calls are noted"""

    def __init__(self):
        self.data, self.calls = {}, []

    def versions(self, table, record_id):
        self.calls.append(("versions", table, record_id))
        return list(self.data.get((table, record_id), []))

    def append(self, table, record_id, entry):
        self.calls.append(("append", table, record_id, entry["version"]))
        self.data.setdefault((table, record_id), []).append(entry)

    def ids(self, table):
        return [i for (t, i) in self.data if t == table]

    def remove(self, table, record_id):
        self.calls.append(("remove", table, record_id))
        self.data.pop((table, record_id), None)


class PubBackend(MemBackend):
    def __init__(self):
        super().__init__()
        self.published, self.callback = [], None

    def publish(self, event):
        self.published.append(event)

    def listen(self, callback):
        self.callback = callback


class Failing(MemBackend):
    def append(self, table, record_id, entry):
        raise RecursionError("deep")


def counter(prefix):
    state = {"n": 0}

    def tick():
        state["n"] += 1
        return "%s%d" % (prefix, state["n"])
    return tick


@contextmanager
def fixed_clock_and_id():
    ticks = counter("2026-01-01T00:00:0")
    with mock.patch.object(storage, "utc_now", lambda: ticks()), mock.patch("uuid.uuid4", lambda: SimpleNamespace(hex="origin")):
        yield


def agent_set(name="agent", namespace=None, tables=("notes",), categories=("c1", "c2")):
    def validate(table, doc):
        if not isinstance(doc, dict) or "text" not in doc:
            return {"rule": "schema", "detail": "text"}
        if doc["text"] == "deep":
            raise RecursionError("too deep")
        return None
    return storage.TableSet(name, {t: {"versioned": True, "deletable": t == "notes"} for t in tables}, validate, categories, namespace)


def graph_records():
    n1, n2 = {"id": "wf1/n1", "data": {"type": "transform", "toolbox_id": "t"}}, {"id": "wf1/n2", "data": {"type": "data"}}
    e1 = {"id": "wf1/e1", "from": "wf1/n1", "to": "wf1/n2", "data": {}}
    wf = {"id": "wf1", "data": {"kind": "workflow", "context_graph_id": "ctx", "testbench_id": "", "description": "d",
                                "nodes": [{"id": "wf1/n1", "version": 1}, {"id": "wf1/n2", "version": 1}], "edges": [{"id": "wf1/e1", "version": 1}]}}
    return n1, n2, e1, wf


def storage_basics():
    out = {}
    out["error:code"] = outcome(lambda: (_ for _ in ()).throw(storage.StorageError("not_found")))
    for args in (("invalid", "schema", "x"), ("invalid", "", None), ("conflict", None, {"current": 2}), ("unknown_table", None, "t"), ("a",), ("b", 0), ("c", "r", [1])):
        out["error:%r" % (args,)] = outcome(lambda: (_ for _ in ()).throw(storage.StorageError(*args)))
    out["error:is_exception"] = issubclass(storage.StorageError, Exception)
    out["utc_now"] = bool(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", storage.utc_now()))
    with mock.patch("time.gmtime", lambda: (2026, 12, 21, 7, 8, 9, 0, 355, 0)):
        out["utc_now:fixed"] = storage.utc_now()
    ts = agent_set()
    out["tableset"] = [ts.name, ts.definitions, ts.categories, ts.namespace, ts.key("notes"), ts.validate("t", {}), ts.validate("t", {"text": "x"})]
    for ns in (None, "", "other"):
        t = agent_set(namespace=ns)
        out["tableset:ns:%r" % (ns,)] = [t.namespace, t.key("notes")]
    d = {"a": {"versioned": True, "deletable": False}}
    plain_set = storage.TableSet("n", d)
    d["a"]["deletable"] = True
    out["tableset:copied"] = [plain_set.definitions, plain_set.categories, plain_set.validate("a", 1)]
    out["tableset:list_categories"] = storage.TableSet("n", {}, categories=["x", "y"]).categories
    out["table_definitions:core"] = sorted(storage.table_definitions())
    out["table_definitions:set"] = storage.table_definitions([agent_set()])
    out["table_definitions:two"] = storage.table_definitions([agent_set("a", tables=("x",)), agent_set("b", tables=("y",))])
    out["table_definitions:clash_sets"] = outcome(lambda: storage.table_definitions([agent_set("a", tables=("x", "z")), agent_set("b", tables=("z", "x", "w"))]))
    out["table_definitions:clash_core"] = outcome(lambda: storage.table_definitions([agent_set("a", tables=("runs", "graphs"))]))
    out["table_definitions:core_equal"] = storage.table_definitions() == dict(storage.table_definitions([]))
    return out


def validate_corpus():
    out = {}
    n1, n2, e1, wf = graph_records()
    sets = [agent_set()]
    cases = {
        "workflow_ok": ("workflows", W(1)), "workflow_bad": ("workflows", {"any": 1}), "workflow_deep": ("workflows", W(note=nested(199))), "workflow_deep_ok": ("workflows", W(note=nested(198))),
        "workflow_cyclic": ("workflows", W(note=cyclic_dict())), "workflow_nul": ("workflows", W(note="a\x00")),
        "workflow_large": ("workflows", W(note=list(range(100001)))), "context_ok": ("context_graphs", W()),
        "core_ok": ("runs", {"workflow": "w", "workflow_version": 1, "model_pin": "m", "benchmark_version": 1}), "core_bad": ("runs", {}), "core_deep": ("runs", nested(250)),
        "core_not_dict": ("runs", [1]), "node_ok": ("graph_nodes", n1), "node_bad": ("graph_nodes", {"id": "x", "data": {"type": "x.unknown"}}), "node_deep": ("graph_nodes", {"id": "g/n", "data": {"type": "data", "value": nested(300)}}),
        "node_large": ("graph_nodes", {"id": "g/n", "data": {"type": "data", "value": list(range(100001))}}),
        "node_nul": ("graph_nodes", {"id": "g/n", "data": {"type": "data", "value": "a\x00"}}), "edge_ok": ("graph_edges", e1), "edge_bad": ("graph_edges", dict(e1, data="x")), "header_ok": ("graphs", wf),
        "skill_ok": ("skills", {"id": "lookup", "data": {"command": "/lookup", "workflow_graph_id": "wf1", "context_graph_id": "ctx"}}), "skill_bad": ("skills", {"id": "l", "data": {}}),
        "agent_ok": ("notes", {"text": "x"}), "agent_bad": ("notes", {}), "agent_deep_recursion": ("notes", {"text": "deep"}), "agent_not_a_dict": ("notes", 3),
        "nobody": ("nothing", {}), "nobody_none": (None, {}), "unknown_in_sets": ("nope", {"text": "x"}),
    }
    for name, (table, doc) in cases.items():
        out["validate:" + name] = outcome(lambda: storage.validate(table, doc, sets))
        out["validate_nosets:" + name] = outcome(lambda: storage.validate(table, doc))
    return out


def run_storage(make_backend, sets=(), prefix=""):
    """a long run on one Storage: every method, every error code; the result is the list of what each step gave"""
    out = {}
    with fixed_clock_and_id():
        backend = make_backend()
        store = storage.Storage(backend, tables=list(sets))
        heard = []
        out["tables"] = sorted(store.tables)
        out["categories"] = store.categories()
        out["check:unknown"] = outcome(lambda: store.put("nope", "r", {}, "a"))
        out["check:unknown_get"] = outcome(lambda: store.get("nope", "r"))
        out["check:unknown_history"] = outcome(lambda: store.history("nope", "r"))
        out["check:unknown_ids"] = outcome(lambda: store.ids("nope"))
        out["check:unknown_delete"] = outcome(lambda: store.delete("nope", "r", "a"))
        out["check:unknown_subscribe"] = outcome(lambda: store.subscribe("nope", print))
        out["put:id_not_text"] = outcome(lambda: store.put("workflows", 5, W(), "a"))
        out["put:nul_author"] = outcome(lambda: store.put("workflows", "r", W(), "a\x00"))
        out["put:nan"] = outcome(lambda: store.put("workflows", "r", W(float("nan")), "a"))
        out["put:invalid_core"] = outcome(lambda: store.put("runs", "r", {}, "a"))
        out["put:not_found_get"] = outcome(lambda: store.get("workflows", "r"))
        out["put:not_found_history"] = outcome(lambda: store.history("workflows", "r"))
        out["subscribe"] = None
        unsub = store.subscribe("workflows", heard.append)
        store.subscribe("workflows", lambda event: 1 / 0)
        store.subscribe("workflows", heard.append)
        out["put:1"] = outcome(lambda: store.put("workflows", "r", W(1), "anna"))
        out["put:2"] = outcome(lambda: store.put("workflows", "r", W(2), "ben", expected_version=1))
        out["put:conflict"] = outcome(lambda: store.put("workflows", "r", W(3), "ben", expected_version=1))
        out["put:conflict_zero"] = outcome(lambda: store.put("workflows", "r", W(3), "ben", expected_version=0))
        out["put:expected_new"] = outcome(lambda: store.put("workflows", "new", W(1), "ben", expected_version=0))
        out["put:conflict_new"] = outcome(lambda: store.put("workflows", "new2", W(1), "ben", expected_version=4))
        out["put:no_number_taken"] = outcome(lambda: store.put("workflows", "r", W(3), "cy"))
        unsub()
        unsub()
        out["put:after_unsub"] = outcome(lambda: store.put("workflows", "r", W(4), "cy"))
        out["get:latest"] = outcome(lambda: store.get("workflows", "r"))
        for version in (1, 2, 3, 4, 5, 0, -1, True):
            out["get:v%r" % (version,)] = outcome(lambda: store.get("workflows", "r", version=version))
        got = store.get("workflows", "r")
        got["doc"]["v"] = "changed"
        out["get:is_a_copy"] = store.get("workflows", "r")["doc"]
        out["history"] = outcome(lambda: store.history("workflows", "r"))
        out["ids"] = outcome(lambda: store.ids("workflows"))
        out["ids:empty"] = outcome(lambda: store.ids("context_graphs"))
        out["delete:immutable"] = outcome(lambda: store.delete("workflows", "r", "a"))
        out["put:skill_run"] = outcome(lambda: store.put("skill_runs", "run1", {"run": "r", "skill": "s", "skill_version": 1, "account": "a", "started": "t", "state": "x"}, "a"))
        sunsub = store.subscribe("skill_runs", heard.append)
        out["delete:not_found"] = outcome(lambda: store.delete("skill_runs", "none", "a"))
        out["delete:ok"] = outcome(lambda: store.delete("skill_runs", "run1", "ben"))
        out["delete:again"] = outcome(lambda: store.delete("skill_runs", "run1", "ben"))
        sunsub()
        n1, n2, e1, wf = graph_records()
        out["graph:edge_without_nodes"] = outcome(lambda: store.put("graph_edges", "wf1/e1", e1, "a"))
        out["graph:header_without_members"] = outcome(lambda: store.put("graphs", "wf1", wf, "a"))
        out["graph:n1"] = outcome(lambda: store.put("graph_nodes", "wf1/n1", n1, "a"))
        out["graph:n2"] = outcome(lambda: store.put("graph_nodes", "wf1/n2", n2, "a"))
        out["graph:edge_unknown_end"] = outcome(lambda: store.put("graph_edges", "wf1/e1", dict(e1, to="wf1/n9"), "a"))
        out["graph:e1"] = outcome(lambda: store.put("graph_edges", "wf1/e1", e1, "a"))
        out["graph:header_version_5"] = outcome(lambda: store.put("graphs", "wf1", dict(wf, data=dict(wf["data"], nodes=[{"id": "wf1/n1", "version": 5}, {"id": "wf1/n2", "version": 1}])), "a"))
        out["graph:header_twice"] = outcome(lambda: store.put("graphs", "wf1", dict(wf, data=dict(wf["data"], nodes=[{"id": "wf1/n1", "version": 1}, {"id": "wf1/n1", "version": 1}])), "a"))
        out["graph:header"] = outcome(lambda: store.put("graphs", "wf1", wf, "a"))
        out["graph:n1_edit"] = outcome(lambda: store.put("graph_nodes", "wf1/n1", dict(n1, data={"type": "transform", "toolbox_id": "t2"}), "b"))
        out["graph:history"] = outcome(lambda: store.history("graph_nodes", "wf1/n1"))
        out["graph:delete"] = outcome(lambda: store.delete("graphs", "wf1", "a"))
        out["graph:malformed_edge"] = outcome(lambda: store.put("graph_edges", "x", {"id": "x"}, "a"))
        out["graph:malformed_header"] = outcome(lambda: store.put("graphs", "x", {"id": "x", "data": []}, "a"))
        ctx_node = {"id": "c/n1", "data": {"type": "data"}}
        out["context:edge_unknown"] = outcome(lambda: store.put("context_edges", "c/e1", {"id": "c/e1", "from": "c/n1", "to": "c/n2", "data": {}}, "a"))
        out["context:node"] = outcome(lambda: store.put("context_nodes", "c/n1", ctx_node, "a"))
        out["context:node2"] = outcome(lambda: store.put("context_nodes", "c/n2", {"id": "c/n2", "data": {"type": "data"}}, "a"))
        out["context:edge"] = outcome(lambda: store.put("context_edges", "c/e1", {"id": "c/e1", "from": "c/n1", "to": "c/n2", "data": {}}, "a"))
        out["context:header"] = outcome(lambda: store.put("graphs", "ctx", {"id": "ctx", "data": {"kind": "context", "nodes": [{"id": "c/n1", "version": 1}, {"id": "c/n2", "version": 1}], "edges": [{"id": "c/e1", "version": 1}]}}, "a"))
        out["deep:workflows"] = outcome(lambda: store.put("workflows", "deep", W(note=nested(199)), "a"))
        out["deep:ok_200"] = outcome(lambda: store.put("workflows", "deep200", W(note=nested(198)), "a"))
        out["deep:cyclic"] = outcome(lambda: store.put("workflows", "cy", W(note=cyclic_list()), "a"))
        out["deep:graph_nodes"] = outcome(lambda: store.put("graph_nodes", "g/n", {"id": "g/n", "data": {"type": "data", "value": nested(300)}}, "a"))
        for table_set in sets:
            for table in table_set.definitions:
                out["agent:put:" + table] = outcome(lambda: store.put(table, "a1", {"text": "hello"}, "a"))
                out["agent:put_bad:" + table] = outcome(lambda: store.put(table, "a1", {}, "a"))
                out["agent:put_deep:" + table] = outcome(lambda: store.put(table, "a1", {"text": "deep"}, "a"))
                out["agent:get:" + table] = outcome(lambda: store.get(table, "a1"))
                out["agent:ids:" + table] = outcome(lambda: store.ids(table))
                out["agent:history:" + table] = outcome(lambda: store.history(table, "a1"))
                out["agent:delete:" + table] = outcome(lambda: store.delete(table, "a1", "a"))
                out["agent:ids_after:" + table] = outcome(lambda: store.ids(table))
        out["heard"] = heard
        out["backend:calls"] = getattr(backend, "calls", None)
        out["backend:keys"] = sorted(repr(k) for k in getattr(backend, "data", {}))
        out["backend:published"] = getattr(backend, "published", None)
        out["backend:listening"] = getattr(backend, "callback", None) is not None
        out["internal:id"] = store._id
        store.subscribe("workflows", heard.append)
        store.subscribe("graphs", heard.append)
        out["backend:listening_after"] = getattr(backend, "callback", None) is not None
        out["_sets"] = len(store._sets)
    return out


def remote_events():
    """notices from another instance as the backend's channel delivers them"""
    sets = [agent_set(namespace="ns")]
    backend = PubBackend()
    out = {}
    with fixed_clock_and_id():
        store = storage.Storage(backend, tables=sets)
        heard = []
        store.subscribe("notes", heard.append)
        store.subscribe("workflows", heard.append)
        events = {
            "plain": {"table": "workflows", "id": "r", "version": 1, "author": "a", "origin": "other"},
            "own": {"table": "workflows", "id": "r", "version": 1, "author": "a", "origin": "origin"},
            "no_origin": {"table": "workflows", "id": "r", "version": 1, "author": "a"},
            "namespaced": {"table": "ns.notes", "id": "r", "version": 1, "author": "a", "origin": "other"},
            "namespaced_unprefixed": {"table": "notes", "id": "r", "version": 1, "author": "a", "origin": "other"},
            "wrong_namespace": {"table": "zz.notes", "id": "r", "version": 1, "author": "a", "origin": "other"},
            "unknown_table": {"table": "nothing", "id": "r", "version": 1, "author": "a", "origin": "other"},
            "delete": {"table": "ns.notes", "id": "r", "version": None, "author": "a", "origin": "other"},
            "no_table": {"id": "r", "origin": "other"},
            "table_not_text": {"table": 5, "id": "r", "origin": "other"},
            "table_list": {"table": ["x"], "id": "r", "origin": "other"},
        }
        for name, event in events.items():
            before = len(heard)
            out[name] = [outcome(lambda: store._on_remote(dict(event))), heard[before:]]
        store.put("notes", "n1", {"text": "x"}, "a")
        store.put("workflows", "w1", W(), "a")
        store.delete("notes", "n1", "a")
        out["published"] = backend.published
        out["heard_all"] = heard
    return out


def storage_corpus():
    out = {}
    out.update(("basics:" + k, v) for k, v in storage_basics().items())
    out.update(("unstorable:" + k, v) for k, v in unstorable_corpus().items())
    out.update(("names:" + k, v) for k, v in names_corpus().items())
    out.update(("validate:" + k, v) for k, v in validate_corpus().items())
    out.update(("mem:" + k, v) for k, v in run_storage(MemBackend).items())
    out.update(("mem_sets:" + k, v) for k, v in run_storage(MemBackend, [agent_set(), agent_set("other", tables=("memos",), namespace="")]).items())
    out.update(("pub_sets:" + k, v) for k, v in run_storage(PubBackend, [agent_set(namespace="ns")]).items())
    out["remote"] = remote_events()
    folder = tempfile.mkdtemp()
    try:
        out.update(("files:" + k, v) for k, v in run_storage(lambda: storage_files.FileBackend(folder), [agent_set()]).items())
    finally:
        shutil.rmtree(folder)

    def failing():
        with fixed_clock_and_id():
            store = storage.Storage(Failing())
            return [outcome(lambda: store.put("workflows", "r", W(1), "a")), store.backend.versions("workflows", "r")]
    out["append_recursion"] = failing()
    out["_agent_validator"] = [outcome(lambda: storage._agent_validator("notes", [agent_set()]).name), outcome(lambda: storage._agent_validator("x", [agent_set()])), outcome(lambda: storage._agent_validator("x", []))]
    named = {"edge": ("graph_edges", {"from": "a", "to": "b"}), "ctx_edge": ("context_edges", {"from": "a", "to": "b"}), "header": ("graphs", {"data": {"nodes": [{"id": "n"}], "edges": [{"id": "e"}, {"id": "f"}]}}),
             "node": ("graph_nodes", {"id": "x"}), "bad_edge": ("graph_edges", {"from": "a"}), "bad_header": ("graphs", {"data": {"nodes": 1}}), "bad_member": ("graphs", {"data": {"nodes": [1], "edges": []}}),
             "none": ("graphs", None), "str": ("graph_edges", "x")}
    for name, (table, doc) in named.items():
        out["named_ids:" + name] = outcome(lambda: storage._named_ids(table, doc))
    out["copy_is_graph_tables"] = storage._copy is storage.graph_tables.copy_document
    out["constants"] = [storage.MAX_DEPTH, storage.MAX_VALUES]
    return out


# ------------------------------------------------------------------------------------------------------- storage_files

def tree(root):
    found = {}
    for folder, _, names in sorted(os.walk(root)):
        for name in sorted(names):
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as handle:
                found[os.path.relpath(path, root)] = handle.read()
    return found


def entry(n, doc=None):
    return {"id": "r", "version": n, "author": "a", "time": "t%d" % n, "doc": doc if doc is not None else {"n": n}}


def files_corpus():
    out = {"FORMAT": storage_files.FORMAT, "MARKER": storage_files.MARKER}
    root = tempfile.mkdtemp()
    try:
        b = storage_files.FileBackend(root)
        out["empty"] = [b.versions("t", "r"), b.ids("t"), b.format(), tree(root)]
        b.append("t", "r", entry(1))
        out["after_first"] = tree(root)
        b.append("t", "r", entry(2, {"é": "ü\u2028", "list": [1, 2.5, None]}))
        b.append("t", "a/b c.d", entry(1))
        b.append("t", "..", entry(1))
        b.append("t2", "ä", entry(1))
        out["versions"] = [b.versions("t", "r"), b.versions("t", "a/b c.d"), b.versions("t", ".."), b.versions("t2", "ä"), b.versions("t", "none")]
        out["ids"] = [sorted(b.ids("t")), b.ids("t2"), b.ids("nothing")]
        out["tree"] = tree(root)
        out["format"] = b.format()
        b.cut("t", "r", 5)
        out["cut_above"] = b.versions("t", "r")
        b.cut("t", "r", 2)
        out["cut_equal"] = b.versions("t", "r")
        b.cut("t", "r", 1)
        out["cut_1"] = b.versions("t", "r")
        b.cut("t", "r", 0)
        out["cut_0"] = [b.versions("t", "r"), sorted(b.ids("t"))]
        b.cut("t", "none", 0)
        out["cut_none"] = sorted(b.ids("t"))
        b.remove("t", "a/b c.d")
        b.remove("t", "never")
        out["removed"] = sorted(b.ids("t"))
        b.put_file("aside/x.txt", "hello\n")
        b.put_file("aside/x.txt", "again")
        out["put_file"] = tree(root)
        out["ids_ignore_other_files"] = sorted(b.ids("aside"))
        out["close"] = b.close()
        got = []
        other = storage_files.FileBackend(root)
        b.listen(got.append)
        other.listen(lambda e: 1 / 0)
        other.listen(got.append)
        event = {"table": "t", "id": "r"}
        b.publish(event)
        out["bus"] = [got, event, b.bus is other.bus, storage_files.bus_of(root) is b.bus, storage_files.bus_of(root + "/../" + os.path.basename(root)) is b.bus]
        out["bus:other_folder"] = storage_files.bus_of(root + "-else") is b.bus
        got[0]["table"] = "changed"
        out["bus:copy"] = event
        # a failing replace leaves no temporary file
        before = tree(root)
        with mock.patch("os.fsync", side_effect=OSError("disk")):
            out["fsync_fails"] = [outcome(lambda: b.append("t", "r2", entry(1))), tree(root) == before, sorted(n for _, _, ns in os.walk(root) for n in ns if n.endswith(".tmp"))]
        with mock.patch("os.replace", side_effect=KeyboardInterrupt):
            try:
                b.append("t", "r3", entry(1))
                out["replace_interrupted"] = "no"
            except KeyboardInterrupt:
                out["replace_interrupted"] = [tree(root) == before]
    finally:
        shutil.rmtree(root)
    # the format marker
    for name, marker in {"later": '{"format": 2}', "same": '{"format": 1}', "none": "{}", "earlier": '{"format": 0}', "text": '{"format": "x"}', "null": '{"format": null}'}.items():
        folder = tempfile.mkdtemp()
        try:
            with open(os.path.join(folder, storage_files.MARKER), "w", encoding="utf-8") as handle:
                handle.write(marker)
            out["marker:" + name] = outcome(lambda: storage_files.FileBackend(folder).format())
            out["marker_tree:" + name] = tree(folder)
        finally:
            shutil.rmtree(folder)
    folder = tempfile.mkdtemp()
    try:
        with open(os.path.join(folder, storage_files.MARKER), "w", encoding="utf-8") as handle:
            handle.write("not json")
        out["marker:broken"] = outcome(lambda: storage_files.FileBackend(folder))
        os.remove(os.path.join(folder, storage_files.MARKER))
        backend = storage_files.FileBackend(folder)
        backend.cut("t", "r", 0)
        out["marker:cut_on_nothing_writes_none"] = tree(folder)
        backend.append("t", "r", entry(1))
        backend.cut("t", "r", 0)
        out["marker:written"] = [tree(folder), backend.format()]
    finally:
        shutil.rmtree(folder)
    return out


# ------------------------------------------------------------------------------------------------------ storage_postgres

class FakeCursor:
    def __init__(self, description, rows):
        self.description, self._rows = description, rows

    def fetchall(self):
        return list(self._rows)

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def __iter__(self):
        return iter(self._rows)


class FakeConnection:
    """a scripted psycopg connection: `answers` maps the start of a statement to rows (None: no result set); `fail` raises for a statement"""

    def __init__(self, log, answers=None, fail=None, notices=(), closed=False, name="conn", after=None):
        self.log, self.answers, self.fail, self.notices, self.closed, self.name = log, answers or {}, fail or {}, list(notices), closed, name
        self.after = after      # what the connection does when its notices are used up: a real one blocks until the timeout, the listener loops

    def execute(self, sql, params=None):
        self.log.append([self.name, sql, list(params) if params is not None else None])
        for start, error in self.fail.items():
            if sql.startswith(start):
                raise error
        for start, rows in self.answers.items():
            if sql.startswith(start):
                return FakeCursor(None if rows is None else ("col",), rows or [])
        return FakeCursor(None, [])

    def notifies(self, timeout=None):
        self.log.append([self.name, "notifies", timeout])
        yield from self.notices
        if self.after:
            self.after()

    def close(self):
        self.closed = True
        self.log.append([self.name, "close", None])

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def postgres_corpus():
    out = {"CHANNEL": storage_postgres.CHANNEL, "RECONNECT_S": storage_postgres.RECONNECT_S, "SCHEMA_DIR": os.path.relpath(storage_postgres.SCHEMA_DIR, REPO),
           "schema_dir_exists": os.path.isdir(storage_postgres.SCHEMA_DIR), "log": storage_postgres.log.name}
    schema = tempfile.mkdtemp()
    try:
        for name in ("002_b.sql", "001_a.sql", "readme.txt", "010_c.sql", "notes.sql.bak", "003_d.sql"):
            with open(os.path.join(schema, name), "w", encoding="utf-8") as handle:
                handle.write("-- %s" % name)
        log = []
        conns = [FakeConnection(log, {"SELECT to_regclass": [(None,)]})]
        with mock.patch.object(psycopg, "connect", lambda url, autocommit=False: (log.append(["connect", url, autocommit]), conns.pop(0))[1]):
            backend = storage_postgres.PostgresBackend("postgres://x", schema)
        out["init:fresh"] = log
        log = []
        conns = [FakeConnection(log, {"SELECT to_regclass": [("schema_version",)], "SELECT version": [(1,), (3,)]})]
        with mock.patch.object(psycopg, "connect", lambda url, autocommit=False: (log.append(["connect", url, autocommit]), conns.pop(0))[1]):
            storage_postgres.PostgresBackend("postgres://x", schema)
        out["init:partly_applied"] = log
        log = []
        conns = [FakeConnection(log, {"SELECT to_regclass": [(None,)]})]
        with mock.patch.object(psycopg, "connect", lambda url, autocommit=False: conns.pop(0)):
            out["init:bad_schema_dir"] = outcome(lambda: storage_postgres.PostgresBackend("u", os.path.join(schema, "missing")))
        out["init:bad_schema_dir"][1] = out["init:bad_schema_dir"][1].replace(schema, "<schema>")
        with open(os.path.join(schema, "x.sql"), "w", encoding="utf-8") as handle:
            handle.write("--")
        conns = [FakeConnection(log, {"SELECT to_regclass": [(None,)]})]
        with mock.patch.object(psycopg, "connect", lambda url, autocommit=False: conns.pop(0)):
            out["init:bad_file_name"] = outcome(lambda: storage_postgres.PostgresBackend("u", schema))
        os.remove(os.path.join(schema, "x.sql"))
        out["init:default_schema_dir"] = storage_postgres.PostgresBackend.__init__.__defaults__[0] == storage_postgres.SCHEMA_DIR
        # the calls
        log = []
        main = FakeConnection(log, {"SELECT version, author": [(1, "a", "t1", {"x": 1}), (2, "b", "t2", {"y": [1]})], "SELECT DISTINCT": [("r1",), ("r2",)], "SELECT pg_notify": [(None,)],
                                    "DELETE": [(1,)], "SELECT to_regclass": [(None,)]})
        with mock.patch.object(psycopg, "connect", lambda url, autocommit=False: main):
            backend = storage_postgres.PostgresBackend("postgres://x", schema)
        log.clear()
        out["versions"] = [backend.versions("t", "r"), log[:]]
        log.clear()
        out["ids"] = [backend.ids("t"), log[:]]
        log.clear()
        out["append"] = [backend.append("t", "r", {"version": 3, "author": "a", "time": "t3", "doc": {"é": "ü", "n": [1, None]}}), log[:]]
        log.clear()
        out["remove"] = [backend.remove("t", "r"), log[:]]
        log.clear()
        out["cut"] = [backend.cut("t", "r", 2), log[:]]
        log.clear()
        out["publish"] = [backend.publish({"table": "t", "id": "ä", "version": None}), log[:]]
        main.fail = {"INSERT": psycopg.errors.UniqueViolation("dup")}
        log.clear()
        out["append_conflict"] = [outcome(lambda: backend.append("t", "r", {"version": 3, "author": "a", "time": "t3", "doc": {}})), [row[1][:30] for row in log]]
        main.fail = {"INSERT": psycopg.OperationalError("down")}
        out["append_other_error"] = outcome(lambda: backend.append("t", "r", {"version": 3, "author": "a", "time": "t3", "doc": {}}))
        main.fail = {}
        # a dropped connection is opened again by the next call
        log.clear()
        main.closed = True
        fresh = FakeConnection(log, {"SELECT DISTINCT": [("z",)]}, name="fresh")
        with mock.patch.object(psycopg, "connect", lambda url, autocommit=False: (log.append(["reconnect", url, autocommit]), fresh)[1]):
            out["reconnect"] = [backend.ids("t"), log[:], backend._conn is fresh]
        # notices
        got = []
        storage_postgres.PostgresBackend._hear(got.append, '{"a": 1}')
        out["hear:ok"] = got
        for name, payload in {"bad_json": "not json", "none": None, "long": "x" * 500, "list": "[1]"}.items():
            got = []
            out["hear:" + name] = [outcome(lambda: storage_postgres.PostgresBackend._hear(got.append, payload)), got]
        failing = []
        out["hear:failing_callback"] = outcome(lambda: storage_postgres.PostgresBackend._hear(lambda e: failing.append(1 / 0), '{"a": 1}'))
        # the listener: a notice, a dropped connection, then a notice again
        log = []
        notice = lambda payload: SimpleNamespace(payload=payload)      # noqa: E731
        heard, waits = [], []
        listener = storage_postgres.PostgresBackend.__new__(storage_postgres.PostgresBackend)
        listener.url, listener._stop = "postgres://x", threading.Event()

        def dropped():
            raise psycopg.OperationalError("restart")
        scripted = [FakeConnection(log, notices=[notice('{"n": 1}'), notice("bad")], name="l1", after=dropped), psycopg.OperationalError("refused"),
                    FakeConnection(log, notices=[notice('{"n": 2}')], name="l2", after=listener._stop.set)]

        def connect(url, autocommit=False):
            log.append(["listen-connect", url, autocommit])
            if not scripted:
                listener._stop.set()
                raise psycopg.OperationalError("end")
            item = scripted.pop(0)
            if isinstance(item, Exception):
                raise item
            return item
        ready = threading.Event()
        with mock.patch.object(psycopg, "connect", connect), mock.patch.object(listener._stop, "wait", lambda seconds=None: waits.append(seconds) or False):
            listener._listen(heard.append, ready)
        out["_listen"] = [heard, waits, ready.is_set(), log]
        # the thread of listen(): once, and close() stops it
        log = []
        heard = []
        thread_backend = storage_postgres.PostgresBackend.__new__(storage_postgres.PostgresBackend)
        thread_backend.url, thread_backend._stop, thread_backend._listener, thread_backend._conn = "postgres://x", threading.Event(), None, FakeConnection(log, name="main")
        done = threading.Event()
        scripted = [FakeConnection(log, notices=[notice('{"n": 3}')], name="t1", after=lambda: (thread_backend._stop.set(), done.set()))]

        def connect_once(url, autocommit=False):
            if scripted:
                return scripted.pop(0)
            thread_backend._stop.set()
            done.set()
            raise psycopg.OperationalError("end")
        with mock.patch.object(psycopg, "connect", connect_once), mock.patch.object(thread_backend._stop, "wait", lambda seconds=None: False):
            thread_backend.listen(heard.append)
            first = thread_backend._listener
            thread_backend.listen(heard.append)
            done.wait(5)
            thread_backend.close()
        out["listen"] = [heard, first is thread_backend._listener, first.name, first.daemon, first.is_alive(), thread_backend._conn.closed, thread_backend._stop.is_set()]
        # close without a listener
        plain_backend = storage_postgres.PostgresBackend.__new__(storage_postgres.PostgresBackend)
        plain_backend._stop, plain_backend._listener, plain_backend._conn = threading.Event(), None, FakeConnection([])
        plain_backend.close()
        out["close:no_listener"] = [plain_backend._stop.is_set(), plain_backend._conn.closed]
    finally:
        shutil.rmtree(schema)
    return out


def corpus():
    out = {"core_tables:" + k: v for k, v in core_tables_corpus().items()}
    out.update(("storage:" + k, v) for k, v in storage_corpus().items())
    out.update(("storage_files:" + k, v) for k, v in files_corpus().items())
    out.update(("storage_postgres:" + k, v) for k, v in postgres_corpus().items())
    return out


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=plain, ensure_ascii=True).encode()).hexdigest()[:16]


def groups():
    """the digest per group of keys (the first three parts of a key: the module, the function or run, the case), so that a changed digest names a function"""
    found = {}
    logging.disable(logging.CRITICAL)           # the corpus makes the modules log their failures on purpose
    try:
        for name, value in corpus().items():
            found.setdefault(":".join(name.split(":")[:3]), {})[name] = value
    finally:
        logging.disable(logging.NOTSET)
    return {group: digest(values) for group, values in found.items()}


DIGESTS = {
    'core_tables:CHANGE_KINDS': '83258f0ba7880a28',
    'core_tables:MIGRATE_SOURCES': 'fb09893d97a01905',
    'core_tables:REQUIRED': '62edbbab3fbf126c',
    'core_tables:TABLES': 'a52fca51cb104115',
    'core_tables:TRANSFORM_LIFECYCLE': 'cfb94e8a54e2e287',
    'core_tables:TRANSFORM_TRUST': '0746140bdad268e8',
    'core_tables:WORKFLOW_STATUS': '9008f6577fb92631',
    'core_tables:definitions': '68b6e3cef037df5d',
    'core_tables:definitions_are_copies': 'e85ed1280783beeb',
    'core_tables:migrate_entries:0': '0f732d3e0f5f686f',
    'core_tables:migrate_entries:1': 'a0a0ada101e559f0',
    'core_tables:migrate_entries:10': 'a606b03785c87f67',
    'core_tables:migrate_entries:11': '3ef333d8ef9ba41c',
    'core_tables:migrate_entries:2': '7da60b5a034ee180',
    'core_tables:migrate_entries:3': '2e7f257b451fbbb3',
    'core_tables:migrate_entries:4': '7880b81d2d0d8a7c',
    'core_tables:migrate_entries:5': '72721b8cbf6f8893',
    'core_tables:migrate_entries:6': 'd2f85570f7c4bad5',
    'core_tables:migrate_entries:7': '8e12e6da7b970178',
    'core_tables:migrate_entries:8': '1b2d704a02924631',
    'core_tables:migrate_entries:9': '4d7909dd30e265de',
    'core_tables:place:0': '92631309c23af233',
    'core_tables:place:1': '0f552368bd241ad7',
    'core_tables:place:10': 'ce7d66fe6834893d',
    'core_tables:place:11': '0c41e6dc31811add',
    'core_tables:place:2': '7bc2c51f468bf983',
    'core_tables:place:3': 'dee6971693980365',
    'core_tables:place:4': 'f2166fc8cae7199b',
    'core_tables:place:5': '6183c540e01aac0a',
    'core_tables:place:6': '27d39020397072af',
    'core_tables:place:7': 'bd6ed6fc298b9b2d',
    'core_tables:place:8': 'af98d212953a3b09',
    'core_tables:place:9': '2e08c82c62daaa2b',
    'core_tables:validate:arrangements': 'ed5f421c2ee2d4d6',
    'core_tables:validate:current_versions': '5019983eb1b66e5d',
    'core_tables:validate:graph_changes': '6a97b17c4d16f858',
    'core_tables:validate:migrate': 'fed955c2eb5d0b90',
    'core_tables:validate:reports': '3dfc0ffbea1b60ad',
    'core_tables:validate:runs': '6b63db53483457db',
    'core_tables:validate:skill_runs': 'aaa260b88341e2af',
    'core_tables:validate:snapshots': 'e5f0cce9f954ee96',
    'core_tables:validate:source_trust': '677244fde43b6838',
    'core_tables:validate:table': '1b67ea502ee0caa5',
    'core_tables:validate:transform_meta': '8c16d9ffd3e7f109',
    'core_tables:validate:transforms': '9d662045a2ce2b54',
    'core_tables:validate:workflow_meta': 'f3c2a4f23385791e',
    "core_tables:whole:'1'": '567a342b90e263c2',
    'core_tables:whole:-1': '21b65c8ae4c55b13',
    'core_tables:whole:0': 'b982f135103ee8e5',
    'core_tables:whole:0.0': '6c239b40f9906167',
    'core_tables:whole:1': '4d41384d67810bcc',
    'core_tables:whole:1.0': '34fc6a2fbfeb2c39',
    'core_tables:whole:1000000000000000000000000000000': '40a66502b23a7d8b',
    'core_tables:whole:2': '21a53a266ad9dbdd',
    'core_tables:whole:False': 'ed9d8e01eec75d25',
    'core_tables:whole:None': 'fe1a8347fe88061e',
    'core_tables:whole:True': 'acf5efd8935d7f67',
    'core_tables:whole:[1]': '9f4055d8792018bd',
    'storage:_agent_validator': '0c3b860316ed08fa',
    'storage:append_recursion': '9f5985169d8264c5',
    'storage:basics:error': 'e3bee5a89ea94d2e',
    'storage:basics:table_definitions': '970196969c4dd661',
    'storage:basics:tableset': 'e41fbf6846acd8e8',
    'storage:basics:utc_now': '597a8f9d18ad9a11',
    'storage:constants': '50a75f5761ebcc2f',
    'storage:copy_is_graph_tables': 'fff6809471a1b0f5',
    'storage:files:_sets': '06c06dc9e5f07eac',
    'storage:files:agent': 'd901fa6932b56077',
    'storage:files:backend': '1e003d4ddfd33b53',
    'storage:files:categories': 'f7c8670522620a0a',
    'storage:files:check': '80d99bc8281a56d9',
    'storage:files:context': '9ab2e4b71e672151',
    'storage:files:deep': '31be3ffbba3ee655',
    'storage:files:delete': 'dee5a55c895d868f',
    'storage:files:get': 'f19e43de418a3702',
    'storage:files:graph': '2a4a4f1549165058',
    'storage:files:heard': '962c8ef5a85f705c',
    'storage:files:history': '138ad72901af601a',
    'storage:files:ids': '7855edf2079c7f27',
    'storage:files:internal': '952be9d85b0a71ee',
    'storage:files:put': 'fd3f1098ab18859a',
    'storage:files:subscribe': '4556a2316b01b5ea',
    'storage:files:tables': '8704bd4a9683b0a4',
    'storage:mem:_sets': 'f25ab7bdae689497',
    'storage:mem:backend': 'b37d7358bda7a835',
    'storage:mem:categories': 'f6f70813962a58e1',
    'storage:mem:check': '98a9bcf502efc082',
    'storage:mem:context': 'a3f821d7b229dbc2',
    'storage:mem:deep': 'f8c93674c3cf1f1b',
    'storage:mem:delete': '8879cd2f4d900eb3',
    'storage:mem:get': '2c2bffc31854eb24',
    'storage:mem:graph': 'ef2fca85a63ee2a8',
    'storage:mem:heard': 'b4ff43205911a33f',
    'storage:mem:history': 'f20de4540b1dc569',
    'storage:mem:ids': 'ec750805b2541201',
    'storage:mem:internal': '85d42f5e4f1958fa',
    'storage:mem:put': '286dc24ddb768b30',
    'storage:mem:subscribe': '233210fbc867b5d0',
    'storage:mem:tables': '5600090672465df1',
    'storage:mem_sets:_sets': '6b6f205036e5a9ea',
    'storage:mem_sets:agent': '821aa8cdadd741c9',
    'storage:mem_sets:backend': 'c30beccd30cf34c2',
    'storage:mem_sets:categories': 'a1f466fb24c55d4c',
    'storage:mem_sets:check': '77d4040b02371993',
    'storage:mem_sets:context': '59085391e00a0749',
    'storage:mem_sets:deep': 'c0c5198ed455aa6a',
    'storage:mem_sets:delete': '4ebaaa99ce637b2f',
    'storage:mem_sets:get': '3a2ad955986e0377',
    'storage:mem_sets:graph': 'b1ef8134d74e5b73',
    'storage:mem_sets:heard': 'a7ccbb5c96589f5d',
    'storage:mem_sets:history': 'f50ffa8c8580496f',
    'storage:mem_sets:ids': 'd294c58357a2eaf1',
    'storage:mem_sets:internal': 'd3df49fb31471365',
    'storage:mem_sets:put': '628405c3832226e2',
    'storage:mem_sets:subscribe': '08c18c14358c069b',
    'storage:mem_sets:tables': '3193a791f1a1d14f',
    'storage:named_ids:bad_edge': 'bc468dab700e1519',
    'storage:named_ids:bad_header': '1381d1c3f8b81714',
    'storage:named_ids:bad_member': '66256eb440ee64a1',
    'storage:named_ids:ctx_edge': '5ed2ad68cf4ee6e9',
    'storage:named_ids:edge': 'e7b21ffe1d298149',
    'storage:named_ids:header': 'cc782f818df2be74',
    'storage:named_ids:node': '5acd465f5850c5f6',
    'storage:named_ids:none': 'eb3dceb05536adc8',
    'storage:named_ids:str': '5a768f59d7fe9c99',
    "storage:names:''/''": 'd7af59227c0ba2e5',
    "storage:names:'r'/'a'": '82d36f4875c87e0e',
    "storage:names:'r'/'a\\x00'": '77f3f3bd4f3b8b88',
    "storage:names:'r'/None": '0dcddc17ed933d6c',
    "storage:names:'r'/nan": '27b3ed70812c5d48',
    "storage:names:'r\\x00'/'a'": '99c7f1905dc67832',
    "storage:names:'é/ü'/'ä'": 'ce01279b7d68d2e7',
    "storage:names:3/'a'": '80cf98ca63395b65',
    "storage:names:None/'a'": '4c211cfc9aaa664e',
    "storage:names:b'x'/'a'": '82eb8e98f421bc41',
    'storage:pub_sets:_sets': 'aea6855dd5ecc819',
    'storage:pub_sets:agent': '5836df0da9f76dd9',
    'storage:pub_sets:backend': '68f9650bbbf6bd18',
    'storage:pub_sets:categories': '37b43f0c1281a5f4',
    'storage:pub_sets:check': 'a7c37d252c56ebff',
    'storage:pub_sets:context': 'c0739ba5723e93cf',
    'storage:pub_sets:deep': '1ae3984422a303c5',
    'storage:pub_sets:delete': '7dfabafbf7e0aa82',
    'storage:pub_sets:get': '08cc6510499a0a3a',
    'storage:pub_sets:graph': 'b209e9d99b793c24',
    'storage:pub_sets:heard': 'd3a945da201703c9',
    'storage:pub_sets:history': 'd47fa2c38b548376',
    'storage:pub_sets:ids': '3ba51bdeacc3e009',
    'storage:pub_sets:internal': 'b51613dd427acef1',
    'storage:pub_sets:put': '3167a61e2f8184f5',
    'storage:pub_sets:subscribe': '9ac69bae8c2ed77d',
    'storage:pub_sets:tables': '9da67f934317c8f1',
    'storage:remote': 'e4b87e4fb74c8a77',
    'storage:unstorable:-inf': '615b409275d80aed',
    'storage:unstorable:big_dict': '9b53e291f6ae495a',
    'storage:unstorable:bool': 'aa6d21e0792d42b8',
    'storage:unstorable:container_of_scalars_shared': '1a75112e80c89a15',
    'storage:unstorable:cyclic_and_nul': '60d3b670f2746c7f',
    'storage:unstorable:cyclic_dict': '222713f9e0d89d93',
    'storage:unstorable:cyclic_list': '2dde4e0d51fde189',
    'storage:unstorable:depth_199': '2672b9f50f056039',
    'storage:unstorable:depth_200': '15661f643f2bc572',
    'storage:unstorable:depth_201': 'c9ff2bb904f44af4',
    'storage:unstorable:depth_900': '31230f265e898bea',
    'storage:unstorable:dict': 'bea5d4f944e28684',
    'storage:unstorable:dict_depth_200': '45418a6fa1cde91a',
    'storage:unstorable:dict_depth_201': '91e6319654bab23b',
    'storage:unstorable:dict_keys_not_counted': '18b897d3b6a24784',
    'storage:unstorable:dict_keys_over': '2fac370b85c6237f',
    'storage:unstorable:empty_dict': 'aad055c5984f8b24',
    'storage:unstorable:empty_list': 'e1015a0540486bd0',
    'storage:unstorable:float': '156384a682725960',
    'storage:unstorable:inf': '3a2ee9412ad37bcf',
    'storage:unstorable:int': 'd33d3a39e608d010',
    'storage:unstorable:nan': '38038232f5308fc2',
    'storage:unstorable:nan_and_nul': 'f042268c36e351da',
    'storage:unstorable:nan_in_dict': 'f181387cba23a296',
    'storage:unstorable:none': 'f464ee272ac9978c',
    'storage:unstorable:nul': '85f7c7fe683cbe1e',
    'storage:unstorable:nul_and_nan': 'ae3a070e4944ca56',
    'storage:unstorable:nul_in_key': 'e2f095eb0fac50f3',
    'storage:unstorable:nul_in_list': 'c40806246f0d73b9',
    'storage:unstorable:refuse': 'fcfcfadaa0ee4f8d',
    'storage:unstorable:same_twice': '03befb6d54fe0803',
    'storage:unstorable:shared_deep': 'a125b18789c8b315',
    'storage:unstorable:shared_exact': 'bcb641ce1ce543db',
    'storage:unstorable:shared_over': '12fdac6a4a5bc116',
    'storage:unstorable:shared_small': 'c665bfcefe348d0f',
    'storage:unstorable:text': 'bfcdbb8bcb0cd5ab',
    'storage:unstorable:tuple': '0cd44ab984432294',
    'storage:unstorable:values_100000': '3f3f3d134fdc9ecd',
    'storage:unstorable:values_100001': 'a87d6b3dcd60a6c3',
    'storage:unstorable:values_99999': '58a7bf9e08ddadde',
    'storage:validate:validate': 'e617a263a81f9c26',
    'storage:validate:validate_nosets': '216cf70540562cb0',
    'storage_files:FORMAT': 'dac547b52dbc2807',
    'storage_files:MARKER': '547182627d5924ff',
    'storage_files:after_first': '3eb7536c304df7fe',
    'storage_files:bus': '34df970f77f4956c',
    'storage_files:bus:copy': '47fe38684a73b723',
    'storage_files:bus:other_folder': 'e19067d931d6a079',
    'storage_files:close': 'c2e944fef635cf79',
    'storage_files:cut_0': '480147f6142f7952',
    'storage_files:cut_1': '045dbf3309eeb4f9',
    'storage_files:cut_above': '0db6f1c3f24293b8',
    'storage_files:cut_equal': '370d763998e1ea14',
    'storage_files:cut_none': 'eb08b1df4b1f0371',
    'storage_files:empty': '28671509ecbeea49',
    'storage_files:format': 'ea3babb5792e59b1',
    'storage_files:fsync_fails': 'd6cfd9a534642599',
    'storage_files:ids': 'a3fdaa0a5bea3ee0',
    'storage_files:ids_ignore_other_files': '62e6054ff768cec2',
    'storage_files:marker:broken': '6cae3b2e47d30aa9',
    'storage_files:marker:cut_on_nothing_writes_none': '73f4b77f740e4a18',
    'storage_files:marker:earlier': '38268327b241c7a2',
    'storage_files:marker:later': 'ecc0afe00ce59186',
    'storage_files:marker:none': '4cb17970f3c0a328',
    'storage_files:marker:null': '8143bd2daa41a96a',
    'storage_files:marker:same': 'b80dcefebbf7becc',
    'storage_files:marker:text': 'b0a754a4bc643a9f',
    'storage_files:marker:written': 'b48ab280a15b455d',
    'storage_files:marker_tree:earlier': '473f6b8173bc5e90',
    'storage_files:marker_tree:later': '4c8a937066a1f098',
    'storage_files:marker_tree:none': 'e84b3f326ef685d5',
    'storage_files:marker_tree:null': '7604d5bcfb691a84',
    'storage_files:marker_tree:same': '6ab7c2468b2d085b',
    'storage_files:marker_tree:text': 'b5820032ba16c9f6',
    'storage_files:put_file': '02f6ebc2b5069f3e',
    'storage_files:removed': '91a3cb58873fd2cf',
    'storage_files:replace_interrupted': '77b9d3d96d0eef49',
    'storage_files:tree': 'f461e191ccb95a48',
    'storage_files:versions': '4c638344dc6ccb1a',
    'storage_postgres:CHANNEL': '68e61d94a6561c97',
    'storage_postgres:RECONNECT_S': '8d479494c1838686',
    'storage_postgres:SCHEMA_DIR': 'a7f5a28672fd5e6d',
    'storage_postgres:_listen': '5d93c3ffce4feaa3',
    'storage_postgres:append': 'e84ce9f7ac585c03',
    'storage_postgres:append_conflict': '2c02250a2613193a',
    'storage_postgres:append_other_error': 'ec3828b3dee133a0',
    'storage_postgres:close:no_listener': '8c6266c062aae1e3',
    'storage_postgres:cut': 'ed70c68a547cc228',
    'storage_postgres:hear:bad_json': '6307e0967c01a874',
    'storage_postgres:hear:failing_callback': '22a9be7be6eb6f4e',
    'storage_postgres:hear:list': '717c2998cbe96bac',
    'storage_postgres:hear:long': '3cf4212e82d5284a',
    'storage_postgres:hear:none': '7c05d32b62a5139f',
    'storage_postgres:hear:ok': '52f0e10f1cc6a54d',
    'storage_postgres:ids': '3c8680d04d1531ed',
    'storage_postgres:init:bad_file_name': 'f3d0515876bf75e6',
    'storage_postgres:init:bad_schema_dir': '70daa13ed123293b',
    'storage_postgres:init:default_schema_dir': '0bffaefeb584899e',
    'storage_postgres:init:fresh': '1d2b32f8b602884f',
    'storage_postgres:init:partly_applied': '69f30ba1f06d78ba',
    'storage_postgres:listen': 'e4b551bc53423c64',
    'storage_postgres:log': '97419144ea67daf1',
    'storage_postgres:publish': 'ec90acc0def43909',
    'storage_postgres:reconnect': '7aa2ce56fc13dfd3',
    'storage_postgres:remove': '9ca3dbab41db9681',
    'storage_postgres:schema_dir_exists': '5ba1d4a63ac393f5',
    'storage_postgres:versions': '70027f404fc7edbd',
}


class Characterization(unittest.TestCase):
    def test_every_result_is_as_before_the_cleanup(self):
        """Example: each key of the corpus (a function and its input) gives the digest taken before step 2 of T-14; a changed key is named."""
        got = groups()
        self.assertEqual(sorted(got), sorted(DIGESTS))
        self.assertEqual({k: v for k, v in got.items() if DIGESTS[k] != v}, {})

    def test_the_corpus_is_the_same_on_every_run(self):
        """Example: two runs give the same digests (nothing in the corpus depends on the clock, on a path or on set order)."""
        self.assertEqual(groups(), groups())


if __name__ == "__main__":
    if "--print" in sys.argv:
        print("DIGESTS = {")
        for key, value in sorted(groups().items()):
            print("    %r: %r," % (key, value))
        print("}")
    else:
        unittest.main()
