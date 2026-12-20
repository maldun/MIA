"""Throwaway search experiment 4 for G-V4.CTXQUALITY (owner 2026-12-20): ordering before the abstract screening. The candidates are
experiment 3's pool plus every snowballed work (all from its cache, no new requests); how many of amaro's tuning studies fall within the
first 200, 400, 800 and 1200 works for each ordering? Signals come from the search and the citations only, never from the gold.

  search     pool first, by the best rank a work had in any query, then the snowball by links
  links      by the number of seeds linked to the work (it cites them or they cite it), ties by queries
  title      DevOps in the title first, then by links, then by queries
  queries    by the number of distinct queries that returned the work, ties by links
  score      links + 2 x queries + 5 x DevOps in the title (a plain sum, weights chosen once, not tuned)

  <venv python> -I search_experiment4.py"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I leaves the script's folder out
import requests                                                    # noqa: E402

from search_experiment import D, matcher, openalex_key, queries   # noqa: E402
from search_experiment2 import SELECT, UNTIL, get                 # noqa: E402
from search_experiment3 import SEL3, by_ids, record, short       # noqa: E402

CUTS = (200, 400, 800, 1200)


def main():
    session = requests.Session()
    session.headers.update({"Authorization": "Bearer " + openalex_key(), "User-Agent": "MIA-research-client"})
    plan = json.load(open(os.path.join(D, "corpus-2022-11", "keywords.json"), encoding="utf-8"))
    gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
    match = matcher(gold)
    tune_refs = {g["ref"] for g in gold if g["split"] == "tune"}
    qs = sorted({q for per in queries(plan, "anchored").values() for q in per.values()})
    works, best_rank, qhits = {}, {}, collections.defaultdict(set)
    for mode, limit in (("default", 50), ("ta", 200)):
        for q in qs:
            params = {"per-page": limit, "select": SELECT}
            flt = ["to_publication_date:" + UNTIL]
            if mode == "default":
                params["search"] = q
            else:
                flt.append("title_and_abstract.search:" + q)
            params["filter"] = ",".join(flt)
            for rank, r in enumerate(get(session, params).get("results") or []):
                i = short(r["id"])
                works.setdefault(i, {"id": i, "doi": (r.get("doi") or "").replace("https://doi.org/", "").lower(), "title": r.get("title") or ""})
                best_rank[i] = min(best_rank.get(i, 10 ** 6), rank)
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
    gold_of = {i: match(w) for i, w in works.items()}
    title = lambda i: "devops" in works[i]["title"].lower()     # noqa: E731
    nq = lambda i: len(qhits.get(i, ()))                        # noqa: E731
    orders = {
        "search": sorted(works, key=lambda i: (i not in pool, best_rank.get(i, 10 ** 6), -links[i])),
        "links": sorted(works, key=lambda i: (-links[i], -nq(i))),
        "title": sorted(works, key=lambda i: (not title(i), -links[i], -nq(i))),
        "queries": sorted(works, key=lambda i: (-nq(i), -links[i])),
        "score": sorted(works, key=lambda i: -(links[i] + 2 * nq(i) + 5 * title(i))),
    }
    total = len({gold_of[i] for i in works} & tune_refs)
    print("candidates %d, tuning studies among them %d of 51" % (len(works), total))
    print("ordering | " + " | ".join("first %d" % c for c in CUTS))
    rows = {}
    for name, order in orders.items():
        found = [len({gold_of[i] for i in order[:c]} & tune_refs) for c in CUTS]
        rows[name] = found
        print("%-8s | " % name + " | ".join("%8d" % f for f in found))
    json.dump({"candidates": len(works), "tune_total": total, "cuts": CUTS, "rows": rows}, open(os.path.join(D, "search", "experiment-4.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
