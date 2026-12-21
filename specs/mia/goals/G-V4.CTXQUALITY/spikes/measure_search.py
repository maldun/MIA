"""TC-CTQ-028 with the count printed (the protected test prints none on a pass). Same inputs as tests/acceptance/test_review_core_term_and_measure.py::SearchMeasure:
owner-checked keywords Q1 to Q4, core term DevOps, cut-off 2022-11-30, abstract limit 800, live OpenAlex (about $0.25). The steps run one by one so the order can be
computed on the same candidates with and without the venue tie-break. Counts the whole gold (102), as HR-030 does; no split is looked at.
  MIA_REAL_OPENALEX=1 <venv python> measure_search.py"""
import json, os, re, sys
WT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
sys.path[:0] = [WT, os.path.join(WT, "tests", "helpers")]
import review_steps_core as core                                         # noqa: E402
from real_runs import openalex_http                                      # noqa: E402
STATE = os.path.expanduser("~/.local/state/mia-live/ctxquality")
questions = json.load(open(STATE + "/corpus-2022-11/keywords.json", encoding="utf-8"))["questions"]
gold = json.load(open(STATE + "/search/gold-amaro-included.json", encoding="utf-8"))["works"]
plan = {"core_term": "DevOps", "concepts": {}}
for q in ("q1", "q2", "q3", "q4"):
    for name, words in questions[q]["concepts"].items():
        plan["concepts"].setdefault(name, [])
        plan["concepts"][name] += [w for w in words if w not in plan["concepts"][name]]

def norm(s): return " ".join(re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split())
def matched(works):
    dois = {(w.get("doi") or "").lower().replace("https://doi.org/", "") for w in works}
    heads = [" ".join(norm(w.get("title")).split()[:8]) for w in works if len(norm(w.get("title")).split()) >= 5]
    return {g["ref"] for g in gold if (g["doi"] and g["doi"] in dois) or any(h and h in norm(g["entry"]) for h in heads)}

http, key = openalex_http()
searched = core.SearchStep(http, "2022-11-30", key, ()).run(plan)
snowed = core.SnowballStep(http, "2022-11-30", key).run(searched["works"], "DevOps")
venue = core.VenueStep(http, key).run(sorted(set(snowed["collected"]) | set(searched["works"])))
for name, cited in (("today's order (no venue bonus)", {}), ("with the venue tie-break", venue["citedness"])):
    works, cands = core.candidates_of(searched, snowed, cited)
    passed = core.order(cands, "DevOps", 800)["passed"]
    found = matched(works[i] for i in passed)
    print("%-32s %3d of 102 within the first 800 (candidates %d, left out %d)" % (name, len(found), len(works), len(works) - 800))
    globals().setdefault("sets", {})[name] = found
a, b = list(sets.values())
print("gained by the venue tie-break:", sorted(b - a), " lost:", sorted(a - b))
print("venue values for %d of %d candidates; budget used up: %s; errors: %d" % (len(venue["citedness"]), len(works), venue["budget"]["used_up"], len(venue["errors"])))
