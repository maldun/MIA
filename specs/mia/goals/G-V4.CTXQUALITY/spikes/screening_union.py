import sys,json,os,tempfile,re
L=tempfile.mkdtemp(); os.symlink("/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality",L+"/MIA"); sys.path.insert(0,L)
from MIA.extensions.review import review_models as m
S=os.path.expanduser("~/.local/state/mia-live/ctxquality"); Sc=S+"/screening/"
K=json.load(open(S+"/corpus-2022-11/keywords.json"))["questions"]
items=[r for r in json.load(open(Sc+"/sample.json"))["items"] if r.get("split")!="check"]
Qs=["q1","q2","q3","q4"]; sfx=lambda q:"" if q=="q1" else "-"+q
W=m._age_window(K["q1"]["criteria"],"2022-11-30")
skill={q:json.load(open(Sc+("local-12b.json" if q=="q1" else "local-12b-%s.json"%q))) for q in Qs}
F={q:json.load(open(Sc+"facets-12b%s.json"%sfx(q))) for q in Qs}
def inwin(r): return (int(r["year"] or 0),12)>=W
def s_inc(q,r):
    a=skill[q][r["id"]]["answer"]; return m._check_age(a,r["year"],W)["decision"]=="include"
def f_grade(q,r):
    a=F[q][r["id"]]; fs=[e["addressed"] for e in a["facets"]]; rel=a["relation"]["stated"]
    return 3 if all(fs) and rel else 2 if all(fs) else 1 if any(fs) else 0
def score(pred):
    P=[r for r in items if r["label"]=="include"];N=[r for r in items if r["label"]!="include"]
    return "recall %d/%d  false-incl %d/%d (hard %d)"%(sum(pred(r) for r in P),len(P),sum(pred(r) for r in N),len(N),sum(pred(r) for r in N if r.get("hard")))
print("per question (skill+age):"); [print(" ",q,score(lambda r,q=q:s_inc(q,r))) for q in Qs]
print("per question (facets>=2+age):"); [print(" ",q,score(lambda r,q=q:f_grade(q,r)>=2 and inwin(r))) for q in Qs]
print("UNION skill+age        ",score(lambda r:any(s_inc(q,r) for q in Qs)))
print("UNION facets>=2+age    ",score(lambda r:any(f_grade(q,r)>=2 for q in Qs) and inwin(r)))
print("UNION facets>=1 (any facet)+age",score(lambda r:any(f_grade(q,r)>=1 for q in Qs) and inwin(r)))
print("UNION skill AND facets>=2",score(lambda r:any(s_inc(q,r) for q in Qs) and any(f_grade(q,r)>=2 for q in Qs)))
print("UNION skill OR facets>=2 ",score(lambda r:(any(s_inc(q,r) for q in Qs) or any(f_grade(q,r)>=2 for q in Qs)) and inwin(r)))
