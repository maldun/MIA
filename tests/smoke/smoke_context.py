"""
Smoke check SMOKE-CONTEXT-001 of G-V4.CONTEXT (REQ-GTB-067, REQ-GTB-069, REQ-GTB-071; D-639 F2, F4; TR-CONTEXT-010): the live store holds
nothing the new rules refuse.

On the target host before the release is started, read only: every stored graph of the store is listed and the current version of each is read
through the Storage layer and the Workflow management (`graph_model.GraphModel.read_graph`). Red when it finds
  - a context graph without categories (none, or an empty list),
  - a step or connection of a context graph without a source note (`data.source` missing or only white space),
  - a `transform` or `master` step of a workflow graph whose `toolbox_id` is empty.
Each graph found is printed with what it breaks; a graph that cannot be read is printed too and makes the check red. Nothing is written: no
`put`, no version, no record of changes (the check calls only list and read operations).

The store: `--files DIR` (a files store, e.g. a copy of one on the branch, plan.md T-07), or `--database URL`, or the database of the deployment:
MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL of the environment (tools/smoke_in_stack.sh passes MIA_DATABASE_URL into its container).
The URL is never printed. Opening a PostgreSQL store applies no schema change when the store is at the release's schema (Deploy's preflight).
Protected: change only through a plan amendment. Run:
  python tests/smoke/smoke_context.py --files DIR
  bash tools/smoke_in_stack.sh --image <MIA image> tests/smoke/smoke_context.py
  (exit 0 = green, 1 = red, 2 = cannot run)
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, os.path.join(REPO, "tests", "helpers")):
    sys.path.insert(0, path)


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


def what_it_breaks(graph):
    """the findings of one read graph, as short texts"""
    found = []
    if graph.get("kind") == "context":
        if not graph.get("categories"):
            found.append("no categories")
        for item in graph.get("nodes", []) + graph.get("edges", []):
            if blank((item.get("data") or {}).get("source")):
                found.append("no source note on %s" % item.get("id"))
    elif graph.get("kind", "workflow") == "workflow":
        for node in graph.get("nodes", []):
            data = node.get("data") or {}
            if data.get("type") in ("transform", "master") and data.get("toolbox_id") == "":
                found.append("empty toolbox_id on %s" % node.get("id"))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description="SMOKE-CONTEXT-001: the store holds nothing the rules of G-V4.CONTEXT refuse (read only)")
    parser.add_argument("--files", help="a files store (directory)")
    parser.add_argument("--database", help="a PostgreSQL URL (default: MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL)")
    args = parser.parse_args(argv)
    backend, name = open_store(args)
    if backend is None:
        print("cannot run: " + name)
        return 2
    import graph_model
    from mia_agent import Storage
    model = graph_model.GraphModel(Storage(backend))
    ids = sorted(backend.ids("graphs"))
    print("store: %s, %d graphs" % (name, len(ids)))
    red = 0
    for gid in ids:
        try:
            graph = model.read_graph(gid)
        except Exception as err:                   # a graph that cannot be read is a finding of its own
            print("%-32s cannot be read: %s" % (gid, err))
            red += 1
            continue
        found = what_it_breaks(graph)
        if found:
            print("%-32s %s: %s" % (gid, graph.get("kind", "workflow"), "; ".join(found)))
            red += 1
    print("SMOKE-CONTEXT-001 " + ("green: nothing found" if red == 0 else "red: %d graph(s) found" % red))
    return 0 if red == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
