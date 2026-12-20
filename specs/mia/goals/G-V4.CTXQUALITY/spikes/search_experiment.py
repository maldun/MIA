"""Throwaway search experiment for G-V4.CTXQUALITY (owner 2026-12-20): how far does the review's search get towards amaro-2025's 102 included
studies (search/gold-amaro-included.json), by query form x results per source and keyword x sources? Search only: the owner-checked keywords of
Q1 to Q4 (corpus-2022-11/keywords.json), scholar.Scholar as the review uses it, the cut-off 2022-11-30, no retraction check, no model.

  query forms   single    each keyword alone, as today ('"risk management"')
                anchored  each keyword with DevOps ('"risk management" DevOps'; unchanged when the keyword holds DevOps)
                combined  one query per question: the concepts ANDed, keywords of a concept ORed (review_stages.build_queries)
  limits        10 and 50 results per source and query
  sources       today's four (OpenAlex, Crossref, PubMed, arXiv), and the four plus Semantic Scholar

  <venv python> search_experiment.py [--only single,anchored,combined] [--limits 10,50] [--sources base,plus]

Per variant: recall of the 102 over Q1 to Q4 together, the number of different works, the share that mentions DevOps in title or abstract.
Writes ~/.local/state/mia-live/ctxquality/search/experiment-1.json."""
import argparse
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

from MIA import scholar                                           # noqa: E402
from MIA.extensions.review import review_stages                   # noqa: E402

D = os.path.expanduser("~/.local/state/mia-live/ctxquality")
CFG_REAL = "/home/maldun/prog/Python/MIA/setup_cfg.json"
UNTIL = "2022-11-30"
SOURCES = {"base": ["openalex", "crossref", "pubmed", "arxiv"], "plus": ["openalex", "crossref", "pubmed", "arxiv", "semanticscholar"]}


def norm(s):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split())


def matcher(gold):
    by_doi = {g["doi"]: g["ref"] for g in gold if g["doi"]}
    entries = [(g["ref"], norm(g["entry"])) for g in gold]

    def match(work):
        doi = (work.get("doi") or "").lower()
        if doi in by_doi:
            return by_doi[doi]
        words = norm(work.get("title")).split()
        if len(words) >= 5:
            head = " ".join(words[:8])
            return next((ref for ref, e in entries if head in e), None)
        return None
    return match


def openalex_key():
    """the owner's key from the GNOME keyring (secret-tool store --label="OpenAlex API key" service openalex user mia); never printed"""
    import subprocess
    try:
        out = subprocess.run(["secret-tool", "lookup", "service", "openalex", "user", "mia"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() or None


def queries(plan, form):
    out = {}
    for qid, q in plan["questions"].items():
        if form == "combined":
            concepts = {c: w for c, w in q["concepts"].items() if w}   # Q4 has an empty concept: build_queries would write "AND ()" (finding)
            out[qid] = {"combined": review_stages.build_queries(concepts)["combined"]}
        else:
            per = {}
            for k in q["keywords"]:
                base = '"%s"' % k
                per[k] = base if form == "single" or "devops" in k.lower() else base + " DevOps"
            out[qid] = per
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--only", default="single,anchored,combined")
    a.add_argument("--limits", default="10,50")
    a.add_argument("--sources", default="base,plus")
    a.add_argument("--offline", action="store_true", help="answer only from the response cache (data/cache/scholar); a miss counts as an error")
    args = a.parse_args()
    if args.offline:                                              # re-score without spending the APIs' budgets (OpenAlex: free daily budget per IP)
        def cache_only(self, url, params=None, headers=None):
            if self.cache is None:
                raise scholar.WebError("no cache")
            full = url + ("?" + scholar.urlencode(params, quote_via=scholar.quote) if params else "")
            body = self.cache.get(full)
            if body is None:
                raise scholar.WebError("not in the cache")
            return body
        scholar.ApiHttp.get = cache_only
    cfg = json.load(open(os.path.join(WORKTREE, "setup_cfg.example.json")))
    cfg.update(json.load(open(CFG_REAL)))
    plan = json.load(open(os.path.join(D, "corpus-2022-11", "keywords.json"), encoding="utf-8"))
    gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
    match = matcher(gold)
    split = {g["ref"]: g.get("split", "tune") for g in gold}
    key = openalex_key()
    print("OpenAlex key:", "from the keyring" if key else "none (free budget per IP)", flush=True)
    cache = {}                                                    # (source, query, limit) -> works, so variants share requests
    results = []
    for src in args.sources.split(","):
        clients = {}
        for name in SOURCES[src]:
            c = dict(cfg, scholar_backends=[name])
            clients[name] = scholar.build_scholar(c, tempfile.mkdtemp())[0]
            if name == "openalex" and key:                         # sent as a header on OpenAlex's own session only: never in the URL, the cache key or the web log
                for client in clients[name].clients:
                    client.http.session.headers["Authorization"] = "Bearer " + key
        for form in args.only.split(","):
            for limit in map(int, args.limits.split(",")):
                started, errors, union = time.time(), {}, {}
                for qid, qs in queries(plan, form).items():
                    for key, query in qs.items():
                        for name, finder in clients.items():
                            ck = (name, query, limit)
                            if ck not in cache:
                                r = finder.search(query, limit=limit, until=UNTIL)
                                cache[ck] = r["works"]
                                for k, v in r["errors"].items():
                                    errors[k] = errors.get(k, 0) + 1
                            for w in cache[ck]:
                                union.setdefault(review_stages.work_id(w), w)
                works = list(union.values())
                hits = {match(w) for w in works} - {None}
                tune = sum(1 for r in hits if split[r] == "tune"); check = len(hits) - tune
                dev = sum(1 for w in works if "devops" in ((w.get("title") or "") + " " + (w.get("abstract") or "")).lower())
                row = {"sources": src, "form": form, "limit": limit, "recall": len(hits), "of": len(gold), "recall_tune": tune, "recall_check": check, "works": len(works),
                       "devops_share": round(dev / max(1, len(works)), 3), "errors": errors, "seconds": round(time.time() - started), "found_refs": sorted(hits)}
                results.append(row)
                print("%-5s %-9s %3d | tune %2d/51 | works %5d | DevOps %4.0f %% | errors %s | %ds" % (src, form, limit, tune, row["works"],
                      100 * row["devops_share"], errors or "-", row["seconds"]), flush=True)
    out = os.path.join(D, "search", "experiment-1%s.json" % ("-offline" if args.offline else ""))
    json.dump(results, open(out, "w"), indent=1)
    print("written:", out)


if __name__ == "__main__":
    main()
