"""PROTOTYPE round 06 CP29 checks (not protected tests): the category list itself (D-632; FR-75, OC-1 of G-V4.CONTEXT).
Categories, relations and budget are changed in the working copy and kept with the graph as a new version; a change that leaves steps or
connections invalid is refused naming them; a header that is not well formed is refused naming the part. Run: python proto_checks/cp29_check.py"""
import copy, json, os, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
import accounts, graph_context_proto as gc, graph_proto_app
from storage import Storage
from storage_files import FileBackend
from proto_checks.cp26_check_fixtures import lookup

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

ORIGIN = {"Origin": "http://127.0.0.1:8801"}
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s"))
assert gc.ContextGraphModel(Storage(be), author="cp29").save_graph(lookup()).saved
acc = Storage(FileBackend(os.path.join(tmp, "a")))
accounts.create(acc, "owner", "secret", "cp29")
o = graph_proto_app.create_app(be, acc).test_client()
o.post("/api/login", json={"user": "owner", "password": "secret"}, headers=ORIGIN)
U = "/api/v2/graphs/ctx.lookup"
def current():
    r = o.get(U).get_json(); return r["graph"], r["current"]
def keep(graph, version, **header):
    body = {"graph": {"nodes": graph["nodes"], "edges": graph["edges"], **{k: graph[k] for k in gc.EXTRAS if k in graph}, **header}, "expected_version": version}
    r = o.put(U, json=body, headers=ORIGIN); return r.status_code, r.get_json()
def check_route(graph):
    return [(i["rule"], i["parts"]) for i in o.post(U + "/check", json={"graph": {"nodes": graph["nodes"], "edges": graph["edges"],
            **{k: graph[k] for k in gc.EXTRAS if k in graph}}}, headers=ORIGIN).get_json()["rules"]]

# a new category and a step of it, kept together
g, v = current()
g["categories"].append({"id": "person", "name": "person", "fields": [{"name": "name", "label": "name", "input": "text", "required": True}]})
g["relations"].append({"name": "says", "from": ["person"], "to": ["claim"]})
g["nodes"].append({"id": "p.ada", "data": {"type": "person", "name": "Ada", "source": "owner"}})
g["edges"].append({"id": "e9", "from": "p.ada", "to": "c.boil", "data": {"relation": "says", "source": "owner"}})
check("a new category, relation and a step of it keep every rule while editing", check_route(g) == [], str(check_route(g)))
code, body = keep(g, v)
check("they are kept together as a new version", code == 200 and body["version"] == v + 1, str(body))
g2, v2 = current()
check("the new version holds the new category and relation", any(c["id"] == "person" for c in g2["categories"]) and any(r["name"] == "says" for r in g2["relations"]))
ch = o.get(U + "/changes").get_json()[-1]
check("finding: the record of changes names the step and connection added, but not the category or relation added",
      {e["op"] for e in ch["entries"]} == {"add_step", "add_connection"}, json.dumps([(e["op"], e["target"]) for e in ch["entries"]]))

# a header-only change is a version without any entry in the record
g3 = copy.deepcopy(g2); g3["budget"] = 1200
code, body = keep(g3, v2)
check("a change of the budget alone is kept as a new version", code == 200 and body["version"] == v2 + 1, str(body))
check("finding: that version has no entry in the record of changes (it cannot be played back or explained)", body["entries"] == 0, str(body))
g4, v4 = current()

# changes that leave items invalid are named while editing and refused on keep, nothing written
before = o.get(U + "/versions").get_json()
req = copy.deepcopy(g4); next(c for c in req["categories"] if c["id"] == "claim")["fields"][1]["required"] = True     # confidence required; c.freeze has none
check("a field made required names every step that lacks it", check_route(req) == [("category", ["c.freeze"])], str(check_route(req)))
code, body = keep(req, v4)
check("... and the keep is refused naming the category rule", code == 422 and body["rules"][0]["parts"] == ["c.freeze"], str(body))
gone = copy.deepcopy(g4); gone["categories"] = [c for c in gone["categories"] if c["id"] != "topic"]
check("removing a category still in use names its steps (and its relation rows are left to the header check)", check_route(gone) == [("category", ["t.water"])], str(check_route(gone)))
code, body = keep(gone, v4)
check("... and the keep is refused", code == 422, str(body))
narrow = copy.deepcopy(g4); next(r for r in narrow["relations"] if r["name"] == "supports")["from"] = ["person"]
check("narrowing a relation names the connections it no longer allows", check_route(narrow) == [("relation", ["e1"])], str(check_route(narrow)))
budget = copy.deepcopy(g4); budget["budget"] = 0
check("a budget of 0 is named", check_route(budget) == [("budget", ["budget"])])
check("nothing was written by the refused keeps", o.get(U + "/versions").get_json() == before)

# a category removed together with everything that uses it is kept
clean = copy.deepcopy(g4)
clean["categories"] = [c for c in clean["categories"] if c["id"] != "topic"]
clean["relations"] = [r for r in clean["relations"] if "topic" not in r["from"] + r["to"]]
clean["nodes"] = [n for n in clean["nodes"] if n["id"] != "t.water"]
clean["edges"] = [e for e in clean["edges"] if "t.water" not in (e["from"], e["to"])]
code, body = keep(clean, v4)
check("a category removed together with its steps, connections and relation is kept", code == 200, str(body))

# a header that is not well formed: named on keep as schema_break of the part; while editing, only through the steps it leaves without a category
g5, v5 = current()
bad = copy.deepcopy(g5); bad["categories"][0]["fields"].append({"name": "x", "input": "colour"})
code, body = keep(bad, v5)
check("finding: a header with a field of unknown input is refused on keep, but named only through its steps (the rules run before the header check)",
      code == 422 and body.get("error") == "rules_broken" and [(i["rule"], i["parts"]) for i in body["rules"]] == [("category", ["c.boil", "c.freeze"])], str(body))
check("finding: while editing, the same header is named only through its steps (category), not as a header problem", check_route(bad) == [("category", ["c.boil", "c.freeze"])], str(check_route(bad)))
dangling = copy.deepcopy(g5); dangling["relations"].append({"name": "cites", "from": ["claim"], "to": ["paper"]})
code, body = keep(dangling, v5)
check("a relation naming a category that is not there is refused on keep (schema_break relations)", code == 422 and body.get("detail") == "relations", str(body))
check("... and is not named at all while editing (finding: the check route lacks the header check)", check_route(dangling) == [], str(check_route(dangling)))

# restore brings the old categories back with the old steps (versioned together)
r = o.post(U + "/restore", json={"version": 1}, headers=ORIGIN).get_json()
g6, _ = current()
check("restoring version 1 brings back its categories with its steps", gc.extras(g6) == gc.extras(lookup()) and len(g6["nodes"]) == 4, str(r))

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
