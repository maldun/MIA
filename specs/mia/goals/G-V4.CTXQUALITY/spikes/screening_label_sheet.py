"""Precision label check: sheet of union false includes for a person to label, and the scorer.
  <venv python> screening_label_sheet.py make    -> screening/label-sheet.md (30 items, model verdicts hidden) + label-key.json
  <venv python> screening_label_sheet.py score   -> reads the ticks of label-sheet.md"""
import json, os, random, re, sys, tempfile
L = tempfile.mkdtemp(); os.symlink(os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5)), L + "/MIA"); sys.path.insert(0, L)
from MIA.extensions.review import review_models as m                       # noqa: E402
S = os.path.expanduser("~/.local/state/mia-live/ctxquality"); Sc = S + "/screening/"
K = json.load(open(S + "/corpus-2022-11/keywords.json"))["questions"]
W = m._age_window(K["q1"]["criteria"], "2022-11-30")
items = [r for r in json.load(open(Sc + "/sample.json"))["items"] if r.get("split") != "check"]

def make():
    skill = {q: json.load(open(Sc + ("local-12b.json" if q == "q1" else "local-12b-%s.json" % q))) for q in K}
    fp = [r for r in items if r["label"] != "include" and any(m._check_age(skill[q][r["id"]]["answer"], r["year"], W)["decision"] == "include" for q in K)]
    rnd = random.Random(20261221); rnd.shuffle(fp); pick = fp[:30]
    out = ["# Precision label check (30 of %d false includes, shuffled, model verdicts hidden)\n" % len(fp),
           "These works are **not** among amaro-2025's 102 included studies, but the 12B screening accepted them for at least one of the four questions. Tick one box per work: would you screen it **in** at the abstract stage for this review?\n",
           "The review: how DevOps capabilities relate to the software life cycle processes."]
    out += ["- Q1 %s" % K["q1"]["question"], "- Q2 %s" % K["q2"]["question"], "- Q3 %s" % K["q3"]["question"], "- Q4 %s" % K["q4"]["question"],
            "\nCriteria: English, peer-reviewed article, conference paper or technical report, published 2017-11 to 2022-11.\n"]
    for i, r in enumerate(pick, 1):
        out += ["## %d. %s (%s)" % (i, r["title"], r["year"]), "", r["abstract"][:1400], "", "- [ ] in   - [ ] out   - [ ] unsure\n"]
    open(Sc + "label-sheet.md", "w", encoding="utf-8").write("\n".join(out))
    json.dump({str(i): {"id": r["id"], "hard": r.get("hard")} for i, r in enumerate(pick, 1)}, open(Sc + "label-key.json", "w"))
    print("wrote", Sc + "label-sheet.md", len(pick), "of", len(fp))

def score():
    key = json.load(open(Sc + "label-key.json")); text = open(Sc + "label-sheet.md", encoding="utf-8").read()
    n = {"in": 0, "out": 0, "unsure": 0, "open": 0}; hard = {"in": 0, "n": 0}
    for i, block in re.findall(r"## (\d+)\..*?\n(.*?)(?=\n## |\Z)", text, re.S):
        t = re.findall(r"- \[(.)\] (in|out|unsure)", block); ticked = [w for c, w in t if c.lower() == "x"]
        v = ticked[0] if len(ticked) == 1 else "open"; n[v] += 1
        if key[i]["hard"]: hard["n"] += 1; hard["in"] += v == "in"
    done = n["in"] + n["out"]
    print(n, "| share on topic among decided: %d/%d" % (n["in"], done), "| hard only: %d/%d" % (hard["in"], hard["n"]))

make() if sys.argv[1] == "make" else score()
