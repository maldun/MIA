"""The seeded generator of HR-010 for G-V4.REPLAY's contract checks (protected; TR-REPLAY-005, D-699, D-713).

One workflow graph `seq.<seed>` per seed, drawn from `random.Random(seed)` alone:
- version 1: a chain of 3 to 6 steps, data and processing steps taking turns (`s1` data, `s2` processing with tool `tool.a`, ...), written through
  the Storage layer as `anna` without a record (as VIEW's fixtures with `seed: model`), so route 7 lists it as `before_the_record`;
- then 1 to 9 further versions (2 to 10 in all), each one of: an editor save through route 9 with 1 to 8 entries drawn from add_step,
  remove_step, change_step, add_connection, remove_connection, change_connection and change_header of `description`, each entry with a reason
  with probability one half; a save of the same kind of change without `changes` (derived); or a restore through route 10 of an earlier version
  whose content differs from the current one (a reason with probability one half).
Connections run only from a lower to a higher step number and between a data and a processing step, a data step gets at most one writer, so most
draws keep the workflow rules; a draw the backend refuses anyway is drawn again from the same stream, at most 20 times per version, otherwise the
generator fails naming the seed. Nothing here depends on the clock, so a seed gives the same records every time (the double run of seed 1).

    counts = generate(api, session, seed)     # api: the RealV3 operations of the IF-104 v3 suite (save, restore, read_graph, changes)
"""
import copy
import random

SEEDS = range(1, 21)
MINIMUM = {"restore": 5, "derived": 5, "change_header": 10, "with_reason": 10, "without_reason": 10}       # D-713
TRIES = 20
OPS = ["add_step", "remove_step", "change_step", "add_connection", "remove_connection", "change_connection", "change_header"]


class GeneratorFailed(AssertionError):
    pass


def graph_id(seed):
    return "seq.%d" % seed


def first_version(rng, seed):
    """version 1: a chain s1 -> s2 -> ... of 3 to 6 steps, data and processing taking turns"""
    n = rng.randint(3, 6)
    nodes = [{"id": "s%d" % k, "data": {"type": "data", "value": "v%d" % k} if k % 2 else {"type": "transform", "toolbox_id": "tool.a"}}
             for k in range(1, n + 1)]
    edges = [{"id": "c%d" % k, "from": "s%d" % k, "to": "s%d" % (k + 1), "data": {}} for k in range(1, n)]
    return {"id": graph_id(seed), "context_graph_id": "ctx", "testbench_id": "tb", "description": "seeded graph %d" % seed, "nodes": nodes, "edges": edges}


def _number(step_id):
    return int(step_id[1:])


def _is_data(graph, step_id):
    return next(n for n in graph["nodes"] if n["id"] == step_id)["data"].get("type") == "data"


def _link(edge):
    return {"from": edge["from"], "to": edge["to"], "data": copy.deepcopy(edge.get("data") or {})}


def draw_entry(rng, graph, fresh):
    """one entry that fits `graph` (its `before` the stored value), or None when the drawn kind has nothing to act on; `fresh()` gives a new number"""
    op = rng.choice(OPS)
    nodes, edges = graph["nodes"], graph["edges"]
    entry = lambda target, before, after: {"op": op, "target": target, "before": before, "after": after}        # noqa: E731
    if op == "add_step":
        k = fresh()
        data = {"type": "data", "value": "v%d" % k} if rng.random() < 0.5 else {"type": "transform", "toolbox_id": "tool.a"}
        return entry("s%d" % k, None, data)
    if op == "remove_step" and len(nodes) > 2:
        n = rng.choice(nodes)
        return entry(n["id"], copy.deepcopy(n["data"]), None)
    if op == "change_step" and nodes:
        n = rng.choice(nodes)
        after = copy.deepcopy(n["data"])
        if after.get("type") == "data":
            after["value"] = "v%d" % fresh()
        else:
            after["toolbox_id"] = "tool.b" if after.get("toolbox_id") == "tool.a" else "tool.a"
        return entry(n["id"], copy.deepcopy(n["data"]), after)
    if op == "add_connection":
        written = {e["to"] for e in edges}
        pairs = [(a["id"], b["id"]) for a in nodes for b in nodes
                 if _number(a["id"]) < _number(b["id"]) and _is_data(graph, a["id"]) != _is_data(graph, b["id"])
                 and not any(e["from"] == a["id"] and e["to"] == b["id"] for e in edges)
                 and not (_is_data(graph, b["id"]) and b["id"] in written)]
        if pairs:
            a, b = rng.choice(pairs)
            return entry("c%d" % fresh(), None, {"from": a, "to": b, "data": {}})
    if op == "remove_connection" and edges:
        e = rng.choice(edges)
        return entry(e["id"], _link(e), None)
    if op == "change_connection" and edges:
        e = rng.choice(edges)
        after = _link(e)
        after["data"] = {} if after["data"].get("role") == "order" else {"role": "order"}
        return entry(e["id"], _link(e), after)
    if op == "change_header":
        return entry("description", graph.get("description"), "description %d" % fresh())
    return None


def draw_entries(rng, graph, fresh):
    """1 to 8 entries applied one after the other, each with a reason with probability one half; (entries, the graph they give)"""
    import graph_api_v2
    want = rng.randint(1, 8)
    entries = []
    while len(entries) < want:
        entry = draw_entry(rng, graph, fresh)
        if entry is None:
            continue
        entry["reason"] = "reason %d" % fresh() if rng.random() < 0.5 else None
        graph = graph_api_v2.apply_change(graph, entry)
        entries.append(entry)
    return entries, graph


def _body(graph):
    return {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}


def generate(api, session, seed):
    """writes seq.<seed> through `api` as the owner `session`; returns its counts (kinds of record, change_header entries, reasons)"""
    import graph_api_v2
    import graph_model
    from errors import ApiError
    from mia_agent import Storage
    rng = random.Random(seed)
    gid = graph_id(seed)
    counter = [100]

    def fresh():
        counter[0] += 1
        return counter[0]

    saved = graph_model.GraphModel(Storage(api.raw), author="anna").save_graph(first_version(rng, seed))
    if not saved.saved:
        raise GeneratorFailed("seed %d: version 1 refused: %s" % (seed, saved))
    for _ in range(rng.randint(1, 9)):
        for attempt in range(TRIES):
            current = api.read_graph(session, gid)
            kind = rng.choices(["editor", "derived", "restore"], weights=[55, 25, 20])[0]
            try:
                if kind == "restore":
                    earlier = [v for v in range(1, current["version"])
                               if graph_api_v2.content(api.read_graph(session, gid, v)["graph"]) != graph_api_v2.content(current["graph"])]
                    if not earlier:
                        continue
                    answer = api.restore(session, gid, rng.choice(earlier), "reason %d" % fresh() if rng.random() < 0.5 else None)
                else:
                    entries, graph = draw_entries(rng, current["graph"], fresh)
                    answer = api.save(session, gid, _body(graph), expected_version=current["version"], changes=entries if kind == "editor" else None)
            except ApiError:
                continue                               # refused by the backend's rules: drawn again from the same stream
            if answer.get("changed"):
                break
        else:
            raise GeneratorFailed("seed %d: no version the backend keeps in %d draws (TR-REPLAY-005)" % (seed, TRIES))
    return count(api.changes(session, gid))


def count(records):
    """the counts of TR-REPLAY-005 over one graph's records (route 7): restores, derived saves, change_header entries, editor entries with and without a reason"""
    out = {k: 0 for k in MINIMUM}
    for r in records:
        if r["kind"] in ("restore", "derived"):
            out[r["kind"]] += 1
        out["change_header"] += sum(1 for e in r["entries"] if e["op"] == "change_header")
        if r["kind"] == "editor":
            out["with_reason"] += sum(1 for e in r["entries"] if e.get("reason"))
            out["without_reason"] += sum(1 for e in r["entries"] if not e.get("reason"))
    return out


def shortfall(totals):
    """the minimum counts of D-713 that `totals` does not reach, as {name: (got, needed)}"""
    return {k: (totals.get(k, 0), need) for k, need in MINIMUM.items() if totals.get(k, 0) < need}
