"""Run the real review_abstract skill (MP-light) on the screening sample, question q1. No labels are read here.
  <venv python> screening_run.py [--limit N]     writes screening/local-12b.json (resumable)"""
import argparse, json, os, sys, tempfile, time
WORKTREE = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
_LINK = tempfile.mkdtemp(); os.symlink(WORKTREE, os.path.join(_LINK, "MIA")); sys.path.insert(0, _LINK)
from ollama import Client                                         # noqa: E402
from MIA.core import Core                                         # noqa: E402
from MIA.library import Library                                   # noqa: E402
from MIA.pipeline_model import OllamaModel                        # noqa: E402
S = os.path.expanduser("~/.local/state/mia-live/ctxquality")
a = argparse.ArgumentParser(); a.add_argument("--limit", type=int, default=0); a.add_argument("--review-date", default=""); a.add_argument("--tune-only", action="store_true"); a.add_argument("--out", default="local-12b.json"); a.add_argument("--q", default="q1"); a = a.parse_args()
cfg = json.load(open(os.path.join(WORKTREE, "setup_cfg.example.json"))); cfg.update(json.load(open("/home/maldun/prog/Python/MIA/setup_cfg.json")))
plan = json.load(open(os.path.join(S, "corpus-2022-11", "keywords.json")))["questions"][a.q]
items = json.load(open(os.path.join(S, "screening", "sample.json")))["items"]
out_path = os.path.join(S, "screening", a.out)
if a.tune_only: items = [i for i in items if i.get("split") != "check"]   # the check half of the gold stays unused
done = json.load(open(out_path)) if os.path.exists(out_path) else {}
light = cfg["version_light"]
client = Client(host="http://%s:%s" % (cfg.get("address", "localhost"), cfg.get("port", 11434)))
profiles = {"light": (light, cfg.get("llm_options_light"))}
model = OllamaModel(client, lambda p: profiles.get(p), lambda: profiles["light"], keep_alive=cfg.get("keep_alive"))
wd = tempfile.mkdtemp()
core = Core(os.path.join(WORKTREE, "skills"), Library(os.path.join(WORKTREE, "library"), os.path.join(wd, "user"), os.path.join(wd, "l.sqlite")), wd, model=model)
from MIA.extensions.review import review_models              # noqa: E402
criteria = review_models.criteria_text(plan["criteria"]) + ("\nReview date: %s (criteria about age count back from this date)" % a.review_date if a.review_date else "")
t0 = time.time()
for i, it in enumerate(items[: a.limit or None]):
    if it["id"] in done: continue
    s = time.time()
    r = core.run("review_abstract", {"question": plan["question"], "criteria": criteria, "title": it["title"] or "",
                                     "date": it["year"], "abstract": it["abstract"]}, started_by="command")
    done[it["id"]] = {"status": r.status, "answer": r.answer, "error": getattr(r, "error", None), "seconds": round(time.time() - s, 1)}
    json.dump(done, open(out_path, "w"), indent=1)
    print(i, it["id"][-8:], r.status, str(r.answer)[:120].replace("\n", " "), flush=True)
print("model", light, "total s", round(time.time() - t0))
