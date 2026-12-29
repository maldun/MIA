"""slice 1 builder run on a scratch copy of the store (G-V4.REVIEWCTX): empty graphs, registry, then the builder on the named documents"""
import json, os, sys, time, traceback
REPO = "/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4"
sys.path.insert(0, REPO)
import context_builder as cb, graph_model
from storage import Storage
from storage_files import FileBackend
import ollama

WORK, DOCS = sys.argv[1], os.path.expanduser("~/Documents")
DONE = sys.argv[2:]      # resume: names of documents already built; their graphs stay as they are
S = DOCS + "/skripten/"
SOURCES = {
 "ctx.review": [DOCS + "/mia-reviews/2026-11-29-devops-impact/review-2026-11-29-what-is-the-impact-of-devops-2.md"],  # the owner's choice 2026-12-15; the file without -2 is a 115 byte stub
 "ctx.optimisation": [S + "Optimierung.pdf", S + "nonlin-opt.pdf", S + "Introduction to the Theory of Nonlinear Optimization, Jahn, Springer 2007.pdf"],
 "ctx.signals": [S + "zid_ebooks/A Student's Guide to Fourier Transforms/A Student's Guide to Fourier Transforms.pdf", S + "Analysis/fourieranalysis.pdf"],
 "ctx.numerical_analysis": [S + "Numerik Skriptum.pdf", S + "spektral_elements.pdf", S + "PDE-Skriptum.pdf"],
 "ctx.algebra": [S + "Algebra_1+2_skript.pdf", S + "Skriptum_Lineare_Algebra_1.pdf", S + "Skriptum_Lineare_Algebra_2.pdf"],
}
FIELDS = [("optimisation", "optimisation gradient convex minimiser descent Lagrange constraint objective", "ctx.optimisation"),
          ("signals", "signal spectrum filter sampling Fourier transform noise frequency", "ctx.signals"),
          ("numerical_analysis", "convergence stability discretisation quadrature conditioning finite element scheme", "ctx.numerical_analysis"),
          ("algebra", "group ring field module homomorphism vector space matrix eigenvalue", "ctx.algebra")]
NOTE = "registry of REQ-RCX-006; keywords proposed by Claude 2026-12-14, the owner confirms or changes them"

def graph(gid, nodes=(), cats=(), budget=800, desc=""):
    return {"id": gid, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": desc, "categories": list(cats),
            "relations": [], "budget": budget, "nodes": list(nodes), "edges": []}

class Chat:
    NAMES = {"MP-light": "gemma4:12b-it-qat", "MP-full": "gemma4:26b"}
    def __init__(self): self.c = ollama.Client(host="http://localhost:11434", timeout=600)
    def chat(self, messages, schema=None, model="MP-light", options=None):
        o = {k: v for k, v in (options or {}).items() if k != "think"}
        r = self.c.chat(model=self.NAMES[model], messages=messages, format=schema, stream=False, options=o, think=False)
        return {"message": r["message"]["content"], "model": model}

def exists(m, gid):
    try:
        return bool(m.read_graph(gid))
    except Exception:
        return False

def main():
    m = graph_model.GraphModel(Storage(FileBackend(WORK)), author="builder-claude")
    field_cat = [{"id": "field", "name": "field", "fields": [{"name": "name", "label": "the field", "input": "text", "required": True},
        {"name": "keywords", "label": "words that mark a question of the field", "input": "text"},
        {"name": "graph", "label": "the graph to read", "input": "text", "required": True}]}]
    nodes = [{"id": "f0", "data": {"type": "field", "name": "other", "keywords": "", "graph": "ctx.none", "source": NOTE}}]
    nodes += [{"id": "f%d" % (i + 1), "data": {"type": "field", "name": n, "keywords": k, "graph": g, "source": NOTE}} for i, (n, k, g) in enumerate(FIELDS)]
    for g in [graph("ctx.none", desc="no field: the review reads only ctx.review"), graph("ctx.fields", nodes, field_cat, 400, "registry of the fields"),
              *[graph(gid, desc="knowledge for " + gid) for gid in SOURCES]]:
        if DONE and exists(m, g["id"]):
            continue          # resume: the graph exists with what was built
        r = m.save_graph(g); print("create", g["id"], r.saved, r.version, r.rules or r.detail or "", flush=True)
    chat = Chat()
    for gid, files in SOURCES.items():
        for f in files:
            if os.path.basename(f) in DONE:
                continue
            t = time.time()
            try:
                data = open(f, "rb").read()
                graph_now = m.read_graph(gid)
                items = [(n["id"], n["data"].get("name", "")) for n in graph_now["nodes"] if n["data"].get("type") == "item"]
                rec = cb.build(os.path.basename(f), data, chat, "light", graph_items=items)
                after = cb.saved_version({"version": 1, "header": {"categories": graph_now["categories"], "relations": graph_now["relations"]},
                    "nodes": graph_now["nodes"], "edges": graph_now["edges"]}, rec, "c%d" % int(t))
                res = m.save_graph({**graph_now, **after["header"], "nodes": after["nodes"], "edges": after["edges"]})
                print("built", gid, os.path.basename(f), "proposals", len(rec["proposals"]), "saved", res.saved, res.version, res.rules or res.detail or "",
                      "%ds" % (time.time() - t), flush=True)
            except Exception as e:
                print("FAILED", gid, os.path.basename(f), type(e).__name__, str(e)[:200], flush=True)
main()
