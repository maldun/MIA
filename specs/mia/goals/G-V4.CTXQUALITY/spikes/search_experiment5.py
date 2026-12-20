"""Throwaway search experiment 5 for G-V4.CTXQUALITY (owner 2026-12-20): which keyword source feeds the new search pipeline best?

  sources    model     the recorded keywords of review_keywords@3 on MP-light (gemma4:12b-it-qat), owner-pruned in Q4 (corpus-2022-11)
             opus      Opus with the same prompt, no tools, empty review and field knowledge (search/keywords-opus.json)
             standard  the ISO/IEC/IEEE 12207 process names the questions list, as a stand-in for what a field graph would give
             union     all three together
  pipeline   (experiments 1 to 4) each keyword plus DevOps on OpenAlex: default search 50 and title-and-abstract 200; seeds = DevOps in
             the title; snowball back and forward; order by links + 2 x queries + 5 x DevOps title; tuning studies in the first 200/400/800/1200

Requests are cached (search/cache-exp2); a source that shares queries or seeds with another costs nothing for them. Writes search/experiment-5.json.

  <venv python> -I search_experiment5.py"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I leaves the script's folder out
import requests                                                    # noqa: E402

from search_experiment import D, matcher, openalex_key           # noqa: E402
from search_experiment2 import SELECT, UNTIL, get                 # noqa: E402
from search_experiment3 import SEL3, by_ids, record, short       # noqa: E402

CUTS = (200, 400, 800, 1200)
STANDARD = {
    "q1": ["requirements definition", "architecture definition", "design definition", "software implementation", "software integration",
           "software verification", "software transition", "software validation", "software operation", "software maintenance"],
    "q2": ["project planning", "project assessment and control", "decision management", "risk management", "configuration management",
           "information management", "software measurement", "quality assurance"],
    "q3": ["acquisition process", "supply process", "life cycle model management", "infrastructure management", "portfolio management",
           "human resource management", "quality management", "knowledge management"],
    "q4": ["software life cycle processes", "technical processes", "technical management processes", "organizational project-enabling processes",
           "agreement processes", "ISO/IEC/IEEE 12207"],
}


def anchored(words):
    return sorted({'"%s"' % w if "devops" in w.lower() else '"%s" DevOps' % w for w in words})


def keyword_sources():
    model = json.load(open(os.path.join(D, "corpus-2022-11", "keywords.json"), encoding="utf-8"))["questions"]
    opus = json.load(open(os.path.join(D, "search", "keywords-opus.json"), encoding="utf-8"))
    src = {"model": {q: v["keywords"] for q, v in model.items()},
           "opus": {q: [w for ws in c.values() for w in ws] for q, c in opus.items()},
           "standard": STANDARD}
    src["union"] = {q: sorted({w for s in ("model", "opus", "standard") for w in src[s][q]}) for q in model}
    return src


def pipeline(session, qs):
    works, qhits = {}, collections.defaultdict(set)
    for mode, limit in (("default", 50), ("ta", 200)):
        for q in qs:
            params = {"per-page": limit, "select": SELECT}
            flt = ["to_publication_date:" + UNTIL]
            if mode == "default":
                params["search"] = q
            else:
                flt.append("title_and_abstract.search:" + q)
            params["filter"] = ",".join(flt)
            for r in get(session, params).get("results") or []:
                i = short(r["id"])
                works.setdefault(i, {"id": i, "doi": (r.get("doi") or "").replace("https://doi.org/", "").lower(), "title": r.get("title") or ""})
                qhits[i].add((mode, q))
    pool = set(works)
    seeds = by_ids(session, {i for i in pool if "devops" in works[i]["title"].lower()})
    links = collections.Counter()
    for s in seeds.values():
        for x in set(s["refs"]):
            links[x] += 1
    snow = {k: v for k, v in by_ids(session, set(links) - set(seeds)).items() if v["date"] and v["date"] <= UNTIL}
    for sid in sorted(seeds):
        for r in get(session, {"filter": "cites:%s,to_publication_date:%s" % (sid, UNTIL), "per-page": 200, "select": SEL3}).get("results") or []:
            w = record(r)
            links[w["id"]] += 1
            if w["id"] not in seeds:
                snow.setdefault(w["id"], w)
    for i, w in snow.items():
        works.setdefault(i, {"id": i, "doi": w["doi"], "title": w["title"]})
    score = lambda i: links[i] + 2 * len(qhits.get(i, ())) + 5 * ("devops" in works[i]["title"].lower())   # noqa: E731
    return works, pool, seeds, sorted(works, key=lambda i: -score(i))


def main():
    session = requests.Session()
    session.headers.update({"Authorization": "Bearer " + openalex_key(), "User-Agent": "MIA-research-client"})
    gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
    match = matcher(gold)
    tune = {g["ref"] for g in gold if g["split"] == "tune"}
    found = lambda ws: len({match(w) for w in ws} & tune)   # noqa: E731
    rows = {}
    print("source   | keywords | queries | pool (tune) | seeds (tune) | candidates (tune) | " + " | ".join("first %d" % c for c in CUTS))
    for name, per_q in keyword_sources().items():
        qs = anchored(w for ws in per_q.values() for w in ws)
        works, pool, seeds, order = pipeline(session, qs)
        cut = [found(works[i] for i in order[:c]) for c in CUTS]
        rows[name] = {"keywords": sum(len(v) for v in per_q.values()), "queries": len(qs), "pool": len(pool), "pool_tune": found(works[i] for i in pool),
                      "seeds": len(seeds), "seeds_tune": found(seeds.values()), "candidates": len(works), "candidates_tune": found(works.values()), "cuts": cut}
        r = rows[name]
        print("%-8s | %8d | %7d | %5d (%2d) | %5d (%2d) | %6d (%2d) | " % (name, r["keywords"], r["queries"], r["pool"], r["pool_tune"], r["seeds"], r["seeds_tune"],
              r["candidates"], r["candidates_tune"]) + " | ".join("%8d" % c for c in cut), flush=True)
    json.dump({"cuts": CUTS, "rows": rows}, open(os.path.join(D, "search", "experiment-5.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
