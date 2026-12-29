"""
Smoke check SMOKE-BUILDER-001 of G-V4.BUILDER (HR-001, HR-010): a build works on the target.

On the deployed stack with MP-light, one short text is built into a throw-away context graph. It uses the shared Ollama server for one document:
tell the running sessions first (CLAUDE.md), the check never starts a model run before its other conditions hold.
  1. a throw-away context graph `smoke.builder-<random>` is made in the store of the running app (the database of MIA_SMOKE_DATABASE_URL or
     MIA_DATABASE_URL, or `--files DIR`, as SMOKE-CONTEXT-001; the living MVP `mia-live` keeps a files store in its data volume);
  2. the command's code (tools/build_context.py, Session.build: login, post, wait for the run) builds one short text into it with MP-light;
  3. green: the run is `done`, the graph has a new version whose every step and connection carries `proposed` (at least one step), the record's
     `unmeasured` is EXPECTED_UNMEASURED, and the version of every other graph is what it was before;
  4. the throw-away graph stays: the store refuses to delete a graph (`immutable`), so the check prints its id for the owner and writes nothing else.
The owner's login: MIA_USER and MIA_PASSWORD, only through the environment (never printed, never in the arguments).

On the living MVP the check goes to the https front, https://localhost:8687 (the default of `--url`, A-318). Other addresses do not work there:
  - http://mia:8585 is refused with `bad_origin`: the command sends the URL's own origin, and the app allows no origin with the service name;
  - http://127.0.0.1:8686 is refused at the login with `insecure_channel` (REQ-API-008): through the published port the request is not from this machine.
The front's certificate comes from Caddy's local CA, so SSL_CERT_FILE names its root certificate:
  podman exec mia-live_https_1 cat /data/caddy/pki/authorities/local/root.crt > CHECKOUT/caddy-root.crt
CHECKOUT is an export of the commit (`git archive`, without any `.env`, readable for all: chmod a+rX), IMAGE the image of `mia-live_mia_1`, VOLUME the
data volume of the living MVP. Protected: change only through a plan amendment. Run (one command; MIA_USER and MIA_PASSWORD exported before):
  podman run --rm --init --user 1000:1000 --network host -v CHECKOUT:/work:ro,z -v VOLUME:/data -w /work
    -e PYTHONDONTWRITEBYTECODE=1 -e SSL_CERT_FILE=/work/caddy-root.crt -e MIA_USER -e MIA_PASSWORD
    --entrypoint python IMAGE tests/smoke/smoke_builder.py --files /data/db
  (exit 0 = green, 1 = red, 2 = cannot run)
"""
import argparse
import os
import sys
import tempfile
import urllib.error
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (REPO, os.path.join(REPO, "tools"), os.path.join(REPO, "tests", "helpers"), HERE):
    sys.path.insert(0, path)

# D-882 (eval-spec.md: sample A not reproduced) leaves definitions and facts unmeasured on MP-light; D-943 corrected the scenario, which said empty.
EXPECTED_UNMEASURED = ["definitions and facts"]
TEXT = "Peer review checks a paper before it is published. A citation is a reference to a source.\n"


def cannot_run(reason):
    print("cannot run: " + reason)
    return 2


def versions(model, ids):
    return {gid: model.graph_versions(gid)[-1]["version"] for gid in ids}


def main(argv=None):
    parser = argparse.ArgumentParser(description="SMOKE-BUILDER-001: one short text built on the deployed stack")
    parser.add_argument("--url", default="https://localhost:8687", help="the web app as the check reaches it (default: the https front of the living MVP; its local CA through SSL_CERT_FILE)")
    parser.add_argument("--files", help="a files store (directory)")
    parser.add_argument("--database", help="a PostgreSQL URL (default: MIA_SMOKE_DATABASE_URL or MIA_DATABASE_URL)")
    args = parser.parse_args(argv)
    user, password = os.environ.get("MIA_USER"), os.environ.get("MIA_PASSWORD")
    if not (user and password):
        return cannot_run("no login: set MIA_USER and MIA_PASSWORD to the owner's")
    from smoke_context import open_store
    backend, how = open_store(args)
    if backend is None:
        return cannot_run(how)
    try:
        urllib.request.urlopen(args.url.rstrip("/") + "/", timeout=10)
    except urllib.error.HTTPError:
        pass                                                      # it answers: any status is an answer
    except Exception as err:                                      # the stack does not answer: the check cannot run
        return cannot_run("the web app at %s does not answer: %s" % (args.url, type(err).__name__))
    import build_context
    import graph_model
    from mia_agent import Storage
    model = graph_model.GraphModel(Storage(backend), "smoke-builder")
    before = versions(model, sorted(backend.ids("graphs")))
    graph_id = "smoke.builder-" + uuid.uuid4().hex[:8]
    made = model.save_graph({"id": graph_id, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "SMOKE-BUILDER-001, throw-away",
                             "nodes": [], "edges": []})
    if not made.saved:
        return cannot_run("the throw-away graph was refused: %s" % (made.rules or made.detail))
    red, record = [], None
    try:
        folder = tempfile.mkdtemp(prefix="smoke-builder-")
        path = os.path.join(folder, "smoke.md")
        with open(path, "w") as f:
            f.write(TEXT)
        session = build_context.Session(args.url)
        session.login(user, password)
        record = session.build(path, graph_id, "light")           # raises Refused unless the run ends `done`
        graph = model.read_graph(graph_id)
        parts = graph["nodes"] + graph["edges"]
        print("run done: %d proposals, %d refused; %d steps, %d connections saved; unmeasured %s"
              % (len(record["proposals"]), len(record["refused"]), len(graph["nodes"]), len(graph["edges"]), record["unmeasured"]))
        if not graph["nodes"]:
            red.append("the new version holds no step")
        red += ["%s is not marked proposed" % p["id"] for p in parts if not (p.get("data") or {}).get("proposed")]
        if record["unmeasured"] != EXPECTED_UNMEASURED:
            red.append("unmeasured is %s, expected %s" % (record["unmeasured"], EXPECTED_UNMEASURED))
        if record["model"] != "MP-light":
            red.append("the run used %s, not MP-light" % record["model"])
    except build_context.Refused as err:
        red.append("the build ended with: %s" % err)
    finally:
        other = {g: v for g, v in versions(model, sorted(backend.ids("graphs"))).items() if g != graph_id}
    if other != before:
        red.append("another graph changed: %s" % sorted(g for g in set(other) | set(before) if other.get(g) != before.get(g)))
    print("throw-away graph left in the store: " + graph_id)
    for line in red:
        print("red: " + line)
    print("SMOKE-BUILDER-001 " + ("green" if not red else "red"))
    return 0 if not red else 1


if __name__ == "__main__":
    sys.exit(main())
