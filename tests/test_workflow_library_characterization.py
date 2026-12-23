"""
Characterization of the workflow library and the graph edit semantics (G-V4.KOKORO.FOLDER T-19 step 2, REQ-KOK-046 to 049): the modules
workflow_library and graph_edit. The gate cleanup restructures them; the behaviour must stay the same: the results, the errors with their code, rule,
detail and cause, and the calls made to the Storage in their order. Every scenario runs over a fixed corpus and is compared with a digest taken from
the code before the cleanup; times of stored versions are left out. A digest that differs names the scenario whose output changed. No network, no model.
Run with the MIA virtualenv: python tests/test_workflow_library_characterization.py       (print the digests: ... --print)
"""
import hashlib
import inspect
import json
import os
import shutil
import sys
import tempfile
import unittest
from collections.abc import Mapping

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import graph_edit as G                       # noqa: E402
import snapshot_store as SN                  # noqa: E402
import workflow_library as W                 # noqa: E402
from storage import Storage, StorageError    # noqa: E402
from storage_files import FileBackend        # noqa: E402


def scrub(value):
    """without the times of stored versions, read-only tables as dicts"""
    if isinstance(value, Mapping):
        return {k: ("T" if k in ("time", "idea", "promoted") and v is not None else scrub(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [scrub(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(map(repr, value))
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return repr(value)


def digest(value):
    text = json.dumps(scrub(value), ensure_ascii=True)          # key order kept: records are written as they come
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]


def described(exc):
    out = [type(exc).__name__, str(exc)]
    out += [[name, scrub(getattr(exc, name))] for name in ("code", "rule", "detail", "status", "fields", "item") if hasattr(exc, name)]
    out += [["cause", type(exc.__cause__).__name__ if exc.__cause__ else None, exc.__suppress_context__]]
    return out


def run(function, *args, **kwargs):
    """the result of a call, or the type and the content of the error it raises"""
    try:
        return ["ok", scrub(function(*args, **kwargs))]
    except Exception as exc:                                    # the corpus records every error as it is
        return ["error", described(exc)]


class Spy:
    """a Storage that records its calls; `broken` maps (operation, table) to the error to raise instead"""

    def __init__(self, backend, calls, name):
        self.real, self.calls, self.name, self.broken = Storage(backend), calls, name, {}

    def __getattr__(self, attribute):
        return getattr(self.real, attribute)

    def _seen(self, operation, table, *rest):
        self.calls.append([self.name, operation, table, *scrub(list(rest))])
        if (operation, table) in self.broken:
            raise self.broken[(operation, table)]

    def get(self, table, record_id, version=None):
        self._seen("get", table, record_id, version)
        return self.real.get(table, record_id, version)

    def put(self, table, record_id, doc, author, expected_version=None):
        self._seen("put", table, record_id, doc, author, expected_version)
        return self.real.put(table, record_id, doc, author, expected_version)

    def history(self, table, record_id):
        self._seen("history", table, record_id)
        return self.real.history(table, record_id)

    def ids(self, table):
        self._seen("ids", table)
        return self.real.ids(table)


# --- the corpus -------------------------------------------------------------------------------------------------------------------

def process(n, **more):
    return dict({"id": n, "kind": "process"}, **more)


def data(n):
    return {"id": n, "kind": "data"}


def edge(a, b):
    return {"from": a, "to": b}


FLOW = {"nodes": [data("in"), process("b"), data("m1"), process("a"), data("m2"), process("c", session=True, stop={"max_cycles": 3}), data("out"),
                  process("d", session=True, stop={"max_seconds": 5}, budget_tokens=50), data("out2")],
        "edges": [edge("in", "b"), edge("in", "a"), edge("b", "m1"), edge("a", "m2"), edge("m1", "c"), edge("m2", "c"), edge("c", "out"),
                  edge("m2", "d"), edge("d", "out2")], "variant": "calm"}
COSTS = {"a": {"seconds": 2.0, "calls": 1, "tokens": 10}, "b": {"seconds": 2.0, "calls": 2, "tokens": 20},
         "c": {"seconds": 1.5, "calls": 3, "tokens": 30}, "d": {"seconds": 0.5, "calls": 1, "tokens": 5}}
FLOW2 = {"nodes": [data("in"), process("b", budget_tokens=900), data("new")], "edges": [edge("in", "b"), edge("b", "new")]}
SKILL = {"id": "s", "data": {"command": "s", "workflow_graph_id": "lookup", "context_graph_id": "places"}}
CODE = {"id": "t", "version": 1, "inputs": [], "outputs": [], "code": ""}
BAD_DOCS = [{"nodes": [dict(process("a"), budget_tokens=v)], "edges": []} for v in (True, 0, -1, "5", 1.5)] + [
    {"nodes": [process("a", budget_tokens=None)], "edges": []}, {"nodes": "x", "edges": []}, {"nodes": [3], "edges": []}, [], None,
    {"nodes": [process("a", budget_tokens=0)], "edges": [], "variant": 3},
    dict(FLOW, variant=""), dict(FLOW, variant="  "), dict(FLOW, variant=7), dict(FLOW, variant=None)]
EVENTS = [{"seq": 1, "type": "run_start", "payload": {"question": "Who built it?"}}]


def step(n, kind="data", **more):
    return {"id": n, "data": dict({"type": kind}, **more)}


def link(i, a, b, **more):
    return dict({"id": i, "from": a, "to": b, "data": {}}, **more)


def graph(graph_id, description="", tool="tool.v1", **more):
    return dict({"id": graph_id, "context_graph_id": "", "testbench_id": "", "description": description,
                 "nodes": [step("var.in"), step("step.do", "transform", toolbox_id=tool), step("var.out")],
                 "edges": [link("e1", "var.in", "step.do"), link("e2", "step.do", "var.out")]}, **more)


CONTEXT = {"kind": "context", "description": "c", "categories": [{"id": "k"}], "relations": None, "budget": 5,
           "nodes": [{"id": "n1", "data": {"b": 1, "a": 2}}, {"id": "n2"}], "edges": [{"id": "e", "from": "n1", "to": "n2"}]}
CHANGED = graph("g", "new text", "tool.v2", nodes=[step("var.in"), step("step.do", "transform", toolbox_id="tool.v2"), step("var.new")],
                edges=[link("e1", "var.in", "step.do", data={"role": "r"}), link("e3", "step.do", "var.new")])


def change(op, target, before=None, after=None, **more):
    return dict({"op": op, "target": target, "before": before, "after": after}, **more)


# --- the scenarios ----------------------------------------------------------------------------------------------------------------

class Bench:
    """a library on two spied stores of files in a temporary folder"""

    def __init__(self, two=False, **options):
        self.folder, self.calls = tempfile.mkdtemp(prefix="wfl-char-"), []
        self.store = Spy(FileBackend(os.path.join(self.folder, "a")), self.calls, "own")
        self.graphs = Spy(FileBackend(os.path.join(self.folder, "b")), self.calls, "graphs") if two else None
        if two:
            options["graphs"] = self.graphs
        self.lib = W.WorkflowLibrary(self.store, **options)

    def close(self):
        shutil.rmtree(self.folder, True)


def with_bench(function):
    def scenario(**options):
        bench = Bench(**options)
        try:
            out = []
            function(bench, bench.lib, out)
            return [out, bench.calls]
        finally:
            bench.close()
    return scenario


def pins_scenario():
    cfgs = [{}, {"version": "full"}, {"version_light": "light"}, {"version": "f", "version_light": "l"}, {"version": "", "version_light": 3},
            {W.MODEL_KEY: "F", W.MODEL_LIGHT_KEY: "L", "x": 1}]
    return [list(W.pins_from_config(c).items()) for c in cfgs]


@with_bench
def library_basics(bench, lib, out):
    out.append([lib.storage is bench.store, lib.graph_storage is bench.store, lib.pins(), lib.fail_set_current_version_at])
    for kind in W.KINDS + ("snapshots", "nothing", "", None):
        out += [run(lib.list_ids, kind), run(lib.read, kind, "x"), run(lib.read, kind, "x", 1), run(lib.history, kind, "x")]
    out += [run(lib.save, "nothing", "x", [], "a"), run(lib.set_current_version, "nothing", "x", 1, "a"), run(lib.diff, "nothing", "x", 1, 2),
            run(lib.restore, "nothing", "x", 1, "a"), run(lib.has_record, "nothing", "x"), run(lib.has_record, "skills", "x")]
    for doc in BAD_DOCS:
        out += [run(lib.save, "workflows", "v", doc, "ann"), run(lib.save, "skills", "v", doc, "ann")]


@with_bench
def versions(bench, lib, out):
    out += [run(lib.save, "workflows", "w", FLOW, "ann"), run(lib.save, "workflows", "w", FLOW2, "bob", 1), run(lib.save, "workflows", "w", FLOW2, "bob", 1),
            run(lib.save, "workflows", "w", FLOW, "bob", expected_version=5), run(lib.read, "workflows", "w"), run(lib.read, "workflows", "w", 1),
            run(lib.read, "workflows", "w", 9), run(lib.read, "workflows", "w", 0), run(lib.history, "workflows", "w"), run(lib.list_ids, "workflows"),
            run(lib.diff, "workflows", "w", 1, 2), run(lib.diff, "workflows", "w", 2, 1), run(lib.diff, "workflows", "w", 1, 1),
            run(lib.diff, "workflows", "w", 1, 7), run(lib.has_record, "workflows", "w")]
    for version in (1, 0, 3, "1", True, None, 2.0):
        out.append(run(lib.set_current_version, "workflows", "w", version, "ann"))
    out += [run(lib.set_current_version, "workflows", "none", 1, "a"), run(lib.set_current_version, "workflows", "w", 1, "ann"),
            run(lib.read, "workflows", "w"), run(lib.save, "workflows", "w", FLOW, "c", 2), run(lib.restore, "workflows", "w", 1, "c"),
            run(lib.restore, "workflows", "w", 9, "c"), run(lib.variant_of, "w"), run(lib.variant_of, "w", 2), run(lib.variant_of, "no"),
            run(lib.save, "snapshots", "p", {"name": "p", "items": [], "pins": {}, "time": 1.0, "author": "a", "format": 1}, "a"),
            run(lib.save, "snapshots", "p", {"name": "p", "items": [], "pins": {}, "time": 1.0, "author": "a", "format": 1}, "a"),
            run(lib.save, "snapshots", "p", {"name": "p", "items": [], "pins": {}, "time": 1.0, "author": "a", "format": 1}, "a", 1), run(lib.read, "snapshots", "p")]


@with_bench
def estimates(bench, lib, out):
    lib.save("workflows", "w", FLOW, "ann")
    lib.save("workflows", "empty", {"nodes": [], "edges": []}, "ann")
    lib.save("workflows", "one", {"nodes": [data("z")], "edges": []}, "ann")
    for record_id in ("w", "empty", "one", "no"):
        out += [run(lib.estimate, record_id), run(lib.check_budget, record_id, {}), run(lib.check_budget, record_id, {"tokens": 1, "seconds": 100, "calls": 0, "x": 0})]
    out += [run(lib.estimate, "w", 1), run(lib.estimate, "w", 4), run(lib.check_budget, "w", {"seconds": 1}, 1)]


def estimates_with_costs():
    return [estimates(), estimates(costs=COSTS), estimates(costs=lambda: COSTS)]


@with_bench
def statuses(bench, lib, out):
    lib.save("workflows", "w", FLOW, "ann")
    lib.save("workflows", "plain", FLOW2, "ann")
    out += [run(lib.promotion_record, "w"), run(lib.set_status, "w", "nope", "a"), run(lib.set_status, "none", "draft", "a"),
            run(lib.set_status, "w", "tested", "a"), run(lib.attach, "w", "other", {}, "a"), run(lib.attach, "none", "benchmark", {}),
            run(lib.attach, "w", "specification", {"s": 1}), run(lib.set_status, "w", "trusted", "a"), run(lib.attach, "w", "benchmark", {"b": 2}, "bo"),
            run(lib.set_status, "w", "draft", "a"), run(lib.promotion_record, "w"), run(lib.set_status, "w", "tested", "c"),
            run(lib.set_status, "w", "trusted", "d"), run(lib.set_status, "w", "retired", "e"), run(lib.read, "workflows", "w"),
            run(lib.promotion_record, "w"), run(lib.promotion_record, "plain"), run(lib.promotion_record, "none"),
            run(lib.set_status, "plain", "retired", "a"), run(lib.read, "workflows", "plain")]
    bench.store.broken[("get", "workflow_meta")] = StorageError("unavailable", "r", "d")
    out += [run(lib.read, "workflows", "w"), run(lib.set_status, "w", "draft", "a")]


def table_meta():
    bench = Bench()
    try:
        meta = W.TableMeta(bench.store)
        out = [W.TableMeta.TABLE, run(meta.get, "x"), run(meta.put, "x", {"a": 1}, "me"), run(meta.put, "x", {"status": "tested"}, "me"), run(meta.get, "x"),
               run(meta.put, "x", {"status": "odd"}, "me")]
        bench.store.broken[("get", "workflow_meta")] = StorageError("unknown_table")
        out.append(run(meta.get, "x"))
        return [out, bench.calls]
    finally:
        bench.close()


class Meta:
    def __init__(self):
        self.records, self.calls = {}, []

    def get(self, record_id):
        self.calls.append(["get", record_id])
        return dict(self.records.get(record_id, {}))

    def put(self, record_id, meta, author):
        self.calls.append(["put", record_id, meta, author])
        self.records[record_id] = meta


def replaced_meta():
    meta = Meta()

    @with_bench
    def body(bench, lib, out):
        lib.save("workflows", "w", FLOW, "ann")
        out += [run(lib.attach, "w", "benchmark", {}), run(lib.attach, "w", "specification", {}), run(lib.set_status, "w", "trusted", "a"),
                run(lib.read, "workflows", "w")]

    return [body(meta=meta), meta.calls]


@with_bench
def step_views(bench, lib, out):
    template = {"nodes": [process("p", budget_tokens=300), process("q"), data("d")], "edges": [edge("p", "d"), edge("d", "q")]}
    lib.save("context_graphs", "w", template, "ann")
    for step_id in (None, "p", "q", "d", "none"):
        out.append(run(lib.step_view, "w", EVENTS, step_id))
    out += [run(lib.step_view, "none", EVENTS), run(lib.step_view, "w", []), run(lib.read, "context_graphs", "w")]


@with_bench
def transforms(bench, lib, out):
    out += [run(lib.read, "transforms", "t"), run(lib.get_meta, "t"), run(lib.set_meta, "t", "a"), run(lib.get_trust, "t"),
            run(lib.save, "transforms", "t", CODE, "ann", 3), run(lib.save, "transforms", "t", CODE, "ann"),
            run(lib.save, "transforms", "t", dict(CODE, version=2), "bob", 1), run(lib.read, "transforms", "t"), run(lib.read, "transforms", "t", 1),
            run(lib.save, "transforms", "bad", {}, "a"), run(lib.get_meta, "t"), run(lib.get_trust, "t"), run(lib.get_lifecycle, "t"),
            run(lib.set_meta, "t", "carl"), run(lib.set_meta, "t", "carl", nothing=1), run(lib.set_meta, "t", "carl", reason=2),
            run(lib.set_meta, "t", "carl", baseline_allowed=1), run(lib.set_meta, "t", "carl", trust="x"), run(lib.set_meta, "t", "carl", lifecycle=4),
            run(lib.set_meta, "t", "carl", reason="r", evidence="e", baseline_allowed=True, shipped=False, changed_by="other"),
            run(lib.set_trust, "t", "trusted", "dora"), run(lib.set_trust, "t", "odd", "dora"), run(lib.set_trust, "none", "trusted", "d"),
            run(lib.set_lifecycle, "t", "tested", "dora"), run(lib.set_lifecycle, "t", "draft", "dora", "proof"),
            run(lib.set_lifecycle, "t", "draft", "dora", evidence=3), run(lib.get_meta, "t"),
            run(lib.set_current_version, "transforms", "t", 1, "e"), run(lib.read, "transforms", "t")]


@with_bench
def snapshots(bench, lib, out):
    out += [run(lib.snapshot, "s", "eve"), run(lib.read_snapshot, "s"), run(lib.list_snapshots, "eve"), run(lib.restore_snapshot, "s", "eve"),
            run(lib.snapshot, "", "anna"), run(lib.snapshot, "s", "anna")]
    lib.save("skills", "s", SKILL, "anna")
    lib.save("transforms", "t", CODE, "anna")
    out += [run(lib.snapshot, "one", "anna"), run(lib.snapshot, "one", "anna")]
    lib.save("skills", "s", dict(SKILL, data=dict(SKILL["data"], command="t")), "anna")
    lib.fail_set_current_version_at = 2
    out += [run(lib.restore_snapshot, "one", "anna"), [lib.fail_set_current_version_at, lib._restore_moves], run(lib.read, "skills", "s"),
            run(lib.restore_snapshot, "one", "anna"), run(lib.restore_snapshot, "none", "anna"), [lib._restore_moves],
            run(lib.read, "skills", "s")]
    lib.save("snapshots", "bad", {"name": "bad", "items": [{"kind": "transforms", "id": "t", "version": 1}], "pins": {}, "time": 1.0, "author": "anna", "format": 1}, "anna")
    lib.save("snapshots", "gone", {"name": "gone", "items": [{"kind": "workflows", "id": "g", "version": 1}], "pins": {}, "time": 1.0, "author": "anna", "format": 1}, "anna")
    ms = lib.storage
    ms.put("graph_changes", "g/1", {"graph": "g", "version": 1, "from_version": 0, "kind": "migrate",
                                    "entries": [{"n": 1, "op": "migrate", "source_table": "workflows", "source_id": "g", "source_version": 7,
                                                  "source_author": "o", "source_time": "2026-11-29T00:00:00"}]}, "m")
    ms.put("graphs", "g", header("g"), "m")
    out += [run(lib.restore_snapshot, "bad", "anna"), run(lib.restore_snapshot, "gone", "anna")]
    lib.fail_set_current_version_at = 1
    out += [run(lib.set_current_version, "skills", "s", 1, "anna"), [lib.fail_set_current_version_at]]


def owner_snapshots():
    real = SN.time.time
    SN.time.time = lambda: 5.0
    try:
        return [snapshots(), snapshots(is_owner=lambda account: account == "anna", pins={"MP-light": "m"})]
    finally:
        SN.time.time = real


def mapped_errors():
    errors = [SN.ConflictError("n"), SN.RefusedError("r"), SN.NotFoundError("m"), SN.InvalidNameError("i"), SN.MalformedError("f"),
              SN.ItemNotFoundError({"id": "x"}), ValueError("other"), KeyError("k")]
    bench, real = Bench(), {}
    out = []
    try:
        for name in ("snapshot", "read_snapshot", "list_snapshots", "restore_snapshot"):
            real[name] = getattr(SN.SnapshotStore, name)
        for error in errors:
            def fail(*args, error=error):
                raise error
            for name in real:
                setattr(SN.SnapshotStore, name, fail)
            lib = bench.lib
            out += [run(lib.snapshot, "n", "a"), run(lib.read_snapshot, "n"), run(lib.list_snapshots, "a"), run(lib.restore_snapshot, "n", "a"),
                    lib._restore_moves]
    finally:
        for name, function in real.items():
            setattr(SN.SnapshotStore, name, function)
        bench.close()
    return out


def header(graph_id):
    return {"id": graph_id, "data": {"kind": "workflow", "context_graph_id": "", "testbench_id": "", "description": "", "nodes": [], "edges": []}}


def fixed_record(graph_id, number, entries, kind="migrate"):
    return {"graph": graph_id, "version": number, "from_version": number - 1, "kind": kind, "entries": entries}


@with_bench
def stored_graphs(bench, lib, out):
    store = bench.graphs or bench.store
    out += [lib.graph_storage is store, run(lib.graph_ids), run(lib.newest_graph_version, "g"), run(lib.migrated_versions, "workflows", "g")]
    for text in ("one", "two", "three", "four", "five", "six"):
        out.append(G.keep(store, "g", {"graph": graph("g", "none"), "current": 0}, graph("g", text), author="ann", kind="editor", entries_of=list))
    store.calls.clear()

    def entry(table, source_id, version):
        return {"n": 1, "op": "migrate", "source_table": table, "source_id": source_id, "source_version": version, "source_author": "o",
                "source_time": "2026-11-29T00:00:00"}

    records = [fixed_record("m", 1, [entry("workflows", "m", 4)]), fixed_record("m", 2, [entry("context_graphs", "m", 5)]),
               fixed_record("m", 3, [entry("workflows", "other", 6)]), fixed_record("m", 4, [], "editor"),
               fixed_record("m", 5, [entry("workflows", "m", 9)], "editor")]
    for number in range(1, 8):
        store.put("graphs", "m", header("m"), "x")
    for number, record in enumerate(records, 1):
        store.put("graph_changes", "m/%d" % number, record, "x")
    store.put("graph_changes", "m/7", fixed_record("m", 7, [entry("workflows", "m", 4)]), "x")
    out += [run(lib.migrated_versions, "workflows", "m"), run(lib.migrated_versions, "context_graphs", "m"), run(lib.migrated_versions, "x", "m"),
            run(lib.graph_ids), run(lib.newest_graph_version, "m")]
    for version in (1, 2, 0, 9, 7):
        out.append(run(lib.restore_graph, "g", version, "bo", "why"))
    out += [run(lib.restore_graph, "none", 1, "bo", "why")]
    store.broken[("get", "graph_changes")] = StorageError("unavailable")
    out.append(run(lib.migrated_versions, "workflows", "m"))
    store.broken[("history", "graphs")] = StorageError("unavailable")
    out += [run(lib.migrated_versions, "workflows", "m"), run(lib.newest_graph_version, "m")]


def stored_graph_scenarios():
    return [stored_graphs(), stored_graphs(two=True)]


def restore_refusals():
    real = G.restore_version
    errors = [G.NotFound(), G.NotFound("version"), G.Refused(422, "rules_broken", rules=[{"rule": "cycle"}, {"rule": "other"}]),
              G.Refused(422, "refused", rule="schema", detail="d"), G.Refused(422, "changes_do_not_match"), ValueError("v")]
    bench, out = Bench(), []
    try:
        for error in errors:
            def fail(*args, error=error):
                raise error
            G.restore_version = fail
            out.append(run(bench.lib.restore_graph, "g", 3, "a", "r"))
        G.restore_version = lambda *args: [scrub(list(args[1:])), args[0] is bench.store]
        out.append(run(bench.lib.restore_graph, "g", 3, "a", "r"))
    finally:
        G.restore_version = real
        bench.close()
    return out


def library_errors():
    cases = [("invalid",), ("invalid", "r"), ("invalid", "", {"a": 1}), ("conflict", None, 5)]
    errors = [W.WorkflowLibraryError(*c) for c in cases] + [W.WorkflowLibraryError("x", rule="y", detail="z")]
    return [described(e) + [list(e.args)] for e in errors]


def interface():
    """the parameters a caller can give by name (the constructor's options are checked by use)"""
    names = ["list_ids", "read", "save", "set_current_version", "history", "pins", "graph_ids", "newest_graph_version", "has_record", "migrated_versions",
             "restore_graph", "snapshot", "read_snapshot", "list_snapshots", "restore_snapshot", "diff", "restore", "attach", "set_status",
             "promotion_record", "step_view", "variant_of", "check_budget", "estimate", "get_meta", "get_trust", "get_lifecycle", "set_meta", "set_trust",
             "set_lifecycle"]
    functions = [getattr(W.WorkflowLibrary, n) for n in names] + [G.problems_of, G.header_of, G.content, G.derive, G.apply_change, G.editor_entries,
                                                                  G.restore_version, G.keep, W.pins_from_config]
    shapes = [[f.__name__, [[p.name, int(p.kind), repr(p.default) if p.default is not p.empty else None] for p in inspect.signature(f).parameters.values()]]
              for f in functions]
    constants = [W.KINDS, W.SNAPSHOTS, W.POINTER, W.STATUSES, W.NEEDS, W.TRANSFORM_META, {k: v and v.__name__ for k, v in W.TRANSFORM_FIELDS.items()},
                 W.DEFAULT_STEP_BUDGET, W.NO_COST, G.EDITOR_OPS, G.HEADER_FIELDS, G.KIND_HEADER_FIELDS]
    good = [run(lambda: W.WorkflowLibrary(None, costs=None, meta=None, is_owner=None, pins=None, graphs=None).storage),
            run(lambda: W.WorkflowLibrary(storage=None).graph_storage), run(W.WorkflowLibrary, None, nothing=1)[0]]
    # the protected harness of IF-203 passes `is_owner` and `pins` only when the signature names them
    named = [n for n in ("storage", "is_owner", "pins") if n in inspect.signature(W.WorkflowLibrary).parameters]
    return [shapes, constants, good, named]


def graph_reading():
    problems = [graph("g"), {"nodes": [step("a"), step("a"), step("a")], "edges": [link("e", "a", "x"), link("f", "y", "z")]}, {"nodes": [], "edges": []}]
    out = [run(G.problems_of, p) for p in problems]
    graphs = [graph("g"), CONTEXT, CHANGED, {"kind": "other", "budget": 3, "nodes": [], "edges": []}, {"nodes": [{}], "edges": []}]
    for g in graphs:
        out += [run(G.header_of, g), run(G.content, g)]
    pairs = [(graph("g"), CHANGED), (CHANGED, graph("g")), (graph("g"), graph("g")), (CONTEXT, dict(CONTEXT, budget=6, categories=[], nodes=[], edges=[])),
             (graph("g"), CONTEXT), (dict(CONTEXT, nodes=[], edges=[]), CONTEXT)]
    for before, after in pairs:
        entries = run(G.derive, before, after)
        out.append(entries)
        played = before
        for entry in entries[1] if entries[0] == "ok" else []:
            result = run(G.apply_change, played, entry)
            out.append(result)
            played = result[1] if result[0] == "ok" else played
        out.append(run(G.editor_entries, before, after, [dict(e, reason=r) for e, r in zip(G.derive(before, after), ["  why  ", " ", None, 4] * 9)]))
    return out


def graph_changes():
    g, out = graph("g", "text"), []
    stored_data = {"type": "transform", "toolbox_id": "tool.v1"}
    ends = {"from": "var.in", "to": "step.do", "data": {}}
    changes = [change("add_step", "x", after={"type": "data"}), change("add_step", "var.in", after={}), change("add_step", "x", before=1, after={}),
               change("remove_step", "step.do", before=stored_data), change("remove_step", "step.do", before={}), change("remove_step", "x"),
               change("change_step", "step.do", stored_data, {"type": "data"}), change("change_step", "x", after={}),
               change("add_connection", "e9", after=dict(ends, extra=1)), change("add_connection", "e1", after=ends), change("add_connection", "e9", after={}),
               change("remove_connection", "e1", before=ends), change("remove_connection", "x"), change("remove_connection", "e1"),
               change("change_connection", "e1", ends, {"from": "var.out", "to": "var.in"}), change("change_connection", "x", after=ends),
               change("change_header", "description", "text", "other"), change("change_header", "description", "no", "other"),
               change("change_header", "budget", None, 3), change("change_header", ("a", "b"), None, 3), change("restore", "x"),
               {"op": "change_header", "target": "description", "before": "text"}, {"op": "add_step", "target": "x"}, {"op": "add_step"}, {}]
    for c in changes:
        out += [run(G.apply_change, g, c), run(G.apply_change, CONTEXT, c)]
    target = dict(g, description="other")
    good = change("change_header", "description", "text", "other", reason=" r ")
    for given, after in [([good], target), ([good], g), ([], g), ([], target), ("x", g), (None, g), ((good,), target), ([1], g), ([{}], g),
                         ([change("restore", 1)], g), ([{"op": "add_step"}], g), ([change("add_step", [1])], g), (changes[:1], g),
                         ([{"op": "add_step", "target": "x"}], g), ([{"op": "change_header", "target": "description", "before": "text", "after": "other"}], target)]:
        out.append(run(G.editor_entries, g, after, given))
    return out


def keeping():
    bench, out = Bench(), []
    store, calls = bench.store, bench.calls
    try:
        first = graph("g", "one")
        stored = {"graph": graph("g", "none"), "current": 0}
        asked = []

        def entries_of():
            asked.append(1)
            return [{"op": "a"}, {"op": "b", "n": 9}]

        broken = graph("g", "one", edges=[link("e1", "var.in", "gone")])
        out += [run(G.keep, store, "g", stored, broken, author="ann", kind="editor", entries_of=entries_of), list(asked),
                run(G.keep, store, "g", stored, first, author="ann", kind="editor", entries_of=entries_of), list(asked),
                run(G.keep, store, "g", {"graph": first, "current": 1}, first, author="ann", kind="editor", entries_of=entries_of), list(asked),
                run(G.keep, store, "g", {"graph": first, "current": 1}, graph("g", "two"), author="ann", kind="editor", entries_of=entries_of),
                run(G.keep, store, "g", {"graph": first, "current": 2}, graph("g", "three", context_graph_id=4), author="ann", kind="editor", entries_of=list)]

        def refuse():
            raise G.Refused(422, "changes_do_not_match")

        out.append(run(G.keep, store, "g", stored, first, author="ann", kind="editor", entries_of=refuse))
        store.broken[("put", "graph_changes")] = StorageError("conflict")
        out.append(run(G.keep, store, "g", stored, graph("g", "four"), author="ann", kind="editor", entries_of=list))
        store.broken[("put", "graph_changes")] = OSError("disk")
        out.append(run(G.keep, store, "g", stored, graph("g", "five"), author="ann", kind="editor", entries_of=list))
        store.broken.clear()
        for version in (1, 2, 0, 99, -1):
            out.append(run(G.restore_version, store, "g", version, "bo", "back"))
        out += [run(G.restore_version, store, "g", 1, "bo", "again"), run(G.restore_version, store, "none", 1, "bo", "x")]
        store.broken[("history", "graphs")] = StorageError("unavailable")
        out.append(run(G.restore_version, store, "g", 1, "bo", "x"))
        return [out, calls]
    finally:
        bench.close()


SCENARIOS = {
    "pins": pins_scenario, "errors": library_errors, "interface": interface, "basics": library_basics, "versions": versions,
    "estimates": estimates_with_costs, "statuses": statuses, "table_meta": table_meta, "replaced_meta": replaced_meta, "step_views": step_views,
    "transforms": transforms, "snapshots": owner_snapshots, "mapped_errors": mapped_errors, "stored_graphs": stored_graph_scenarios,
    "restore_refusals": restore_refusals, "graph_reading": graph_reading, "graph_changes": graph_changes, "keeping": keeping,
}

EXPECTED = {
    "pins": "d8a4bedcbc6d8a34",
    "errors": "2729c40216d5e1e3",
    # re-taken: `keep` takes author, kind and entries_of by keyword (argument limit); the only signature that differs from the old code
    # F14 (owner 2026-12-23): graph_edit.keep takes its options by position again, so its signature shows *positional
    "interface": "e217ddb29f8736f9",
    "basics": "a815c054e7291b51",
    "versions": "b2f723821d4290b4",
    "estimates": "dcff8bc4f3b95f7e",
    "statuses": "d387692f95f81240",
    "table_meta": "e935e6aac1693e14",
    "replaced_meta": "6406544ca3ee1c6c",
    "step_views": "ab52716dac188670",
    "transforms": "6e2c90f0ba562445",
    "snapshots": "b9b0c7f7bde170a6",
    "mapped_errors": "17c3d525d86f50b7",
    "stored_graphs": "bb7443fc13b4de23",
    "restore_refusals": "b61a2d3e3125b2cf",
    "graph_reading": "3dcf0657cf933f07",
    "graph_changes": "7ff1688e20be1f43",
    "keeping": "d02d154c1bebb2a6",
}


class WorkflowLibraryCharacterization(unittest.TestCase):
    def test_every_scenario_behaves_as_before(self):
        self.assertEqual(sorted(EXPECTED), sorted(SCENARIOS))
        for name, scenario in SCENARIOS.items():
            with self.subTest(scenario=name):
                self.assertEqual(digest(scenario()), EXPECTED[name], name)


if __name__ == "__main__":
    if "--print" in sys.argv:
        for name, scenario in SCENARIOS.items():
            print('    "%s": "%s",' % (name, digest(scenario())))
    elif "--dump" in sys.argv:
        print(json.dumps(scrub(SCENARIOS[sys.argv[-1]]()), indent=1))
    else:
        unittest.main()
