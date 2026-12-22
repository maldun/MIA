"""
A second agent on the core alone (G-V4.KOKORO, prototype run 01, made real in SEAMS T-06; tests/test_hello_agent.py and TC-KOK-018 check it, FR-112). It is the example of mia_kokoro/README.md and imports
the package mia_kokoro only: no Flask, web_app, Communicator, persona, behaviour,
chat, speech or voice. The model is scripted, the store is a temporary folder of files. It does six things and prints what it did:
  (a) runs one stored workflow graph, (b) changes and versions a graph and shows one rule break refused, (c) builds a context graph from one short document
  (proposals only), (d) confirms one item and reads it back, (e) evaluates one workflow on three dev cases with the harness, (f) opens the store.
Run: /home/maldun/prog/Python/venvs/mia312/bin/python prototype/hello_agent.py
"""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)          # the folder that holds the package mia_kokoro

from mia_kokoro import agent_registry, harness, kokoro_setup, pipeline_graph      # noqa: E402
from mia_kokoro.graph_edit import Refused                                          # noqa: E402
from mia_kokoro.storage import TableSet                                            # noqa: E402

DOC = b"Hello Agent stores notes. Hello Agent is built on the core."


class ScriptedModel:
    """answers by the shape of the request, as a real model would answer its schema; keeps every call"""

    def __init__(self):
        self.calls = []

    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        self.calls.append({"profile": profile, "model": model, "schema": sorted((schema or {}).get("properties", {}))})
        props = (schema or {}).get("properties", {})
        if "entities" in props:
            return json.dumps({"entities": [{"name": "Hello Agent", "quote": "Hello Agent stores notes."}], "relations": []})
        if "definitions" in props:
            return json.dumps({"definitions": [], "facts": []})
        if "verdict" in props:
            return json.dumps({"verdict": "supported", "reason": "the scripted checker agrees", "confidence": 0.9})
        raise AssertionError("no scripted reply for %r" % (sorted(props),))


def say(label, text):
    print("%-4s %s" % (label, text))


def store_graph(services, skill_name):
    """the skill's pipeline converted to a workflow graph and saved as `<pipeline>@<version>`, which is the graph `core.run` then runs"""
    skill = services.core.skills.get(skill_name)
    pipeline = services.library.resolve(skill["pipeline"], "pipeline")
    nodes = {name: services.library.resolve(name, "node", allow_draft=True) for name, _version in services.library.nodes}
    found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, skill["budget"]["seconds"])
    graph = pipeline_graph.bind_skill(found["graph"], nodes, skill)
    saved = services.graphs.save_graph(graph)
    return graph["id"], saved.version, "saved" if saved.saved else "refused %s" % (saved.rules,)


def main():
    work = tempfile.mkdtemp(prefix="hello-agent-")
    notes = TableSet("hello", {"notes": {"versioned": True, "deletable": True}}, lambda table, doc: None if "text" in doc else {"rule": "schema", "detail": "text"})
    model = ScriptedModel()
    # (f) opens the store: the core's tables and the agent's own one, no table of MIA
    s = kokoro_setup.build({"data_dir": work, "root": work, "skills_dir": os.path.join(ROOT, "skills"), "library_dir": os.path.join(ROOT, "library")},
                           model=model, tables=[notes], parts=[agent_registry.AgentParts("hello")])      # its own table and parts; no check of access: nobody logs in here
    s.store.put("notes", "n1", {"text": "the agent's own table"}, "hello")
    tables = sorted(s.store.tables)
    say("(f)", "store opened at %s; %d tables, the agent's own 'notes' %s, MIA's 'votes' %s; note read back: %r" % (
        s.settings["data_dir"], len(tables), "present" if "notes" in tables else "MISSING", "absent" if "votes" not in tables else "PRESENT",
        s.store.get("notes", "n1")["doc"]["text"]))

    # (a) one stored workflow graph runs
    graph_id, version, status = store_graph(s, "verify_claim")
    result = s.core.run("verify_claim", {"claim": "Hello Agent runs stored graphs.", "evidence": ""}, started_by="command")
    logged = next(r for r in s.core.run_log.read() if r.get("id") == result.run_id)
    say("(a)", "graph %s version %s stored (%s); run %s: %s, from the stored graph %s@%s, verdict %r, model calls so far %d" % (
        graph_id, version, status, result.run_id, result.status, logged.get("graph"), logged.get("graph_version"),
        result.answer["verdict"], len(model.calls)))

    # (b) a change is a new version with its record; a rule break is refused and writes nothing
    stored = s.reader.read_graph(graph_id)
    changed = dict(stored["graph"], description="changed by Hello Agent")
    kept = s.writer.save(graph_id, {"graph": changed, "expected_version": stored["current"]}, "hello")
    broken = dict(changed, edges=changed["edges"] + [{"id": "bad", "from": "nowhere", "to": changed["nodes"][0]["id"], "data": {}}])
    try:
        s.writer.save(graph_id, {"graph": broken, "expected_version": kept["version"]}, "hello")
        refused = "NOT refused"
    except Refused as err:
        refused = "refused %s: %s" % (err.code, [r["rule"] for r in err.fields.get("rules", [])])
    log = s.reader.changes(graph_id)
    say("(b)", "saved as version %s (%d entry in the record, kinds %s); a broken copy was %s; versions now %d" % (
        kept["version"], kept["entries"], [c["kind"] for c in log], refused, len(s.reader.versions(graph_id))))

    # (c) a context graph from one short document, proposals only
    s.graphs.save_graph({"id": "ctx.hello", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "what Hello Agent knows",
                         "categories": [], "relations": [], "nodes": [], "edges": []})
    run = s.builder_runs.start("hello.txt", DOC, "ctx.hello", "light", "hello")
    for _ in range(200):
        state = s.builder_runs.result(run)
        if state["state"] != "running":
            break
        import time
        time.sleep(0.05)
    context = s.reader.read_graph("ctx.hello")["graph"]
    items = [n for n in context["nodes"] if n["data"].get("type") == "item"]
    say("(c)", "build %s: %s; %d proposed item(s) %s, every one marked proposed: %s" % (
        run[:8], state["state"] + (" " + state.get("error", "") if state["state"] == "failed" else ""), len(items), [n["data"]["name"] for n in items],
        all("proposed" in n["data"] for n in items)))

    # (d) one item is confirmed (the mark goes), and only the confirmed one is read back
    descriptor = {"graph": "ctx.hello"}
    before = s.read_context(descriptor, "what does Hello Agent store?")
    mark = items[0]
    body = dict(context, nodes=[dict(n, data={k: v for k, v in n["data"].items() if k != "proposed"}) if n["id"] == mark["id"] else n for n in context["nodes"]])
    confirmed = s.writer.save("ctx.hello", {"graph": body, "expected_version": s.reader.read_graph("ctx.hello")["current"]}, "hello")
    after = s.read_context(descriptor, "what does Hello Agent store?")
    say("(d)", "read before confirming: %d item(s); confirmed %s as version %s; read after: %d item(s): %s" % (
        before["event"]["items"], mark["data"]["name"], confirmed["version"], after["event"]["items"], after["text"].replace("\n", " | ")))

    # (e) one workflow on three dev cases with the harness
    cases = [{"id": "c%d" % i, "tags": [], "input": {"claim": "Hello Agent claim number %d." % i, "evidence": ""}, "expect": "pass"} for i in (1, 2, 3)]
    suite = harness.Suite("hello_dev", "verdicts on three dev cases", {"kind": "pipeline", "skill": "verify_claim"}, cases)
    run_ = s.harness.run(suite, variant={"name": "default"}, repeats=1)
    status = [r.get("status") for r in run_.records]
    say("(e)", "harness ran %d case(s) of %s: statuses %s; model calls in all %d" % (len(run_.records), suite.name, status, len(model.calls)))


if __name__ == "__main__":
    main()
