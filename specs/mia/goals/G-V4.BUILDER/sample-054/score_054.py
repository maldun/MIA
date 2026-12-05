"""TC-CGB-054: scores the owner's marks by the rule of NFR-23: of the 120 marked proposals at most 4 invented and at least 91 right.
usage: python3 -I score_054.py tc-cgb-054-marks.json [sample.json]   (then score_marks.py gives the shares and the per-document table)"""
import json, sys
from collections import Counter

d = json.load(open(sys.argv[1]))
items = d["items"] if isinstance(d, dict) else d
c = Counter(i.get("decision") for i in items)
marked = sum(v for k, v in c.items() if k)
print("marked %d of %d: right %d, useless %d, wrong %d, invented %d" % (marked, len(items), c["right"], c["trivial"], c["wrong"], c["invented"]))
if marked < 120:
    print("NOT DECIDED: fewer than 120 marks")
else:
    ok = c["invented"] <= 4 and c["right"] >= 91
    print("rule (at most 4 invented, at least 91 right): " + ("MET" if ok else "NOT MET"))
for kind in ("item", "relation"):
    k = Counter(i["decision"] for i in items if i.get("kind") == kind and i.get("decision"))
    print("  %-8s n=%d right %d useless %d wrong %d invented %d" % (kind, sum(k.values()), k["right"], k["trivial"], k["wrong"], k["invented"]))
