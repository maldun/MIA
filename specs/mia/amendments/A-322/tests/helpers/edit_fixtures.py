"""The golden store of IF-104 v3 and the data of G-V4.EDIT's backend checks (TR-EDIT-002, TR-EDIT-003; protected).

- golden_store(backend): v2's store (the graphs of tests/fixtures/graph_view/, TR-VIEW-002) plus `ctx.one`, `plan.b` and `odd.plan`.
  Since A-230 (D-655) `ctx.one` carries its header (two categories, one relation) and a source note on every item, as IF-301 v6 asks.
- put_unknown(backend, gid, kind, versions) also gives a graph of a kind that is in the registry without a profile (`demo`, TC-API-075 since A-230).
- ctx_one(version), plan_b(): the two graphs saved through the real Workflow management; put_unknown(): `odd.plan`, written around the Storage
  layer as a newer program would leave it (copied from prototype/g-v4 commit 5106fd08, proto_checks/cp22_check_fixtures.py).
- TOOLBOX, put_toolbox(backend): the five toolbox entries of TC-API-074, stored through the product's Toolbox.
- rule_cases(), put_raw_version(): one workflow graph per rule for TC-API-080, built with tests/helpers/rules_graphs.py.
"""
import copy

import graph_view_data
from rules_graphs import connection, data, graph, master, step, transform

OWNER = "owner"
ODD = "odd.plan"


# the header of `ctx.one` (TR-EDIT-002: two categories and one relation; A-230, D-655): valid under IF-301 v6, so CONTEXT's eight rules keep it
CTX_ONE_CATEGORIES = [{"id": "claim", "name": "claim", "fields": [{"name": "text", "label": "the claim", "input": "text", "required": True}]},
                      {"id": "source", "name": "source", "fields": [{"name": "url", "label": "where it is", "input": "text", "required": True}]}]
CTX_ONE_RELATIONS = [{"name": "supports", "from": ["source"], "to": ["claim"]}]


def ctx_one(version=2):
    """the context graph `ctx.one` as saved in its version 1 or 2 (two steps, one connection), with its header and a source note on every item"""
    claim = "water boils at 100 C" if version == 1 else "water boils at 100 C at sea level"
    return {"id": "ctx.one", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "context graph of the editor checks",
            "categories": copy.deepcopy(CTX_ONE_CATEGORIES), "relations": copy.deepcopy(CTX_ONE_RELATIONS),
            "nodes": [{"id": "claim", "data": {"type": "claim", "text": claim, "source": "edit fixture"}},
                      {"id": "source", "data": {"type": "source", "url": "local:book-1", "source": "edit fixture"}}],
            "edges": [{"id": "e1", "from": "source", "to": "claim", "data": {"relation": "supports", "source": "edit fixture"}}]}


def plan_b():
    """`plan.b`, a second workflow graph (the target of golden 11, 12)"""
    return {"id": "plan.b", "context_graph_id": "ctx", "testbench_id": "tb", "description": "a second workflow graph",
            "nodes": [{"id": "var.x", "data": {"type": "data", "value": "y"}}, {"id": "step.b", "data": {"type": "transform", "toolbox_id": "tool.a"}},
                      {"id": "var.y", "data": {"type": "data"}}],
            "edges": [{"id": "e1", "from": "var.x", "to": "step.b", "data": {}}, {"id": "e2", "from": "step.b", "to": "var.y", "data": {}}]}


# copied from prototype/g-v4 commit 5106fd08, proto_checks/cp22_check_fixtures.py (TR-EDIT-002), unchanged
def put_unknown(backend, gid, kind, versions):
    """a graph of a kind the program does not know, written around the Storage layer (which refuses such a header, cp19's finding): as a newer store would hold it"""
    def put(table, rid, version, doc):
        backend.append(table, rid, {"id": rid, "version": version, "author": "newer", "time": "2026-11-27T12:00:0%dZ" % version, "doc": doc})
    put("graph_nodes", "%s/n1" % gid, 1, {"id": "%s/n1" % gid, "data": {"type": "step", "text": "one"}})
    put("graph_nodes", "%s/n2" % gid, 1, {"id": "%s/n2" % gid, "data": {"type": "step", "text": "two"}})
    for v in range(1, versions + 1):
        nodes = [{"id": "%s/n1" % gid, "version": 1}] + ([{"id": "%s/n2" % gid, "version": 1}] if v > 1 else [])
        put("graphs", gid, v, {"id": gid, "data": {"kind": kind, "context_graph_id": "", "testbench_id": "", "description": "a kind from a newer program", "nodes": nodes, "edges": []}})


def odd_plan(version):
    """`odd.plan` of `version` as the Workflow management must read it back (REQ-WFM-172): the kind `plan`, the header, local IDs"""
    nodes = [{"id": "n1", "data": {"type": "step", "text": "one"}}] + ([{"id": "n2", "data": {"type": "step", "text": "two"}}] if version > 1 else [])
    return {"id": ODD, "kind": "plan", "context_graph_id": "", "testbench_id": "", "description": "a kind from a newer program", "nodes": nodes, "edges": []}


def put_lost_member(backend, gid="odd.lost"):
    """a graph of kind `plan` whose one step pin names a record in neither known member table (edge input of TC-WFM-192)"""
    backend.append("graphs", gid, {"id": gid, "version": 1, "author": "newer", "time": "2026-11-27T12:00:01Z",
                                   "doc": {"id": gid, "data": {"kind": "plan", "context_graph_id": "", "testbench_id": "", "description": "a member is missing",
                                                               "nodes": [{"id": "%s/n1" % gid, "version": 1}], "edges": []}}})


def save_graph(backend, graph, author=OWNER):
    """save one version through the real Workflow management (CORE's GraphModel); fails loudly when the save is refused"""
    import graph_model
    from mia_agent import Storage
    saved = graph_model.GraphModel(Storage(backend), author=author).save_graph(copy.deepcopy(graph))
    assert saved.saved, (graph["id"], saved)
    return saved.version


def golden_store(backend):
    """the golden store of IF-104 v3 on `backend`: v2's fixture graphs, `ctx.one` (2 versions), `plan.b` (1), `odd.plan` (kind plan, 2)"""
    graph_view_data.seed(backend)
    save_graph(backend, ctx_one(1))
    save_graph(backend, ctx_one(2))
    save_graph(backend, plan_b())
    put_unknown(backend, ODD, "plan", 2)
    return backend


# the five entries of TC-API-074: (ID, trust, lifecycle) as stored; `b.two` is retired, the two `control.` IDs are loop controllers
TOOLBOX = (("a.one", "trusted", "tested"), ("b.two", "untrusted", "retired"), ("control.loop", "trusted", "tested"),
           ("control.wait", "untrusted", "draft"), ("z.last", "untrusted", "draft"))


def put_toolbox(backend, entries=TOOLBOX):
    """store `entries` in the toolbox of `backend` through the product's Toolbox (import, then trust and lifecycle as the owner)"""
    import json
    from mia_agent import Storage
    from toolbox import Toolbox
    from workflow_library import WorkflowLibrary
    box = Toolbox(WorkflowLibrary(Storage(backend)), lambda account: account == OWNER, None)
    for tid, trust, lifecycle in entries:
        box.import_transform(json.dumps({"id": tid, "version": 1, "inputs": {"type": "object"}, "outputs": {"type": "object"},
                                         "code": "def run(args):\n    return args\n"}), OWNER)
        if trust != "untrusted":
            box.set_trust(tid, trust, OWNER)
        if lifecycle != "draft":
            box.set_lifecycle(tid, lifecycle, OWNER, evidence="edit fixture" if lifecycle == "tested" else None)
    return box


def rule_cases():
    """[(rule, graph breaking only that rule, its parts)]: the broken graphs of TC-GTB-042 (tests/acceptance/test_rules_rule_set.py), built with
    rules_graphs; step_identity without its empty step name, since a stored step with an empty local ID cannot be read back (split_scoped)"""
    return [
        ("step_identity", graph([data("a"), data("a")], []), ["a"]),
        ("step_kind", graph([step("x", "loop")], []), ["x"]),
        ("connection_endpoints", graph([data("a"), transform("b")], [connection("e2", "a", "z")]), ["e2"]),
        ("duplicate_connection", graph([data("d"), transform("t")], [connection("e1", "d", "t"), connection("e2", "d", "t")]), ["e2"]),
        ("adjacency", graph([data("d1"), data("d2"), transform("t1"), master("m1", {"max_repetitions": 1})],
                            [connection("e1", "d1", "d2"), connection("e2", "t1", "m1")]), ["e1", "e2"]),
        ("single_writer", graph([transform("t1"), transform("t2"), data("d")], [connection("e1", "t1", "d"), connection("e2", "t2", "d")]), ["d"]),
        ("stop_limit", graph([master("m1"), master("m2", {"max_repetitions": 0}), master("m3", {"max_repetitions": True}), data("d", session=True),
                              data("s1"), data("s2"), transform("t")],
                             [connection("e1", "s1", "t", role="settings"), connection("e2", "s2", "t", role="settings")]), ["m1", "m2", "m3", "d", "t"]),
        ("cycle", graph([data("d1"), transform("t1")], [connection("e1", "d1", "t1"), connection("e2", "t1", "d1")]), ["d1", "t1", "d1"]),
    ]


def sound_graph(graph_id):
    """a workflow graph that keeps every rule, with the header of rules_graphs.graph(): the clean version a restore is refused on top of"""
    return graph([data("d1"), transform("t1"), data("d2")], [connection("e1", "d1", "t1"), connection("e2", "t1", "d2")], graph_id=graph_id)


def put_raw_version(backend, g, author=OWNER):
    """one more version of the workflow graph `g`, written around the checks as raw records (a step pinned twice is one record); the new version"""
    gid = g["id"]
    pins = []
    for table, items in (("graph_nodes", g["nodes"]), ("graph_edges", g["edges"])):
        refs = []
        for item in items:
            rid = "%s/%s" % (gid, item["id"])
            doc = {"id": rid, "data": item["data"]} if table == "graph_nodes" else \
                {"id": rid, "from": "%s/%s" % (gid, item["from"]), "to": "%s/%s" % (gid, item["to"]), "data": item["data"]}
            old = backend.versions(table, rid)
            if not old or old[-1]["doc"] != doc:
                backend.append(table, rid, {"id": rid, "version": len(old) + 1, "author": author, "time": "2026-11-28T12:00:00Z", "doc": doc})
            refs.append({"id": rid, "version": len(backend.versions(table, rid))})
        pins.append(refs)
    head = backend.versions("graphs", gid)
    backend.append("graphs", gid, {"id": gid, "version": len(head) + 1, "author": author, "time": "2026-11-28T12:00:00Z",
                                   "doc": {"id": gid, "data": {"kind": "workflow", "context_graph_id": g["context_graph_id"], "testbench_id": g["testbench_id"],
                                                               "description": g["description"], "nodes": pins[0], "edges": pins[1]}}})
    return len(head) + 1
