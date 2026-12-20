"""Throwaway search experiment 3 for G-V4.CTXQUALITY (owner 2026-12-20): snowballing on OpenAlex. Does a small clean core plus its
references (backward) and citing works (forward) reach amaro's studies with fewer works than a large result list?

  pool       the works of experiment 2's two best variants (default search 50, title-and-abstract 200), read from its cache
  seeds      the pool's works with "DevOps" in the title (decided from the search results only, never from the gold)
  backward   the works the seeds cite (referenced_works), published by 2022-11-30
  forward    the works citing a seed, published by 2022-11-30 (filter cites:, 200 per page, first page)
  votes      a snowballed work counts once per seed that links to it; rows for at least 1, 2, 3 and 5 seeds

All lists are OpenAlex list requests ($0.0001 each with the owner's key). Scores the tuning half; writes search/experiment-3.json.

  <venv python> -I search_experiment3.py"""
import collections
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I leaves the script's folder out
import requests                                                    # noqa: E402

from search_experiment import D, matcher, norm, openalex_key, queries   # noqa: E402
from search_experiment2 import SELECT, UNTIL, get                      # noqa: E402

SEL3 = SELECT + ",referenced_works,publication_date"


def pool_bodies(session, qs):
    for mode, limit in (("default", 50), ("ta", 200)):
        for q in qs:
            params = {"per-page": limit, "select": SELECT}
            flt = ["to_publication_date:" + UNTIL]
            if mode == "default":
                params["search"] = q
            else:
                flt.append("title_and_abstract.search:" + q)
            params["filter"] = ",".join(flt)
            yield get(session, params)


def short(oid):
    return oid.rsplit("/", 1)[-1]


def record(r):
    return {"id": short(r["id"]), "doi": (r.get("doi") or "").replace("https://doi.org/", "").lower(), "title": r.get("title") or "",
            "date": r.get("publication_date") or "", "refs": [short(x) for x in r.get("referenced_works") or []]}


def by_ids(session, ids):
    out = {}
    ids = sorted(ids)
    for i in range(0, len(ids), 50):
        body = get(session, {"filter": "openalex_id:" + "|".join(ids[i:i + 50]), "per-page": 50, "select": SEL3})
        for r in body.get("results") or []:
            out[short(r["id"])] = record(r)
    return out


def main():
    session = requests.Session()
    session.headers.update({"Authorization": "Bearer " + openalex_key(), "User-Agent": "MIA-research-client"})
    plan = json.load(open(os.path.join(D, "corpus-2022-11", "keywords.json"), encoding="utf-8"))
    gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
    match, split = matcher(gold), {g["ref"]: g["split"] for g in gold}
    tune = lambda works: len(({match(w) for w in works} - {None}) & {r for r, s in split.items() if s == "tune"})   # noqa: E731
    qs = sorted({q for per in queries(plan, "anchored").values() for q in per.values()})
    pool = {}
    for body in pool_bodies(session, qs):
        for r in body.get("results") or []:
            pool[short(r["id"])] = {"id": short(r["id"]), "doi": (r.get("doi") or "").replace("https://doi.org/", "").lower(), "title": r.get("title") or ""}
    seed_ids = {i for i, w in pool.items() if "devops" in w["title"].lower()}
    started = time.time()
    seeds = by_ids(session, seed_ids)                              # their referenced_works
    print("pool %d (tune %d) | seeds %d (tune %d)" % (len(pool), tune(pool.values()), len(seeds), tune(seeds.values())), flush=True)
    back_votes = collections.Counter(x for s in seeds.values() for x in set(s["refs"]))
    back = {k: v for k, v in by_ids(session, set(back_votes) - set(seeds)).items() if v["date"] and v["date"] <= UNTIL}
    fwd_votes, fwd = collections.Counter(), {}
    for sid in sorted(seeds):
        body = get(session, {"filter": "cites:%s,to_publication_date:%s" % (sid, UNTIL), "per-page": 200, "select": SEL3})
        for r in body.get("results") or []:
            w = record(r)
            if w["id"] not in seeds:
                fwd[w["id"]] = w
                fwd_votes[w["id"]] += 1
    print("backward %d (tune %d) | forward %d (tune %d) | %ds" % (len(back), tune(back.values()), len(fwd), tune(fwd.values()), time.time() - started), flush=True)
    votes = back_votes + fwd_votes
    snow = {**back, **fwd}
    rows = []
    for k in (1, 2, 3, 5):
        kept = [w for i, w in snow.items() if votes[i] >= k]
        both = list(seeds.values()) + kept
        rows.append({"min_seeds": k, "snowball": len(kept), "tune_snowball": tune(kept), "seeds_plus": len(both), "tune_seeds_plus": tune(both),
                     "with_pool": len(pool) + len([w for w in kept if w["id"] not in pool]), "tune_with_pool": tune(list(pool.values()) + kept)})
        r = rows[-1]
        print("linked by >= %d seeds | snowball %5d (tune %2d) | seeds + snowball %5d (tune %2d) | pool + snowball %5d (tune %2d)" % (
            k, r["snowball"], r["tune_snowball"], r["seeds_plus"], r["tune_seeds_plus"], r["with_pool"], r["tune_with_pool"]), flush=True)
    json.dump({"pool": len(pool), "seeds": len(seeds), "rows": rows}, open(os.path.join(D, "search", "experiment-3.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
