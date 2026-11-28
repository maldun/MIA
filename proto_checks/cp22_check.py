"""PROTOTYPE round 05 CP22 checks (not protected tests): graphs of kinds the editor cannot change (FR-72, FR-73, OC-9 of G-V4.EDIT; D-404, D-602).
A context graph (a known kind without an editable profile) and a graph of a kind the program does not know are drawn, and every write sent anyway is
refused with the kind named, nothing written. Run: python proto_checks/cp22_check.py"""
import copy, os, sys, tempfile, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
import accounts, graph_model, graph_proto_app
from storage import Storage
from storage_files import FileBackend
from proto_checks.make_sample_store import populate
from proto_checks.cp22_check_fixtures import ctx, put_unknown

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

ORIGIN = {"Origin": "http://127.0.0.1:8801"}
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s")); populate(be)
saved = graph_model.GraphModel(Storage(be), author="cp22").save_graph(ctx("ctx.one"))
second = copy.deepcopy(ctx("ctx.one")); second["nodes"][0]["data"]["text"] = "water boils at 100 C at sea level"
saved2 = graph_model.GraphModel(Storage(be), author="cp22").save_graph(second)
put_unknown(be, "odd.plan", "plan", 2)
acc = Storage(FileBackend(os.path.join(tmp, "a")))
accounts.create(acc, "owner", "secret", "cp22")
app = graph_proto_app.create_app(be, acc)
o = app.test_client()
o.post("/api/login", json={"user": "owner", "password": "secret"}, headers=ORIGIN)
check("fixture: the context graph is stored in two versions", saved.saved and saved2.saved and saved2.version == 2, str(saved2))

def state(gid):
    """what a refusal must leave as it was: the version list and the record of changes"""
    return o.get("/api/v2/graphs/%s/versions" % gid).get_json(), o.get("/api/v2/graphs/%s/changes" % gid).get_json()

# Given a context graph and a graph of an unknown kind, when they are opened, then they are drawn with their kind
r_ctx, r_odd = o.get("/api/v2/graphs/ctx.one").get_json(), o.get("/api/v2/graphs/odd.plan")
check("a context graph opens with its kind and all its steps", r_ctx["graph"].get("kind") == "context" and len(r_ctx["graph"]["nodes"]) == 2)
check("a graph of an unknown kind opens (read-only in the page) with its kind named", r_odd.status_code == 200 and r_odd.get_json()["graph"].get("kind") == "plan"
      and len(r_odd.get_json()["graph"]["nodes"]) == 2, "%s %s" % (r_odd.status_code, (r_odd.get_json() or {}).get("graph", {}).get("kind")))
kinds = o.get("/api/v2/kinds").get_json()["kinds"]
# round 06 CP28: the context profile is editable now (D-636); the unknown kind still has no entry
check("the kinds answer has no entry for the unknown kind (context: editable since round 06)", kinds["context"]["editable"] is True and "plan" not in kinds)

# When a change of each is sent anyway, then it is refused with the kind named and nothing is written
# round 06 CP28: a context graph kept before round 06 (no categories, no source notes) is refused by the rules, naming them; restore as well
before = state("ctx.one")
graph = o.get("/api/v2/graphs/ctx.one").get_json()["graph"]
kept = o.put("/api/v2/graphs/ctx.one", json={"graph": {"nodes": graph["nodes"], "edges": graph["edges"]}, "expected_version": 2}, headers=ORIGIN)
check("FR-72 (round 06) a change of a context graph without categories is refused naming the rules", kept.status_code == 422 and kept.get_json()["rules"][0]["rule"] == "category", str(kept.get_json()))
restored = o.post("/api/v2/graphs/ctx.one/restore", json={"version": 1}, headers=ORIGIN)
check("FR-73 (round 06) a restore of such a version is refused naming the rules", restored.status_code == 422 and restored.get_json().get("error") == "rules_broken", str(restored.get_json()))
check("nothing was written for the context graph", state("ctx.one") == before)
for gid, code, kind in (("odd.plan", "unknown_kind", "plan"),):
    before = state(gid)
    graph = o.get("/api/v2/graphs/%s" % gid).get_json()["graph"]
    changed = copy.deepcopy(graph); changed["nodes"][0]["data"]["text"] = "changed"
    kept = o.put("/api/v2/graphs/%s" % gid, json={"graph": {"nodes": changed["nodes"], "edges": changed["edges"]}, "expected_version": 2}, headers=ORIGIN)
    body = kept.get_json()
    check("FR-72 a change of a %s graph is refused: 422 %s naming the kind" % (kind, code),
          kept.status_code == 422 and body.get("error") == code and body.get("kind") == kind, "%s %s" % (kept.status_code, body))
    if code == "not_editable":      # no kind is not editable since round 06; kept for a later kind without an editable profile
        check("FR-72 the refusal of a context graph gives the reason the page shows (D-602)", "G-V4.CONTEXT" in (body.get("reason") or ""), str(body))
    restored = o.post("/api/v2/graphs/%s/restore" % gid, json={"version": 1}, headers=ORIGIN)
    body = restored.get_json()
    check("FR-73 a restore of a %s graph is refused: 422 %s naming the kind" % (kind, code),
          restored.status_code == 422 and body.get("error") == code and body.get("kind") == kind, "%s %s" % (restored.status_code, body))
    check("nothing was written for the %s graph (versions and record of changes as before)" % kind, state(gid) == before)

# Regression: a workflow graph is still kept, and the check route still answers the context rules for a context graph (RULES, D-404)
cur = o.get("/api/v2/graphs/cp2.multi").get_json()
wf = copy.deepcopy(cur["graph"]); wf["description"] = "changed by cp22"
kept = o.put("/api/v2/graphs/cp2.multi", json={"graph": {"description": wf["description"], "nodes": wf["nodes"], "edges": wf["edges"]}, "expected_version": cur["current"]}, headers=ORIGIN)
check("a workflow graph is still kept as a new version", kept.status_code == 200 and kept.get_json()["changed"] is True, str(kept.get_json()))
checked = o.post("/api/v2/graphs/ctx.one/check", json={"graph": {"nodes": r_ctx["graph"]["nodes"], "edges": r_ctx["graph"]["edges"]}}, headers=ORIGIN)
# round 06 CP27: a context graph kept before round 06 has no categories and no source notes, so the seven rules name exactly those (CP26 finding)
check("the check route still checks a context graph with the context rules", checked.status_code == 200 and [i["rule"] for i in checked.get_json()["rules"]] == ["category", "source_note", "relation"], str(checked.get_json()))

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
