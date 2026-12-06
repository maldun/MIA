"""TC-CGB-054: scores the owner's marks. The 80 item cards with a verbatim or shortened passage are exempt (owner, 2026-12-05) and counted as
right by the machine for the "invented" question only; the owner marks the 40 relation cards.
Rule approved by the owner 2026-12-05, D-948 (sample-plan.md): of the 40 relation cards at most 4 invented and at least 28 right (68 %, spike C's bar).
The old reading (120 cards, at most 4 invented, at least 91 right, exempt items counted right) is printed as well, for comparison.
usage: python3 -I score_054.py tc-cgb-054-marks.json sample.json"""
import json, sys
from collections import Counter

d = json.load(open(sys.argv[1]))
marks = {i["id"]: i.get("decision") for i in (d["items"] if isinstance(d, dict) else d)}
sample = json.load(open(sys.argv[2]))["items"]
exempt = [i for i in sample if i["auto"]]
manual = [i for i in sample if not i["auto"]]
c = Counter(marks.get(i["id"]) for i in manual)
n = sum(v for k, v in c.items() if k)
print("exempt by machine: %d items (%s); to mark: %d cards, marked %d" % (len(exempt), dict(Counter(i["auto"] for i in exempt)), len(manual), n))
print("relations: right %d, useless %d, wrong %d, invented %d" % (c["right"], c["trivial"], c["wrong"], c["invented"]))
if n < len(manual):
    print("NOT DECIDED: %d cards unmarked" % (len(manual) - n))
else:
    print("rule D-948 (relations: at most 4 invented, at least 28 right of 40): " + ("MET" if c["invented"] <= 4 and c["right"] >= 28 else "NOT MET"))
    print("old reading (120: at most 4 invented, at least 91 right, exempt items right): " + ("MET" if c["invented"] <= 4 and c["right"] + len(exempt) >= 91 else "NOT MET"))
for doc in dict.fromkeys(i["doc"] for i in manual):
    k = Counter(marks.get(i["id"]) for i in manual if i["doc"] == doc)
    print("  %-34s n=%d right %d useless %d wrong %d invented %d" % (doc, sum(k.values()), k["right"], k["trivial"], k["wrong"], k["invented"]))
