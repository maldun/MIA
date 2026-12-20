"""Throwaway search experiment 2 for G-V4.CTXQUALITY (owner 2026-12-20): OpenAlex alone, keyword plus DevOps (the winner of experiment 1),
does a search on title and abstract only, and a filter by OpenAlex topics, keep the recall with fewer works?

  default    search=<q>                                   (what scholar.OpenAlexClient does)
  ta         filter=title_and_abstract.search:<q>
  ta+topic   ta, and topics.id in the topics learned from a first pass (never from the gold): the 5 topics most frequent among the
             works of the 'ta' pass whose title says DevOps
  limits     50 and 200 per query

Cut-off 2022-11-30. The owner's key from the GNOME keyring, as a header only. Answers are cached in search/cache-exp2/ (private).
Scores the tuning half of search/gold-amaro-included.json; writes search/experiment-2.json.

  <venv python> -I search_experiment2.py"""
import collections
import hashlib
import json
import os
import time

import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I leaves the script's folder out
from search_experiment import D, matcher, norm, openalex_key, queries   # noqa: F401  (same gold matching and keyword queries)

URL = "https://api.openalex.org/works"
UNTIL = "2022-11-30"
SELECT = "id,doi,title,abstract_inverted_index,topics"
CACHE = os.path.join(D, "search", "cache-exp2")


def get(session, params):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:40]
    path = os.path.join(CACHE, key + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    for attempt in range(3):
        r = session.get(URL, params=params, timeout=60)
        if r.status_code == 429 and attempt < 2:
            time.sleep(2)
            continue
        r.raise_for_status()
        body = r.json()
        json.dump(body, open(path, "w"))
        time.sleep(0.12)
        return body


def works_of(body):
    out = []
    for r in body.get("results") or []:
        abstract = " ".join((r.get("abstract_inverted_index") or {}).keys())
        out.append({"doi": (r.get("doi") or "").replace("https://doi.org/", "").lower(), "title": r.get("title") or "",
                    "text": ((r.get("title") or "") + " " + abstract).lower(), "topics": [t["id"] for t in r.get("topics") or []]})
    return out


def run(session, qs, mode, limit, topics=None):
    union, errors = {}, 0
    for q in qs:
        flt = ["to_publication_date:" + UNTIL]
        params = {"per-page": limit, "select": SELECT}
        if mode == "default":
            params["search"] = q
        else:
            flt.append("title_and_abstract.search:" + q)
        if topics:
            flt.append("topics.id:" + "|".join(t.rsplit("/", 1)[-1] for t in topics))
        params["filter"] = ",".join(flt)
        try:
            for w in works_of(get(session, params)):
                union.setdefault(w["doi"] or norm(w["title"]), w)
        except requests.RequestException:
            errors += 1
    return list(union.values()), errors


def main():
    key = openalex_key()
    if not key:
        raise SystemExit("no OpenAlex key in the keyring")
    session = requests.Session()
    session.headers.update({"Authorization": "Bearer " + key, "User-Agent": "MIA-research-client"})
    plan = json.load(open(os.path.join(D, "corpus-2022-11", "keywords.json"), encoding="utf-8"))
    gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
    match, split = matcher(gold), {g["ref"]: g["split"] for g in gold}
    qs = sorted({q for per in queries(plan, "anchored").values() for q in per.values()})
    print(len(qs), "anchored queries", flush=True)
    first, _ = run(session, qs, "ta", 50)
    count = collections.Counter(t for w in first if "devops" in w["title"].lower() for t in w["topics"])
    topics = [t for t, _ in count.most_common(5)]
    rows = []
    for mode, limit, tp in [("default", 50, None), ("ta", 50, None), ("ta", 200, None), ("ta+topic", 50, topics), ("ta+topic", 200, topics)]:
        started = time.time()
        works, errors = run(session, qs, "ta" if mode.startswith("ta") else mode, limit, tp)
        hits = {match(w) for w in works} - {None}
        tune = sum(1 for r in hits if split[r] == "tune")
        dev = sum(1 for w in works if "devops" in w["text"])
        row = {"mode": mode, "limit": limit, "recall_tune": tune, "works": len(works), "devops_share": round(dev / max(1, len(works)), 3),
               "errors": errors, "topics": tp, "found_refs": sorted(hits)}
        rows.append(row)
        print("%-9s %3d | tune %2d/51 | works %5d | DevOps %3.0f %% | errors %d | %ds" % (mode, limit, tune, len(works), 100 * row["devops_share"], errors,
              time.time() - started), flush=True)
    print("topics:", topics)
    json.dump(rows, open(os.path.join(D, "search", "experiment-2.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
