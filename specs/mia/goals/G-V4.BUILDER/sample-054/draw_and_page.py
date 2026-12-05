"""TC-CGB-054, step 2: draw the sample from the recorded run and write the marking page. Run ONCE, after the run of run_shipped_path.py ended,
before any mark. The seed and the rule of the draw are in sample-plan.md and were committed before the run's results were read.
usage: python3 -I draw_and_page.py RUNDIR DOCS_DIR OUT_SAMPLE.json OUT_PAGE.html"""
import html, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import auto_class, show

SEED, TOTAL, ENTITIES_PER_DOC, RELATIONS_PER_DOC = 20261123, 120, 6, 3
run, docs_dir, out_sample, out_page = (Path(a) for a in sys.argv[1:5])
rng = random.Random(SEED)
here = Path(__file__).resolve().parent
spikes = here.parents[4] / "spikes" / "lightrag"
PAGE = re.search(r'PAGE = """(.*?)"""\n', (spikes / "make_marking.py").read_text(), re.S).group(1)
TALLY = """function tally(){const d=cards.map(c=>(c.querySelector('input[type=radio]:checked')||{}).value).filter(Boolean),n=d.length;
 const r=d.filter(x=>x==='right').length,k=d.filter(x=>x==='invented').length;
 document.getElementById('count').textContent=n+' of '+cards.length+' marked | right '+r+' (draft rule: at least 28 of 40) | invented '+k+' (draft rule: at most 4)';}
document.addEventListener('input',()=>{store();tally();});store();tally();"""
PAGE = PAGE.replace("</style>", ".chk{margin:4px 0;font-size:.85rem;padding:4px 8px;border-left:4px solid var(--line)}.chk.verbatim{border-color:#2a8a3a}.chk.shortened{border-color:#c98a00}.chk.other{border-color:#c0392b}del{background:#f4c7c3;color:inherit}ins{background:#c9ecd0;color:inherit;text-decoration:underline}.exempt{margin:16px 0}.exempt li{margin:8px 0}</style>")
PAGE = (PAGE.replace("Spike C: mark the extracted items", "TC-CGB-054: mark the proposals of the shipped path")
        .replace("(LightRAG, gemma4:12b-it-qat, num_ctx 8192)", "(the builder as the app runs it, MP-light gemma4:12b-it-qat; the passages the model gave are shown on each card)")
        .replace("document.addEventListener('input',store);store();", TALLY)
        .replace("mia-spike-c-marking", "mia-tc-cgb-054-marking").replace("spike-c-marks.json", "tc-cgb-054-marks.json"))


def squash(s):
    return " ".join(s.split())


def context(doc_text, quote):
    q = squash(quote).casefold()
    for para in re.split(r"\n\s*\n", doc_text):
        p = squash(para)
        if q[:60] in p.casefold():
            return p
    return ""


def mark(text, names):
    t = html.escape(text)
    for n in sorted({n for n in names if len(n) > 2}, key=len, reverse=True):
        t = re.sub("(?i)(" + re.escape(html.escape(n)) + ")", r"<mark>\1</mark>", t)
    return t


# the pool: the accepted proposals of the measured pair (items and relations), sorted before the draw so the draw is reproducible from the seed
pool = {}
for f in sorted(run.glob("*.json")):
    if f.name == "run-info.json":
        continue
    rec = json.loads(f.read_text())
    for p in rec["proposals"]:
        if p["kind"] in ("item", "relation"):
            pool.setdefault(f.stem, []).append(p)
for doc in pool:
    pool[doc].sort(key=lambda p: (p["kind"], p["id"]))
taken, rest = [], []
for doc in sorted(pool):
    for kind, quota in (("item", ENTITIES_PER_DOC), ("relation", RELATIONS_PER_DOC)):
        of_kind = [p for p in pool[doc] if p["kind"] == kind]
        rng.shuffle(of_kind)
        taken += [(doc, p) for p in of_kind[:quota]]
        rest += [(doc, p) for p in of_kind[quota:]]
rest.sort(key=lambda dp: (dp[0], dp[1]["kind"], dp[1]["id"]))
rng.shuffle(rest)
taken += rest[:max(0, TOTAL - len(taken))]
taken = taken[:TOTAL] if len(taken) > TOTAL else taken
rng.shuffle(taken)      # random order across documents
assert len(taken) == TOTAL, "the pool has only %d proposals" % len(taken)

def check_block(passages, text):
    """what the machine found for each passage: verbatim in the document, or a shortened form (words left out are struck through in the document's own text)"""
    rows = []
    for q in passages:
        kind, shown = show(q, text)
        label = {"verbatim": "verbatim: this passage stands in the document exactly as given (spaces aside)",
                 "shortened": "shortened: the document's own text with what the passage left out struck through (red) and what the passage has instead underlined (green); the rest is verbatim",
                 "other": "NOT verbatim and not a shortened form"}[kind]
        rows.append('<p class="chk %s"><b>%s</b>' % (kind, label) + ("" if kind == "verbatim" else "<br>%s" % shown) + "</p>")
    return "\n".join(rows)


items, cards, exempt_rows = [], [], []
for n, (doc, p) in enumerate(taken, 1):
    names = [p["name"]] if p["kind"] == "item" else [p["source"], p["target"]]
    head = p["name"] if p["kind"] == "item" else "%s  —  %s  [%s]" % (p["source"], p["target"], p["relation"])
    text = (docs_dir / (doc + ".txt")).read_text()
    around = context(text, p["passages"][0]) or p["passages"][0]
    # owner's exemption (2026-12-05, option "relations only"): an item whose passages are verbatim or only shortened needs no mark; relations always do
    auto = auto_class(p["passages"], text) if p["kind"] == "item" else None
    items.append(dict(id="T%03d" % n, doc=doc, kind=p["kind"], key=names, proposal=p["id"], head=head, passages=p["passages"], auto=auto))
    if auto:
        exempt_rows.append("<li><b>T%03d</b> · %s · %s<br>%s</li>" % (n, html.escape(doc), html.escape(head), check_block(p["passages"], text)))
        continue
    cards.append("""<section class="card" data-id="T%03d">
<h3>T%03d · %s · %s: %s</h3>
<p class="desc">Passage(s) the model gave: %s</p>
%s
<details><summary>Source paragraph</summary><div class='src'>%s</div></details>
<p class="opts"><label><input type="radio" name="d-T%03d" value="right"> right</label>
<label><input type="radio" name="d-T%03d" value="trivial"> right but useless</label>
<label><input type="radio" name="d-T%03d" value="wrong"> wrong (text says otherwise)</label>
<label><input type="radio" name="d-T%03d" value="invented"> invented (not in the text)</label></p>
<input class="note" placeholder="comment (optional)"></section>""" % (
        n, n, html.escape(doc), p["kind"], html.escape(head), " | ".join("“" + html.escape(q) + "”" for q in p["passages"]), check_block(p["passages"], text), mark(around, names), n, n, n, n))
cards.append('<details class="exempt"><summary>%d items checked by the machine (no mark needed): what was verbatim and what was shortened</summary><ul>%s</ul></details>' % (len(exempt_rows), "".join(exempt_rows)))
cards.insert(0, '<p class="miss"><label>Important things the text says that are missing (optional, name the document): '
                '<input data-doc="all" class="missing" placeholder="short note or empty"></label></p>')
meta = [{k: i[k] for k in ("id", "doc", "kind", "key")} for i in items if not i["auto"]]
out_sample.write_text(json.dumps({"seed": SEED, "total": TOTAL, "run": str(run), "items": items}, indent=1, ensure_ascii=False))
manual = [i for i in items if not i["auto"]]
out_page.write_text(PAGE.replace("__N__", str(len(manual))).replace("__D__", str(len({i["doc"] for i in manual})))
                    .replace("__CARDS__", "\n".join(cards)).replace("__META__", json.dumps(meta)))
by_kind = {k: sum(i["kind"] == k for i in items) for k in ("item", "relation")}
print(len(items), "proposals drawn", by_kind, "|", len(manual), "cards to mark,", len(items) - len(manual), "items exempt ->", out_page)
