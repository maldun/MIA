"""Throwaway measurement for G-V4.CTXQUALITY S1 (owner 2026-12-20): one review run, without a context graph, on a recorded corpus question, to see
what limits a run and how long it takes before the comparison's review budget is decided (D-1015 held until then).

The review runs unchanged (review_stages.ReviewRun, the skills through the core on MP-light), as tools/measure_review_steps.py does on review_toy:
search is replayed from the corpus (the works recorded for that keyword; an unknown keyword matches by word stems), full texts come from the corpus,
the keywords and criteria are the owner-checked ones in keywords.json, the checkpoint agrees, keyword extension approves nothing. Budget: today's
mode run (cap_factor 10 on the default limits) with the time cap raised to --hours so the counts, not the clock, show the run's natural size.

  <venv python> measure_review_corpus.py --question q4 [--hours 4]

Writes the report and the timings privately to ~/.local/state/mia-live/ctxquality/measure/ (they hold passages of the corpus)."""
import argparse
import json
import os
import statistics
import sys
import tempfile
import time

WORKTREE = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
_LINK = tempfile.mkdtemp()
os.symlink(WORKTREE, os.path.join(_LINK, "MIA"))
sys.path.insert(0, _LINK)

from ollama import Client                                         # noqa: E402
from MIA.core import Core                                         # noqa: E402
from MIA.library import Library                                   # noqa: E402
from MIA.pipeline_model import OllamaModel                        # noqa: E402
from MIA.extensions.review import review_models, review_stages    # noqa: E402
from MIA.extensions.review.review_request import ReviewRequest, Budget              # noqa: E402

CORPUS = os.path.expanduser("~/.local/state/mia-live/ctxquality/corpus-2022-11")
OUT = os.path.expanduser("~/.local/state/mia-live/ctxquality/measure")
CFG_REAL = "/home/maldun/prog/Python/MIA/setup_cfg.json"


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--question", default="q4")
    args.add_argument("--hours", type=float, default=4.0)
    a = args.parse_args()
    cfg = json.load(open(os.path.join(WORKTREE, "setup_cfg.example.json")))
    cfg.update(json.load(open(CFG_REAL)))
    corpus = json.load(open(os.path.join(CORPUS, a.question + ".json"), encoding="utf-8"))
    plan = json.load(open(os.path.join(CORPUS, "keywords.json"), encoding="utf-8"))["questions"][a.question]
    works = corpus["works"]
    by_id = {review_stages.work_id(w): w for w in works}

    light = cfg["version_light"]
    client = Client(host="http://%s:%s" % (cfg.get("address", "localhost"), cfg.get("port", 11434)))
    profiles = {"light": (light, cfg.get("llm_options_light"))}
    model = OllamaModel(client, lambda p: profiles.get(p), lambda: profiles["light"], keep_alive=cfg.get("keep_alive"))
    calls, plain_chat = [], model.chat

    def timed_chat(messages, *x, **kw):
        started = time.time()
        try:
            return plain_chat(messages, *x, **kw)
        finally:
            calls.append({"seconds": time.time() - started, "chars": sum(len(m["content"]) for m in messages)})
    model.chat = timed_chat
    work_dir = tempfile.mkdtemp()
    core = Core(os.path.join(WORKTREE, "skills"), Library(os.path.join(WORKTREE, "library"), os.path.join(work_dir, "user"), os.path.join(work_dir, "library.sqlite")), work_dir, model=model)

    budget = Budget(None, mode="run", cap_factor=10, time_cap=int(a.hours * 3600))
    per_skill = {}

    def run_skill(name, inputs):                      # counted like review_chat.run_review does
        before = len(calls)
        result = core.run(name, inputs, started_by="command")
        per_skill.setdefault(name, []).extend(calls[before:])
        if result.status != "done":
            raise RuntimeError("%s: %s" % (name, result.error))
        budget.spend("calls")
        budget.spend("tokens", max(1, (len(str(inputs)) + len(str(result.answer))) // 4))
        return result.answer

    def search(keyword, query):
        recorded = [w for w in works if keyword in w.get("keywords", [])]
        if recorded:
            return [dict(w) for w in recorded]
        stems = [s[:5] for s in keyword.lower().split() if len(s) >= 4]
        return [dict(w) for w in works if any(s in ((w.get("title") or "") + " " + (w.get("abstract") or "")).lower() for s in stems)]

    def full_text(work):
        return (by_id.get(review_stages.work_id(work)) or {}).get("full_text")

    question = plan["question"]
    criteria = plan["criteria"]
    abstract, full = review_models.make_screeners(run_skill, question, criteria)
    request = ReviewRequest(question, until=corpus["until"], budget=budget)
    run = review_stages.ReviewRun(request, plan["keywords"], {c["code"] for c in criteria}, search=search, screen_abstract=abstract, screen_full=full,
                                  full_text=full_text, agree=lambda report: True, approve_terms=lambda proposals: [],
                                  summarize=review_models.make_summarizer(run_skill, question))
    started = time.time()
    report = run.run()
    total = time.time() - started
    used = {n: budget.used[n] for n in budget.used}
    result = {"question": a.question, "works_in_corpus": len(works), "model": light, "seconds": round(total), "ended_by": report.get("ended_by"),
              "flow": report.get("flow"), "budget_used": used, "budget_limits": {n: budget.limit(n) for n in budget.used},
              "per_skill": {k: {"calls": len(v), "mean_s": round(statistics.mean(r["seconds"] for r in v), 1), "max_prompt_chars": max(r["chars"] for r in v)}
                            for k, v in per_skill.items() if v}}
    os.makedirs(OUT, exist_ok=True)
    stamp = time.strftime("%Y-%m-%d-%H%M")
    with open(os.path.join(OUT, "%s-%s-report.json" % (a.question, stamp)), "w", encoding="utf-8") as fp:
        json.dump({"result": result, "report": report}, fp, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(result, indent=1, default=str))


if __name__ == "__main__":
    main()
