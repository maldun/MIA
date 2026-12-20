"""Throwaway recorder of the DevOps corpus for G-V4.CTXQUALITY S1 (DEP-6; owner 2026-12-20: Q1 to Q4 from amaro-2025's research questions, cut-off
2022-11-30, recorded by a script before ReviewComparison exists). It uses the review's own steps unchanged: the skill review_keywords on MP-light (with its core term),
the shared steps of review_steps_core (search, snowball, order: the code of code.review_search@1 and the next two, as in ctxquality.corpus@1) with the retraction check,
review_stages.collect with the cut-off, and fulltext.FullTextSource (open access only, PDFs through paper_reader). The recorder built later for REQ-CTQ-001 only reads what this writes.

  <venv python> record_corpus.py keywords     the keyword step per question; writes keywords.json for the owner to check (model only, no search)
  <venv python> record_corpus.py record       searches with the checked keywords, reads full texts, writes q1..q4.json and manifest.json, read only

Output stays private under ~/.local/state/mia-live/ctxquality/corpus-2022-11/ (REQ-CTQ-002: copyrighted texts, never in the repository)."""
import argparse
import hashlib
import json
import os
import re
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
from MIA import review_steps_core, scholar                                           # noqa: E402
from MIA.web_tools import WebClient                               # noqa: E402
from MIA.extensions.review import review_models, review_stages    # noqa: E402
from MIA.extensions.review.fulltext import FullTextSource         # noqa: E402

OUT = os.path.expanduser("~/.local/state/mia-live/ctxquality/corpus-2022-11")
CFG_REAL = "/home/maldun/prog/Python/MIA/setup_cfg.json"
UNTIL = "2022-11-30"
GOLD = {"doi": "10.1016/j.infsof.2024.107583", "title": "mapping devops capabilities to the software life cycle: a systematic literature review"}
QUESTIONS = {
    "q1": "How do DevOps capabilities relate to the technical processes of the software life cycle (requirements, architecture, design, implementation, "
          "integration, verification, transition, validation, operation, maintenance)?",
    "q2": "How do DevOps capabilities relate to the technical management processes of the software life cycle (project planning, project assessment and "
          "control, decision management, risk management, configuration management, information management, measurement, quality assurance)?",
    "q3": "How do DevOps capabilities relate to the organizational and agreement processes of the software life cycle (acquisition, supply, life cycle model "
          "management, infrastructure management, portfolio management, human resource management, quality management, knowledge management)?",
    "q4": "Which categories of DevOps capabilities are most relevant to the software life cycle processes?",
}


def config():
    cfg = json.load(open(os.path.join(WORKTREE, "setup_cfg.example.json")))
    cfg.update(json.load(open(CFG_REAL)))
    return cfg


def run_skill_with(cfg):
    client = Client(host="http://%s:%s" % (cfg.get("address", "localhost"), cfg.get("port", 11434)))
    light = cfg["version_light"]
    profiles = {"light": (light, cfg.get("llm_options_light"))}
    model = OllamaModel(client, lambda p: profiles.get(p), lambda: profiles["light"], keep_alive=cfg.get("keep_alive"))
    work = tempfile.mkdtemp()
    core = Core(os.path.join(WORKTREE, "skills"), Library(os.path.join(WORKTREE, "library"), os.path.join(work, "user"), os.path.join(work, "library.sqlite")), work, model=model)

    def run_skill(name, inputs):
        result = core.run(name, inputs, started_by="command")
        if result.status != "done":
            raise RuntimeError("%s: %s" % (name, result.error))
        return result.answer
    digest = next((m.get("digest") for m in client.list()["models"] if m.get("model") == light), None)
    return run_skill, {"model": light, "digest": digest}


def skill_version(name):
    head = open(os.path.join(WORKTREE, "skills", name + ".md"), encoding="utf-8").read(400)
    return re.search(r"version:\s*(\S+)", head).group(1)


def is_gold(work):
    title = re.sub(r"\s+", " ", (work.get("title") or "").lower()).strip()
    return (work.get("doi") or "").lower() == GOLD["doi"] or title == GOLD["title"]


def keywords_step():
    cfg = config()
    run_skill, model = run_skill_with(cfg)
    out = {"until": UNTIL, "model": model, "skill": "review_keywords@" + skill_version("review_keywords"), "questions": {}}
    for qid, question in QUESTIONS.items():
        plan = review_models.plan_keyword_plan(run_skill, question)
        concepts, criteria = plan["concepts"], plan["criteria"]
        out["questions"][qid] = {"question": question, "core_term": plan["core_term"], "concepts": concepts, "criteria": criteria, "keywords": [k for ws in concepts.values() for k in ws]}
        print("%s: %s" % (qid, out["questions"][qid]["keywords"]), flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "keywords.json"), "w", encoding="utf-8") as fp:
        json.dump(out, fp, ensure_ascii=False, indent=1)
    print("written: %s (check the keywords; edit the lists by hand if you want others, then run: record)" % os.path.join(OUT, "keywords.json"))


def record_step():
    cfg = config()
    plan = json.load(open(os.path.join(OUT, "keywords.json"), encoding="utf-8"))
    finder, _http = scholar.build_scholar(cfg, tempfile.mkdtemp())
    openalex = next(c for c in finder.clients if c.name == "openalex")
    full_text = FullTextSource(WebClient().get)
    per_keyword = cfg.get("review_results_per_keyword") or 10
    texts = {}                                                    # one fetch per work across the questions
    manifest = {"recorded": time.strftime("%Y-%m-%d %H:%M"), "until": UNTIL, "keywords_file": plan, "results_per_keyword": per_keyword,
                "backends": cfg.get("scholar_backends"), "gold_left_out": GOLD, "files": {}}
    for qid, q in plan["questions"].items():
        queries = {k: review_steps_core.search_queries({"core_term": q["core_term"], "concepts": {"k": [k]}})[0] for k in q["keywords"]}
        shared = review_steps_core.collect({"core_term": q["core_term"], "concepts": {"k": q["keywords"]}}, openalex.http, UNTIL, per_keyword * len(q["keywords"]),
                                           key=review_steps_core.openalex_access.read_key()[0], others=[c for c in finder.clients if c is not openalex])
        errors = {}
        for w in shared["passed"]:
            finder.verify_retraction(w, errors)
        found = {k: [w for w in shared["passed"] if queries[k] in shared["found_by"].get(w["id"], ())] for k in q["keywords"]}
        found[q["keywords"][0]] += [w for w in shared["passed"] if not shared["found_by"].get(w["id"])]       # works found only by snowballing
        for keyword in q["keywords"]:
            print("%s  %-40s %3d" % (qid, keyword, len(found[keyword])), flush=True)
        collected = review_stages.collect(found, until=UNTIL)
        gold = [w for w in collected["kept"] if is_gold(w)]
        works = [w for w in collected["kept"] if not is_gold(w)]
        for w in works:
            key = review_stages.work_id(w)
            if key not in texts:
                texts[key] = {"text": full_text(w), "note": full_text.notes.get(w.get("doi") or w.get("title") or "")}
            w["full_text"], w["full_text_note"] = texts[key]["text"], texts[key]["note"]
        corpus = {"question_id": qid, "question": q["question"], "until": UNTIL, "keywords": q["keywords"], "works": works,
                  "dropped": collected["dropped"], "gold_left_out": [{"doi": w.get("doi"), "title": w.get("title")} for w in gold],
                  "found": collected["found"], "duplicates": collected["duplicates"]}
        path = os.path.join(OUT, qid + ".json")
        data = json.dumps(corpus, ensure_ascii=False, indent=1, default=str).encode("utf-8")
        with open(path, "wb") as fp:
            fp.write(data)
        os.chmod(path, 0o444)
        with_text = sum(1 for w in works if w["full_text"])
        manifest["files"][qid + ".json"] = {"sha256": hashlib.sha256(data).hexdigest(), "works": len(works), "full_texts": with_text, "gold_left_out": len(gold)}
        print("%s: %d works, %d with full text, %d dropped, gold left out %d" % (qid, len(works), with_text, len(collected["dropped"]), len(gold)), flush=True)
    path = os.path.join(OUT, "manifest.json")
    with open(path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, ensure_ascii=False, indent=1)
    os.chmod(path, 0o444)
    print("written: %s" % path)


if __name__ == "__main__":
    step = argparse.ArgumentParser()
    step.add_argument("step", choices=["keywords", "record"])
    {"keywords": keywords_step, "record": record_step}[step.parse_args().step]()
