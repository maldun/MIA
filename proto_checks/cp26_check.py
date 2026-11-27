"""PROTOTYPE round 06 CP26 checks (not protected tests): the header of a context graph (D-632, D-633; FR-75, OC-1 of G-V4.CONTEXT).
Categories, relations and budget are kept in the header and read back unchanged; a category's JSON schema is derived from its CP21 field list and
feeds the store's node check; the workflow field lists give the same answers as TYPE_SCHEMAS on a sample. Run: python proto_checks/cp26_check.py"""
import copy, json, os, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
import graph_context_proto as gc, graph_model, graph_profiles_proto, graph_tables
from storage import Storage
from storage_files import FileBackend
from proto_checks.cp26_check_fixtures import lookup
from proto_checks.cp22_check_fixtures import ctx

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

# 1. one description: the workflow field lists of the profile, turned into schemas, against TYPE_SCHEMAS
derived = {t["type"]: gc.fields_to_schema(t["type"], t["fields"], t.get("need_one_of"), closed=t.get("closed", False))
           for t in graph_profiles_proto.PROFILES["workflow"]["node_types"]}
SAMPLES = [
    {"type": "data"}, {"type": "data", "value": [1, "x"]}, {"type": "data", "parameters": {"a": 1}}, {"type": "data", "parameters": 3}, {"type": "data", "extra": 1},
    {"type": "transform", "toolbox_id": "t"}, {"type": "transform"}, {"type": "transform", "toolbox_id": ""}, {"type": "transform", "toolbox_id": 5},
    {"type": "transform", "toolbox_id": "t", "x": 1},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1}}, {"type": "master", "toolbox_id": "c", "stop": {}}, {"type": "master", "toolbox_id": "c"},
    {"type": "master", "toolbox_id": "c", "stop": {"max_seconds": 0.5}}, {"type": "master", "toolbox_id": "c", "stop": {"max_seconds": 0}},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 0}}, {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1.5}},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1}, "task": {"goal": "x"}},
    {"type": "master", "toolbox_id": "c", "stop": {"max_repetitions": 1, "other": 2}}, {"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}},
]
def answer(schemas, data):
    return graph_tables.check_record("graph_nodes", {"id": "g/n", "data": data}, categories=schemas) is None
differ = [(d, answer(graph_tables.TYPE_SCHEMAS, d), answer(derived, d)) for d in SAMPLES if answer(graph_tables.TYPE_SCHEMAS, d) != answer(derived, d)]
for d, product, ours in differ:
    print("   differs: %s  TYPE_SCHEMAS %s, from the field list %s" % (json.dumps(d), "accepts" if product else "refuses", "accepts" if ours else "refuses"))
print("   finding: %d of %d samples differ between the workflow field lists and TYPE_SCHEMAS (before closing the types and adding `task`: 4)" % (len(differ), len(SAMPLES)))
only_empty = all(not ours and product and any(v == "" for v in d.values()) for d, product, ours in differ)
check("D-633 the workflow field lists agree with TYPE_SCHEMAS except where a required text is left empty (the form is stricter: an empty tool)", only_empty and len(differ) <= 2, "%d differ" % len(differ))

# 2. the header extras are kept and read back unchanged, versioned with the graph
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s"))
model = gc.ContextGraphModel(Storage(be), author="cp26")
saved = model.save_graph(lookup())
back = model.read_graph("ctx.lookup")
check("a context graph with categories, relations and budget is kept as version 1", saved.saved and saved.version == 1, str(saved))
check("its categories, relations and budget are read back unchanged", gc.extras(back) == gc.extras(lookup()), json.dumps(gc.extras(back))[:120])
check("its steps and connections are read back unchanged", back["nodes"] == lookup()["nodes"] and back["edges"] == lookup()["edges"])
changed = copy.deepcopy(back); changed["categories"][0]["fields"].append({"name": "note", "label": "note", "input": "text"})
saved2 = model.save_graph(changed)
check("a change of a category alone is a new version", saved2.saved and saved2.version == 2, str(saved2))
check("version 1 still reads with the categories it was kept with", gc.extras(model.read_graph("ctx.lookup", 1)) == gc.extras(lookup()))
check("an unchanged graph writes nothing", model.save_graph(changed).version == 2)

# 3. the product's save path drops the extras (why the IF-301 amendment is needed)
plain = graph_model.GraphModel(Storage(be), author="cp26").save_graph(lookup("ctx.plain"))
head = be.read_all("graphs", "ctx.plain")[-1]["doc"]["data"] if hasattr(be, "read_all") else Storage(be).get("graphs", "ctx.plain")["doc"]["data"]
check("finding: the product's GraphModel keeps the graph but drops categories, relations and budget", plain.saved and not any(k in head for k in gc.EXTRAS), ", ".join(sorted(head)))

# 4. the store's node check fed from the header: a node that does not match its category is refused before anything is written
bad = lookup("ctx.bad"); bad["nodes"][0]["data"]["text"] = ""
nodes, edges = model._scoped(bad)
refused = model._first_refusal(bad, "context", nodes, edges)
check("the store check of a context node uses the categories of its header (empty required text refused)",
      refused is not None and refused.rule == "schema_break", str(refused))
bad2 = lookup("ctx.bad2"); bad2["nodes"][2]["data"]["medium"] = "radio"
nodes, edges = model._scoped(bad2)
r2 = model._first_refusal(bad2, "context", nodes, edges)
check("a choice outside its options is refused by the store check", r2 is not None and r2.rule == "schema_break", str(r2))
bad3 = lookup("ctx.bad3"); bad3["nodes"][0]["data"]["type"] = "rumour"
nodes, edges = model._scoped(bad3)
r3 = model._first_refusal(bad3, "context", nodes, edges)
check("a category not in the header is refused by the store check as unknown_type", r3 is not None and r3.rule == "unknown_type", str(r3))
extra = lookup("ctx.extra"); extra["nodes"][1]["data"]["remark"] = "free text"
nodes, edges = model._scoped(extra)
check("a context node may carry fields its category does not name (open; edited as 'other' text)", model._first_refusal(extra, "context", nodes, edges) is None)
check("nothing was written for the refused graphs", not any(i in Storage(be).ids("graphs") for i in ("ctx.bad", "ctx.bad2", "ctx.bad3")))

# 5. headers that are not well formed are refused as schema_break naming the part
for name, mutate, detail in (("categories not a list", lambda g: g.update(categories={}), "categories"),
                             ("two categories with one ID", lambda g: g["categories"].append(copy.deepcopy(g["categories"][0])), "categories"),
                             ("a field with an unknown input", lambda g: g["categories"][0]["fields"].append({"name": "x", "input": "colour"}), "categories.claim"),
                             ("a relation naming a category that is not there", lambda g: g["relations"].append({"name": "cites", "from": ["claim"], "to": ["paper"]}), "relations")):
    g = lookup("ctx.h"); mutate(g)
    r = model.save_graph(g)
    check("a header with %s is refused: schema_break %s" % (name, detail), not r.saved and r.rule == "schema_break" and r.detail == detail, str(r))

# 6. a context graph kept before this round (no categories in its header) is read with an empty list: every node then breaks the category rule
graph_model.GraphModel(Storage(be), author="cp26").save_graph(ctx("ctx.old"))
old = model.read_graph("ctx.old")
check("finding: a context graph kept without categories reads with none, and every step breaks the category rule",
      "categories" not in old and [i["rule"] for i in gc.report(old)][:1] == ["category"], str([i["rule"] for i in gc.report(old)]))

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
