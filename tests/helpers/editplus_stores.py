"""The data of G-V4.EDITPLUS's backend, browser and smoke checks (protected once amendment A-270 is installed; TR-EDITPLUS-004, 005).

- DEMO_ONE, DEMO_TWO: two graphs of the kind `demo` (each the two notes n1, n2 of DEMO_GRAPH in tests/helpers/edit_demo_kind.mjs);
  DEMO_KIND: the registry entry that adds `demo` without a profile, as TC-API-073 does (`mock.patch.dict(graph_rule_set.KINDS, DEMO_KIND)`).
- put_raw(backend, graph): one version of a graph written around the Storage layer, as edit_fixtures.put_unknown writes `odd.plan`
  (a kind the Storage layer refuses, or a step the rules refuse, can only be in a store that way); BAD_STEP: `bad.step`, var.in -> step.bad
  whose data the workflow kind's rules refuse; ODD_PLAN2: `odd.plan2` of kind plan (put with edit_fixtures.put_unknown).
- copy_store(test, fill): a files live store and a files copy in new temporary folders (AC-006 of transfer_stores by default) plus `plan.b`
  in both, entry by entry; fresh_database(test): a throw-away PostgreSQL 16 database and its URL (skips with the reason where it cannot run).
- records(backend, graph_id, keep=True): the records of one graph (header, members `<id>/...`, record of changes `<id>/<n>`, arrangement),
  or with keep=False every record of the graph group that is not that graph's.
"""
import copy
import os
import shutil
import tempfile
import uuid

import core_stores
import edit_fixtures
import transfer_stores as ts

DEMO_KIND = {"demo": {"rules": ["step_identity", "connection_endpoints"], "runs": False}}
NO_PROFILE = "The editor has no description of this kind of graph."
_NOTES = [{"id": "n1", "data": {"type": "note", "title": "first"}}, {"id": "n2", "data": {"type": "note", "title": "second"}}]
DEMO_ONE = {"id": "demo.one", "kind": "demo", "context_graph_id": "", "testbench_id": "", "description": "a graph of a kind the page has never seen",
            "nodes": copy.deepcopy(_NOTES), "edges": []}
DEMO_TWO = dict(copy.deepcopy(DEMO_ONE), id="demo.two", description="a second graph of the kind demo")
BAD_STEP = {"id": "bad.step", "kind": "workflow", "context_graph_id": "ctx", "testbench_id": "tb", "description": "a step the rules refuse",
            "nodes": [{"id": "var.in", "data": {"type": "data", "value": "x"}}, {"id": "step.bad", "data": {"type": "transform", "toolbox_id": 5}}],
            "edges": [{"id": "e1", "from": "var.in", "to": "step.bad", "data": {}}]}
ODD_PLAN2 = "odd.plan2"


def put_raw(backend, graph, author="newer", time="2026-11-29T12:00:01Z"):
    """one version of `graph` written around the Storage layer (members `<id>/<local id>`, a header naming them), as put_unknown does"""
    gid = graph["id"]

    def put(table, rid, doc):
        version = len(backend.versions(table, rid)) + 1
        backend.append(table, rid, {"id": rid, "version": version, "author": author, "time": time, "doc": doc})
        return version
    nodes = [{"id": "%s/%s" % (gid, n["id"]), "version": put("graph_nodes", "%s/%s" % (gid, n["id"]), {"id": "%s/%s" % (gid, n["id"]), "data": n["data"]})}
             for n in graph["nodes"]]
    edges = [{"id": "%s/%s" % (gid, e["id"]),
              "version": put("graph_edges", "%s/%s" % (gid, e["id"]),
                             {"id": "%s/%s" % (gid, e["id"]), "from": "%s/%s" % (gid, e["from"]), "to": "%s/%s" % (gid, e["to"]), "data": e["data"]})}
             for e in graph["edges"]]
    header = {"kind": graph.get("kind", "workflow"), "context_graph_id": graph["context_graph_id"], "testbench_id": graph["testbench_id"],
              "description": graph["description"], "nodes": nodes, "edges": edges}
    return put("graphs", gid, {"id": gid, "data": header})


def golden_with_extras(backend):
    """the golden store of IF-104 v3 (edit_fixtures.golden_store) plus demo.one, demo.two, odd.plan2 and bad.step (TR-EDITPLUS-004)"""
    edit_fixtures.golden_store(backend)
    put_raw(backend, DEMO_ONE)
    put_raw(backend, DEMO_TWO)
    edit_fixtures.put_unknown(backend, ODD_PLAN2, "plan", 1)
    put_raw(backend, BAD_STEP)
    return backend


def records(backend, graph_id, keep=True):
    """{table: {record ID: entries}} of the graph group: the records of `graph_id` (keep=True) or all the others (keep=False)"""
    out = {}
    for table, ids in ts.graph_group(backend).items():
        for rid, entries in ids.items():
            if (rid == graph_id or rid.startswith(graph_id + "/")) == keep:
                out.setdefault(table, {})[rid] = entries
    return out


def copy_graph(source, target, graph_id):
    """the records of one graph copied entry by entry (author and time kept), without the module under test"""
    for table, ids in records(source, graph_id).items():
        for rid, entries in ids.items():
            for entry in entries[len(target.versions(table, rid)):]:
                target.append(table, rid, entry)


def new_folder(test, prefix):
    folder = tempfile.mkdtemp(prefix=prefix)
    test.addCleanup(shutil.rmtree, folder, True)
    return folder


def copy_store(test, fill=ts.ac006, synced=False):
    """(live folder, copy folder): `fill(live, copy)` (AC-006: live cp2.multi at 6, copy at 4), then plan.b saved in the live store and copied
    entry by entry into the copy; with `synced` the copy then gets every live record (no lag)"""
    from storage_files import FileBackend
    base = new_folder(test, "editplus-stores-")
    live, copy_ = os.path.join(base, "live"), os.path.join(base, "copy")
    os.makedirs(live)
    os.makedirs(copy_)
    fill(FileBackend(live), FileBackend(copy_))
    edit_fixtures.save_graph(FileBackend(live), edit_fixtures.plan_b())
    copy_graph(FileBackend(live), FileBackend(copy_), "plan.b")
    if synced:
        ts.equalize(FileBackend(live), FileBackend(copy_))
    return live, copy_


def fresh_database(test):
    """(backend, URL) of a new database on the throw-away postgres:16 of core_stores (TR-EDIT-003); SkipTest with the reason where it cannot run"""
    import psycopg
    from storage_postgres import PostgresBackend
    server = core_stores._server_url()
    name = "editplus_" + uuid.uuid4().hex[:12]
    with psycopg.connect(server, autocommit=True) as conn:
        conn.execute("CREATE DATABASE " + name)
    url = server.rsplit("/", 1)[0] + "/" + name
    backend = PostgresBackend(url)
    if hasattr(backend, "close"):
        test.addCleanup(backend.close)
    return backend, url
