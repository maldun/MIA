"""Screening sample from the cached OpenAlex results (no network, no model).
Positives: gold works (amaro-2025 included studies) found in the cache with an abstract.
Negatives: other cached works with an abstract and date <= 2022-11-30; half hard (DevOps in title/abstract), half random.
Writes screening/sample.json. Fixed seed. A cached non-gold work is 'not included by amaro', not 'proven irrelevant'."""
import glob, json, os, random, re, sys
D = os.path.expanduser("~/.local/state/mia-live/ctxquality")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from search_experiment import matcher

def abstract(w):
    ix = w.get("abstract_inverted_index") or {}
    pos = sorted((p, t) for t, ps in ix.items() for p in ps)
    return " ".join(t for _, t in pos)

works = {}
for f in glob.glob(os.path.join(D, "search", "cache-exp2", "*.json")):
    try: d = json.load(open(f, encoding="utf-8"))
    except Exception: continue
    for w in d.get("results", []) if isinstance(d, dict) else []:
        if w.get("id") and w.get("abstract_inverted_index") and (w.get("publication_date") or "9") <= "2022-11-30":
            works[w["id"]] = w
gold = json.load(open(os.path.join(D, "search", "gold-amaro-included.json"), encoding="utf-8"))["works"]
match = matcher(gold)
split = {g["ref"]: g["split"] for g in gold}
pos, neg = {}, []
for w in works.values():
    ref = match(w)
    row = {"id": w["id"], "doi": w.get("doi"), "title": w.get("title"), "abstract": abstract(w), "year": (w.get("publication_date") or "")[:4]}
    if ref is not None:
        if ref not in pos: pos[ref] = dict(row, label="include", gold_ref=ref, split=split[ref])
    else:
        row["hard"] = bool(re.search(r"devops", (row["title"] or "") + " " + row["abstract"], re.I))
        neg.append(row)
rnd = random.Random(20261221)
hard = [r for r in neg if r["hard"]]; easy = [r for r in neg if not r["hard"]]
rnd.shuffle(hard); rnd.shuffle(easy)
n = len(pos)
sample = list(pos.values()) + [dict(r, label="not_included") for r in hard[:n]] + [dict(r, label="not_included") for r in easy[:n]]
json.dump({"seed": 20261221, "note": "label not_included = not among amaro-2025's 102 included studies",
           "counts": {"positives": n, "positives_tune": sum(p["split"] == "tune" for p in pos.values()), "gold_total": len(gold),
                      "hard_pool": len(hard), "easy_pool": len(easy)}, "items": sample},
          open(os.path.join(D, "screening", "sample.json"), "w", encoding="utf-8"), indent=1)
print(json.dumps(json.load(open(os.path.join(D, "screening", "sample.json")))["counts"]), len(sample))
