"""
Smoke checks of G-V4.REVIEWCTX (specs/mia/goals/G-V4.REVIEWCTX/test-spec.md): SMOKE-REVIEWCTX-001 and SMOKE-REVIEWCTX-002 (TR-RCX-005, TR-RCX-006).

SMOKE-REVIEWCTX-001 (TC-RCX-001; REQ-RCX-001, 002, 003, 006, 007, 030, 031): the store holds the graphs the review reads, and they are in order. Read only,
on a copy of the owner's store or through a read-only mount (as SMOKE-CONTEXT-001, D-863): nothing is written. Red (exit 1, each finding printed with its
graph) when
  - one of ctx.review, ctx.optimisation, ctx.signals, ctx.numerical_analysis, ctx.algebra, ctx.fields or ctx.none is missing or cannot be read,
  - a graph is not of kind context, or its header breaks a rule of the context kind (graph_rule_set.rule_report), or the budget of one of the five
    knowledge graphs is not the one given by --budget (default 800, REQ-RCX-031),
  - an item that a read gives (a confirmed one) has no source note, or an item marked proposed is among those a read gives,
  - the registry ctx.fields does not start with the item `other` (no keywords, graph ctx.none), lacks one of the four fields, or has an item whose graph is
    not in the store.
Store: `--files DIR`, or `--database URL`, or MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL of the environment (the URL is never printed).
  python tests/smoke/smoke_reviewctx.py --files DIR            (exit 0 = green, 1 = red, 2 = cannot run)

SMOKE-REVIEWCTX-002 (REQ-RCX-019, 024; informative figures, HR-016): on the owner's host, with the pinned light model loaded, one review_full run on the
new pipeline and one on the previous one (`pipeline=`), the same input. Red when a run is not done, takes longer than the skill's time limit, or the record of
the new run does not name the three graphs and their versions. The seconds of both runs and the tokens of the graph text are printed, not decided. Tell the
running sessions first (ListAgents, "real run for about 2 minutes, please hold model tests"): the model server is shared and has no queue.
  python tests/smoke/smoke_reviewctx.py --host --files DIR [--question TEXT]     (needs the Ollama of the config; exit codes as above)
Protected: change only through a plan amendment.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)

KNOWLEDGE = ["ctx.review", "ctx.optimisation", "ctx.signals", "ctx.numerical_analysis", "ctx.algebra"]
REQUIRED = KNOWLEDGE + ["ctx.fields", "ctx.none"]
FIELDS = ["optimisation", "signals", "numerical_analysis", "algebra"]
PREVIOUS_FULL = "review.full@2"


def open_store(args):
    """(backend, how it is named) of the store to read, or (None, reason)"""
    if args.files:
        if not os.path.isdir(args.files):
            return None, "no files store at %s" % args.files
        from storage_files import FileBackend
        return FileBackend(args.files), "files " + args.files
    url = args.database or os.environ.get("MIA_SMOKE_DATABASE_URL") or os.environ.get("MIA_DATABASE_URL")
    if not url:
        return None, "no store: give --files DIR, --database URL, or MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL in the environment"
    try:
        from storage_postgres import PostgresBackend
        return PostgresBackend(url), "database (URL from %s)" % ("--database" if args.database else "the environment")
    except Exception as err:                       # psycopg missing, the server does not answer: the check cannot run
        return None, "the database does not answer: %s" % type(err).__name__


def blank(value):
    return not isinstance(value, str) or not value.strip()


def findings_of(model, stored_ids, budget):
    """[(graph id, finding text)] of the store: the graphs, their headers and sources, and the registry"""
    import graph_rule_set
    found, graphs = [], {}
    for gid in REQUIRED:
        if gid not in stored_ids:
            found.append((gid, "missing"))
            continue
        try:
            graph = graphs[gid] = model.read_graph(gid)
        except Exception as err:                   # a graph that cannot be read is a finding of its own
            found.append((gid, "cannot be read: %s" % err))
            continue
        if graph.get("kind") != "context":
            found.append((gid, "kind is %r, not context" % graph.get("kind")))
            continue
        found += [(gid, "rule %s broken at %s" % (r["rule"], ", ".join(str(p) for p in r["parts"]))) for r in graph_rule_set.rule_report(graph)]
        if gid in KNOWLEDGE and graph.get("budget") != budget:
            found.append((gid, "budget is %r, not %d" % (graph.get("budget"), budget)))
        for node in graph.get("nodes", []):
            data = node.get("data") or {}
            if "proposed" in data:
                continue                           # a proposal is never given by a read; it is not a finding
            if blank(data.get("source")):
                found.append((gid, "item %s has no source note" % node.get("id")))
    registry = graphs.get("ctx.fields")
    if registry:
        items = [n.get("data") or {} for n in registry.get("nodes", []) if "proposed" not in (n.get("data") or {})]
        if not items or items[0].get("name") != "other" or not blank(items[0].get("keywords")) or items[0].get("graph") != "ctx.none":
            found.append(("ctx.fields", "the first item is not `other` with no keywords and the graph ctx.none"))
        names = [i.get("name") for i in items]
        found += [("ctx.fields", "no item for the field %s" % f) for f in FIELDS if f not in names]
        found += [("ctx.fields", "the item %s names the graph %r, which is not in the store" % (i.get("name"), i.get("graph")))
                  for i in items if i.get("graph") not in stored_ids]
    return found


def check_store(args):
    backend, name = open_store(args)
    if backend is None:
        print("cannot run: " + name)
        return 2, None, None
    import graph_model
    from storage import Storage
    model = graph_model.GraphModel(Storage(backend))
    ids = set(backend.ids("graphs"))
    print("store: %s, %d graphs" % (name, len(ids)))
    found = findings_of(model, ids, args.budget)
    for gid, text in found:
        print("%-28s %s" % (gid, text))
    print("SMOKE-REVIEWCTX-001 " + ("green: nothing found" if not found else "red: %d finding(s)" % len(found)))
    return (0 if not found else 1), model, backend


def host_run(model, args):
    """SMOKE-REVIEWCTX-002: one review_full step on the new and on the previous pipeline, real model, the same input"""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("eval_tool", os.path.join(REPO, "tools", "eval.py"))
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        with open(tool.default_config(REPO)) as fp:
            cfg = json.load(fp)
        core = tool.build_core(cfg, True, False)
        import context_builder
        core.graph_store = model
        core.runner.functions.update(context_builder.build_read_context(model))
    except Exception as err:                       # no config, no ollama client, no server: the check cannot run
        print("SMOKE-REVIEWCTX-002 cannot run: %s: %s" % (type(err).__name__, err))
        return 2
    inputs = {"question": args.question, "criteria": "original studies with a measured result", "abstract_statement": "the abstract says the method is tested",
              "section_notes": "methods: a controlled experiment; results: the method converges", "conclusion": "the method converges on convex problems"}
    limit = int(core.skills.get("review_full")["budget"].get("seconds", 30))
    red, figures = 0, {}
    for label, pipeline in (("new", None), ("previous", PREVIOUS_FULL)):
        started = time.monotonic()
        result = core.run("review_full", inputs, pipeline=pipeline, started_by="command")
        seconds = time.monotonic() - started
        record = core.run_log.read()[-1]
        reads = [e for e in record["events"] if e.get("kind") == "done" and str(e.get("library") or "").startswith("code.read_context")]
        figures[label] = (result.status, round(seconds, 1), len(reads))
        print("%-9s status %s, %.1f s (limit %d s), %d read step(s)" % (label, result.status, seconds, limit, len(reads)))
        if result.status != "done" or seconds > limit:
            red += 1
        if label == "new":
            named = [str(e["payload"].get("output"))[:200] for e in reads]
            for text in named:
                print("  read:", text)
            if len(named) != 3 or not all('"graph"' in t and '"version"' in t for t in named):
                print("  the record of the new run does not name three graphs with their versions")
                red += 1
        elif reads:
            print("  the previous pipeline must have no read step")
            red += 1
    print("SMOKE-REVIEWCTX-002 " + ("green" if red == 0 else "red: %d finding(s)" % red))
    return 0 if red == 0 else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="SMOKE-REVIEWCTX-001 (the graphs in the store, read only) and, with --host, SMOKE-REVIEWCTX-002 (one real review step)")
    parser.add_argument("--files", help="a files store (directory)")
    parser.add_argument("--database", help="a PostgreSQL URL (default: MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL)")
    parser.add_argument("--budget", type=int, default=800, help="the budget of the five knowledge graphs (default 800, REQ-RCX-031)")
    parser.add_argument("--host", action="store_true", help="also run SMOKE-REVIEWCTX-002 on the real model of the config")
    parser.add_argument("--question", default="Does gradient descent converge on convex functions?")
    args = parser.parse_args(argv)
    code, model, backend = check_store(args)
    if code != 0 or not args.host:
        return code
    return host_run(model, args)


if __name__ == "__main__":
    sys.exit(main())
