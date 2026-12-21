"""Throwaway search experiment 6 (venue tie-break in the order, D-1018). Same candidates as experiment 5 for the owner-pruned model keywords (the keywords the review uses);
only the order changes. Pre-declared before the run: variant B adds min(citedness, 10) / 11 to the score (always below 1, so it only separates equal scores; no value, no bonus);
it is adopted only if the tuning half finds at least as many gold studies as today's order within 200, 400, 800 and 1200. Variant C (up to +5, like the title bonus) is exploratory
and cannot be adopted without a new check (the check half is used up). The 'check' studies are never counted here.
  <venv python> -I search_experiment6.py"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import requests                                                    # noqa: E402
from search_experiment import D, matcher, openalex_key           # noqa: E402
from search_experiment2 import SELECT, UNTIL, get                 # noqa: E402
from search_experiment3 import SEL3, by_ids, record, short       # noqa: E402
from search_experiment5 import CUTS, anchored, keyword_sources    # noqa: E402

def candidates(session, qs):
    """as experiment 5's pipeline, but returns what the score needs"""
    works, qhits = {}, collections.defaultdict(set)
    for mode, limit in (("default", 50), ("ta", 200)):
        for q in qs:
            params = {"per-page": limit, "select": SELECT}
            flt = ["to_publication_date:" + UNTIL]
            if mode == "default": params["search"] = q
            else: flt.append("title_and_abstract.search:" + q)
            params["filter"] = ",".join(flt)
            for r in get(session, params).get("results") or []:
                i = short(r["id"])
                works.setdefault(i, {"id": i, "doi": (r.get("doi") or "").replace("https://doi.org/", "").lower(), "title": r.get("title") or ""})
                qhits[i].add((mode, q))
    pool = set(works)
    seeds = by_ids(session, {i for i in pool if "devops" in works[i]["title"].lower()})
    links = collections.Counter()
    for s in seeds.values():
        for x in set(s["refs"]): links[x] += 1
    snow = {k: v for k, v in by_ids(session, set(links) - set(seeds)).items() if v["date"] and v["date"] <= UNTIL}
    for sid in sorted(seeds):
        for r in get(session, {"filter": "cites:%s,to_publication_date:%s" % (sid, UNTIL), "per-page": 200, "select": SEL3}).get("results") or []:
            w = record(r); links[w["id"]] += 1
            if w["id"] not in seeds: snow.setdefault(w["id"], w)
    for i, w in snow.items(): works.setdefault(i, {"id": i, "doi": w["doi"], "title": w["title"]})
    return works, qhits, links

def venues(session, ids, path):
    cache = json.load(open(path)) if os.path.exists(path) else {}
    todo = [i for i in sorted(ids) if i not in cache]
    src_of = {}
    for n in range(0, len(todo), 50):
        r = session.get("https://api.openalex.org/works", params={"filter": "openalex:" + "|".join(todo[n:n + 50]), "per-page": 50, "select": "id,primary_location"}, timeout=60).json()
        for w in r["results"]: src_of[short(w["id"])] = (((w.get("primary_location") or {}).get("source") or {}).get("id") or "").rsplit("/", 1)[-1] or None
    need = sorted({s for s in src_of.values() if s})
    cited = {}
    for n in range(0, len(need), 50):
        r = session.get("https://api.openalex.org/sources", params={"filter": "openalex:" + "|".join(need[n:n + 50]), "per-page": 50, "select": "id,summary_stats"}, timeout=60).json()
        for s in r["results"]: cited[short(s["id"])] = (s.get("summary_stats") or {}).get("2yr_mean_citedness")
    for i in todo: cache[i] = cited.get(src_of.get(i))
    json.dump(cache, open(path, "w"))
    return cache

def main():
    session = requests.Session()
    session.headers.update({"Authorization": "Bearer " + openalex_key(), "User-Agent": "MIA-research-client"})
    gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
    match = matcher(gold); tune = {g["ref"] for g in gold if g["split"] == "tune"}
    found = lambda ws: len({match(w) for w in ws} & tune)                      # noqa: E731
    per_q = keyword_sources()["model"]
    works, qhits, links = candidates(session, anchored(w for ws in per_q.values() for w in ws))
    cited = venues(session, set(works), os.path.join(D, "search", "venue-candidates.json"))
    print("candidates", len(works), "with a venue value", sum(1 for i in works if cited.get(i) is not None))
    base = lambda i: links[i] + 2 * len(qhits.get(i, ())) + 5 * ("devops" in works[i]["title"].lower())        # noqa: E731
    bonus = {"A today": lambda i: 0, "B tie-break": lambda i: min(cited.get(i) or 0, 10) / 11, "C up to +5 (exploratory)": lambda i: min(cited.get(i) or 0, 10) / 2}
    print("variant | tuning gold found in the first " + " | ".join(str(c) for c in CUTS))
    for name, f in bonus.items():
        order = sorted(works, key=lambda i: (-(base(i) + f(i)), i))
        print("%-26s| " % name + " | ".join("%3d" % found(works[i] for i in order[:c]) for c in CUTS), flush=True)

if __name__ == "__main__":
    main()
