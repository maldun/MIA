"""PROTOTYPE round 06 CP28 checks (not protected tests): one context graph edited with round 05's editor routes (FR-75, AC-1, OC-1 of G-V4.CONTEXT).
The owner's path of AC-1 through the API: open, add a step of a category, change it, connect with a relation, a broken rule named, keep as a new
version, restore the earlier one; the kind guard of CP22 lifts for context and stays for an unknown kind; a copy stays within the kind.
Run: python proto_checks/cp28_check.py"""
import copy, json, os, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
import accounts, graph_context_proto as gc, graph_proto_app
from storage import Storage
from storage_files import FileBackend
from proto_checks.make_sample_store import populate
from proto_checks.cp22_check_fixtures import put_unknown
from proto_checks.cp26_check_fixtures import lookup, other

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

ORIGIN = {"Origin": "http://127.0.0.1:8801"}
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s")); populate(be)
model = gc.ContextGraphModel(Storage(be), author="cp28")
assert model.save_graph(lookup()).saved and model.save_graph(other()).saved and model.save_graph(lookup("ctx.second")).saved
put_unknown(be, "odd.plan", "plan", 2)
acc = Storage(FileBackend(os.path.join(tmp, "a")))
accounts.create(acc, "owner", "secret", "cp28")
accounts.create(acc, "visitor", "secret2", "cp28")
o = graph_proto_app.create_app(be, acc).test_client()
o.post("/api/login", json={"user": "owner", "password": "secret"}, headers=ORIGIN)
U = "/api/v2/graphs/"
def state(gid):
    return o.get(U + gid + "/versions").get_json(), o.get(U + gid + "/changes").get_json()

kinds = o.get("/api/v2/kinds").get_json()["kinds"]
check("the kinds answer marks context editable, its types read from the graph's header", kinds["context"]["editable"] is True and kinds["context"]["types_from"] == "header")
check("the context profile asks a source note of every step and connection, and a relation from the graph's list",
      [f["name"] for f in kinds["context"]["node_fields"]] == ["source"] and [(f["name"], f.get("list")) for f in kinds["context"]["connection_fields"]] == [("relation", "relations"), ("source", None)])
check("an unknown kind still has no entry (its graphs stay read-only)", "plan" not in kinds)

# AC-1: open, add a step of a category, change it, connect with a relation
cur = o.get(U + "ctx.lookup").get_json()
g = copy.deepcopy(cur["graph"])
g["nodes"].append({"id": "c.salt", "data": {"type": "claim", "text": "salt water boils above 100 C", "source": "owner, 2026-11-28"}})
g["edges"].append({"id": "e4", "from": "c.salt", "to": "t.water", "data": {"relation": "about", "source": "owner"}})
g["nodes"][0]["data"]["confidence"] = 0.95
body = lambda graph, **kw: {"graph": {"nodes": graph["nodes"], "edges": graph["edges"]}, **kw}
checked = o.post(U + "ctx.lookup/check", json=body(g), headers=ORIGIN).get_json()
check("the working copy keeps every rule while editing", checked["rules"] == [], str(checked))

# a broken rule is named while editing, and a keep sent anyway is refused with it, nothing written
broken = copy.deepcopy(g); broken["edges"][-1]["data"]["relation"] = "supports"      # supports joins a source to a claim, not a claim to a topic
checked = o.post(U + "ctx.lookup/check", json=body(broken), headers=ORIGIN).get_json()
check("a relation the categories do not allow is named while editing", [(i["rule"], i["parts"]) for i in checked["rules"]] == [("relation", ["e4"])], str(checked))
before = state("ctx.lookup")
kept = o.put(U + "ctx.lookup", json=body(broken, expected_version=1), headers=ORIGIN)
check("a keep that breaks a rule is refused with the rule named (422 rules_broken)", kept.status_code == 422 and kept.get_json()["rules"][0]["rule"] == "relation", str(kept.get_json()))
check("nothing was written", state("ctx.lookup") == before)
nosrc = copy.deepcopy(g); nosrc["nodes"][-1]["data"].pop("source")
kept = o.put(U + "ctx.lookup", json=body(nosrc, expected_version=1), headers=ORIGIN)
check("a step without a source note is refused naming it", kept.status_code == 422 and [(i["rule"], i["parts"]) for i in kept.get_json()["rules"]] == [("source_note", ["c.salt"])], str(kept.get_json()))

# keep as a new version, with the record of changes; the header stays
kept = o.put(U + "ctx.lookup", json=body(g, expected_version=1), headers=ORIGIN)
k = kept.get_json()
check("a valid change is kept as version 2", kept.status_code == 200 and k["version"] == 2 and k["changed"] is True, str(k))
v2 = o.get(U + "ctx.lookup").get_json()["graph"]
check("version 2 holds the new step and connection, and the header unchanged", any(n["id"] == "c.salt" for n in v2["nodes"]) and gc.extras(v2) == gc.extras(lookup()))
ch = o.get(U + "ctx.lookup/changes").get_json()
check("the record of changes names the added step, the added connection and the changed step",
      {(e["op"], e["target"]) for e in ch[-1]["entries"]} >= {("add_step", "c.salt"), ("add_connection", "e4"), ("change_step", "c.boil")}, json.dumps(ch[-1]["entries"])[:160])

# a conflict, then restore the earlier version as version 3
conflict = o.put(U + "ctx.lookup", json=body(g, expected_version=1), headers=ORIGIN)
check("a keep on an old version is refused as a conflict (409)", conflict.status_code == 409)
restored = o.post(U + "ctx.lookup/restore", json={"version": 1}, headers=ORIGIN)
r = restored.get_json()
check("restoring version 1 keeps it as version 3", restored.status_code == 200 and r["version"] == 3, str(r))
check("version 3 equals version 1, header included", o.get(U + "ctx.lookup").get_json()["graph"] == o.get(U + "ctx.lookup?version=1").get_json()["graph"])

# only the owner; the kind guard stays for an unknown kind
guest = graph_proto_app.create_app(be, acc).test_client()
guest.post("/api/login", json={"user": "visitor", "password": "secret2"}, headers=ORIGIN)
check("a guest cannot keep a context graph (403)", guest.put(U + "ctx.lookup", json=body(g, expected_version=3), headers=ORIGIN).status_code == 403)
odd = o.put(U + "odd.plan", json={"graph": {"nodes": [], "edges": []}, "expected_version": 2}, headers=ORIGIN)
check("a graph of an unknown kind is still refused: 422 unknown_kind", odd.status_code == 422 and odd.get_json()["error"] == "unknown_kind")

# copy within the kind: into a context graph that has the category, refused into one that lacks it, refused into a workflow graph
cp = o.post(U + "ctx.lookup/copy-step", json={"step": "c.boil", "target": "ctx.second", "name": "c.boil2"}, headers=ORIGIN)
check("a step is copied into a context graph that has its category", cp.status_code == 200 and cp.get_json()["version"] == 2, str(cp.get_json()))
cp = o.post(U + "ctx.lookup/copy-step", json={"step": "c.boil", "target": "ctx.other"}, headers=ORIGIN)
check("a step is not copied into a context graph without its category: the category rule is named",
      cp.status_code == 422 and cp.get_json()["rules"][0]["rule"] == "category", str(cp.get_json()))
cp = o.post(U + "ctx.lookup/copy-step", json={"step": "c.boil", "target": "cp2.multi"}, headers=ORIGIN)
check("a step is not copied into a workflow graph (kinds_differ, both kinds named)",
      cp.status_code == 422 and cp.get_json() == {"error": "kinds_differ", "from_kind": "context", "to_kind": "workflow"}, str(cp.get_json()))

# a workflow graph is unchanged by all this
wf = o.get(U + "cp2.multi").get_json()
kept = o.put(U + "cp2.multi", json={"graph": {"nodes": wf["graph"]["nodes"], "edges": wf["graph"]["edges"], "description": "changed by cp28"}, "expected_version": wf["current"]}, headers=ORIGIN)
check("a workflow graph is still kept with the workflow rules", kept.status_code == 200 and kept.get_json()["changed"] is True, str(kept.get_json()))

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
