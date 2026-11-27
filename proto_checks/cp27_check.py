"""PROTOTYPE round 06 CP27 checks (not protected tests): the rule set of the context kind (D-634; FR-75, OC-1 of G-V4.CONTEXT).
Seven rules in one fixed order, each broken rule named with its parts; a graph that keeps them all has an empty report; the check route and the save
path ask the same rules; the kinds answer lists them. Run: python proto_checks/cp27_check.py"""
import copy, os, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
import accounts, graph_context_proto as gc, graph_proto_app, graph_rules_proto
from storage import Storage
from storage_files import FileBackend
from proto_checks.cp26_check_fixtures import lookup

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

def rules(graph):
    return [(i["rule"], i["parts"]) for i in graph_rules_proto.rule_report(graph)]

check("a context graph that keeps all seven rules has an empty report", rules(lookup()) == [], str(rules(lookup())))

# Given one rule broken at a time, then exactly that rule is named with the part that breaks it
def broken(mutate):
    g = lookup(); mutate(g); return rules(g)
CASES = [
    ("step_identity", lambda g: g["nodes"].append(copy.deepcopy(g["nodes"][0])), ["c.boil"]),
    ("connection_endpoints", lambda g: g["edges"].append({"id": "e9", "from": "s.gone", "to": "c.boil", "data": {"relation": "supports", "source": "x"}}), ["e9"]),
    ("duplicate_connection", lambda g: g["edges"].append({**copy.deepcopy(g["edges"][0]), "id": "e1b"}), None),
    ("category", lambda g: g["nodes"][3]["data"].update(type="place"), ["t.water"]),
    ("category", lambda g: g["nodes"][0]["data"].update(confidence=-1), ["c.boil"]),
    ("category", lambda g: g["nodes"][2]["data"].pop("ref"), ["s.book"]),
    ("budget", lambda g: g.update(budget=0), ["budget"]),
    ("budget", lambda g: g.update(budget="800"), ["budget"]),
    ("source_note", lambda g: g["nodes"][1]["data"].pop("source"), ["c.freeze"]),
    ("source_note", lambda g: g["edges"][2]["data"].update(source="  "), ["e3"]),
    ("relation", lambda g: g["edges"][0]["data"].update(relation="cites"), ["e1"]),
    ("relation", lambda g: g["edges"][0]["data"].update(relation="about"), ["e1"]),     # about joins claim to topic, not source to claim
    ("relation", lambda g: g["edges"][2]["data"].pop("relation"), ["e3"]),
]
for rule, mutate, parts in CASES:
    got = broken(mutate)
    ok = len(got) == 1 and got[0][0] == rule and (parts is None or got[0][1] == parts)
    check("rule %s alone is named%s" % (rule, "" if parts is None else " with %s" % parts), ok, str(got))

# Given several rules broken, then all are named in the fixed order of D-634
g = lookup(); g["budget"] = -5; g["nodes"][0]["data"].pop("source"); g["edges"][0]["data"]["relation"] = "cites"; g["nodes"][3]["data"]["type"] = "place"
g["edges"].append({"id": "e9", "from": "x", "to": "c.boil", "data": {"relation": "supports", "source": "s"}})
order = [r for r, _ in rules(g)]
check("several broken rules are all named, in the fixed order", order == ["connection_endpoints", "category", "budget", "source_note", "relation"], str(order))
check("no workflow rule beyond 1 to 3 applies (a chain of claims, two writers of a claim, a cycle are kept)",
      rules({**lookup(), "edges": lookup()["edges"] + [{"id": "e4", "from": "c.freeze", "to": "c.boil", "data": {"relation": "x", "source": "s"}}]}) == [("relation", ["e4"])])
cyc = lookup(); cyc["relations"].append({"name": "related", "from": ["claim"], "to": ["claim"]})
cyc["edges"] += [{"id": "r1", "from": "c.boil", "to": "c.freeze", "data": {"relation": "related", "source": "s"}},
                 {"id": "r2", "from": "c.freeze", "to": "c.boil", "data": {"relation": "related", "source": "s"}}]
check("a cycle of related claims keeps every rule (context graphs may relate items both ways)", rules(cyc) == [], str(rules(cyc)))
check("any input gives an answer, never an exception", all(isinstance(graph_rules_proto.rule_report(x), list) for x in
      ({"kind": "context"}, {"kind": "context", "nodes": [None, 3], "edges": "x"}, {"kind": "context", "categories": 5, "nodes": [{"id": "a", "data": {"type": "claim"}}], "edges": []})))
texts = {i["rule"]: i["text"] for i in graph_rules_proto.rule_report(g)}
check("every item carries the text the owner reads", all(texts.values()) and "source note" in texts["source_note"], str(texts)[:120])

# The save path asks the same rules and writes nothing on a refusal; the check route answers them; the kinds answer lists them
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s"))
model = gc.ContextGraphModel(Storage(be), author="cp27")
bad = lookup("ctx.bad"); bad["nodes"][1]["data"].pop("source")
r = model.save_graph(bad)
check("the save path refuses a graph that breaks a rule, naming it, and writes nothing",
      not r.saved and [i["rule"] for i in r.rules] == ["source_note"] and "ctx.bad" not in Storage(be).ids("graphs"), str(r))
check("the save path keeps a graph that keeps every rule", model.save_graph(lookup()).saved)
acc = Storage(FileBackend(os.path.join(tmp, "a")))
accounts.create(acc, "owner", "secret", "cp27")
app = graph_proto_app.create_app(be, acc)
o = app.test_client()
ORIGIN = {"Origin": "http://127.0.0.1:8801"}
o.post("/api/login", json={"user": "owner", "password": "secret"}, headers=ORIGIN)
opened = o.get("/api/v2/graphs/ctx.lookup").get_json()
check("the read route gives the header of a context graph (categories, relations, budget)", gc.extras(opened["graph"]) == gc.extras(lookup()))
sent = copy.deepcopy(opened["graph"]); sent["edges"][0]["data"]["relation"] = "cites"
answer = o.post("/api/v2/graphs/ctx.lookup/check", json={"graph": {"nodes": sent["nodes"], "edges": sent["edges"]}}, headers=ORIGIN).get_json()
check("the check route answers the context rules for the working copy", [i["rule"] for i in answer["rules"]] == ["relation"], str(answer))
hdr = o.post("/api/v2/graphs/ctx.lookup/check", json={"graph": {"nodes": sent["nodes"], "edges": lookup()["edges"], "budget": 0}}, headers=ORIGIN).get_json()
check("the check route checks a header sent with the working copy (CP29 edits it)", [i["rule"] for i in hdr["rules"]] == ["budget"], str(hdr))
kinds = o.get("/api/v2/kinds").get_json()["kinds"]
check("the kinds answer lists the seven rules of the context kind in their order", kinds["context"]["rules"] == list(gc.RULES), str(kinds["context"]["rules"]))

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
