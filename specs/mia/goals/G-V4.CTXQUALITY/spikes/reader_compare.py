"""Throwaway comparison of three readers on the 9 Q1 papers whose conclusion today's reader guessed wrong (G-V4.CTXQUALITY, owner 2026-12-20).

  A  today: pdftotext in the wall (pdf_text.py) + fulltext.cut_sections                       (stored in reader/A/*.json)
  B  today's text + small fixes in the cutter: small caps rejoined, numbered and all-caps
     headings, the body ends at References / Acknowledgements / Appendix / biographies,
     the conclusion searched by name                                                          (computed here from reader/raw/*.txt)
  C  Docling without OCR, sections from its Markdown headings, the same end and conclusion
     rules as B                                                                                (reader/C/*.md)

Scored against reader/expected.json (the real headings and the first words after them, owner to check):
introduction found, conclusion found and starting where it should, no reference list in the conclusion, split letters left.

  <venv python> reader_compare.py [READER_DIR]
"""
import json
import os
import re
import sys

D = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.local/state/mia-live/ctxquality/reader")
MAX_CHARS = 6000

SMALL_CAPS = re.compile(r"\b([A-Z]) ([A-Z]{2,})\b")          # pdftotext writes the small caps of IEEE headings as "C ONCLUSION"
NUMBERED = re.compile(r"^(?:[IVX]+|\d+(?:\.\d+)*)\.?\s+(\S.*)$")
STOP = re.compile(r"^(references|bibliography|acknowledge?ments?|acknowledgment|appendix|appendices|biograph|about the authors?)\b", re.I)
CONCLUSION = re.compile(r"conclu", re.I)
SUMMARY = re.compile(r"summary|concluding|discussion", re.I)
MAIN = re.compile(r"introduction|method|results|evaluation|discussion|conclu", re.I)
CITATION = re.compile(r"(doi\.org|doi:|\bet al\.,?\s*\(?\d{4}|\bIn Proceedings\b|\bpp\.\s*\d+|\barXiv:\d|\bvol\.\s*\d+)", re.I)
SPLIT = re.compile(r"\b[A-Z] [A-Z]{2,}\b")
SMALL_WORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with", "vs", "via"}


def rejoin(line):
    return SMALL_CAPS.sub(r"\1\2", line)


def heading_b(line):
    """the heading's name, or None; B's rules on one line of pdftotext output"""
    s = rejoin(line.strip())
    if not s or len(s) > 80 or s.endswith((".", ",", ";", ":")) or re.match(r"^(table|fig\.?|figure)\b", s, re.I):
        return None
    m = NUMBERED.match(s)
    rest = m.group(1) if m else s
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z&'/-]*", rest)]
    if not words or len(words) > 10 or not rest[0].isupper():
        return None
    if STOP.match(rest) or rest.isupper() and len(rest) >= 4:
        return rest
    if m:                                                    # numbered: Title Case or ALL CAPS, not a footnote sentence
        content = [w for w in words if w.lower() not in SMALL_WORDS]
        caps = sum(w[0].isupper() for w in content) / max(1, len(content))
        return rest if caps >= 0.6 else None
    return rest if rest.lower() in {"abstract", "introduction", "conclusion", "conclusions", "summary", "discussion", "results", "methods", "related work", "background"} else None


def sections_from(blocks):
    """blocks: [(name, text)] in document order -> B/C result: sections up to the end of the body, conclusion by name"""
    body, ended_by = [], None
    main = [i for i, (n, _) in enumerate(blocks) if n and MAIN.search(n)]
    for i, (name, text) in enumerate(blocks):
        if name and STOP.match(name) and not any(j > i for j in main):   # an early "References" (a table row, w09) must not end the body
            ended_by = name
            break
        body.append((name or "Start", text.strip()))
    body = [(n, t) for n, t in body if t]
    names = [n for n, _ in body]
    pick = next((i for i in range(len(body) - 1, -1, -1) if CONCLUSION.search(names[i])), None)
    if pick is None:
        pick = next((i for i in range(len(body) - 1, -1, -1) if SUMMARY.search(names[i])), None)
    conclusion = body[pick][1] if pick is not None else (body[-1][1] if body else "")
    parts = []
    for n, t in body:
        for k in range(0, max(1, len(t)), MAX_CHARS):
            parts.append({"name": n if len(t) <= MAX_CHARS else "%s (%d)" % (n, k // MAX_CHARS + 1), "text": t[k:k + MAX_CHARS]})
    return {"sections": parts, "conclusion": conclusion[:MAX_CHARS], "ended_by": ended_by, "conclusion_from": names[pick] if pick is not None else "(last part)"}


def reader_b(raw):
    blocks, name, lines, caption = [], None, [], False
    for line in raw.splitlines():
        h = None if caption else heading_b(line)
        if line.strip():                                     # the line after "TABLE III" or "Fig. 2" is a caption, not a heading
            caption = bool(re.match(r"^\s*(table\s+[ivx\d]+|fig\.?\s*\d+|figure\s+\d+)\s*[.:]?\s*$", line, re.I))
        if h is None:
            lines.append(line)
            continue
        blocks.append((name, "\n".join(lines)))
        name, lines = h, []
    blocks.append((name, "\n".join(lines)))
    return sections_from(blocks)


def reader_c(md):
    blocks, name, lines = [], None, []
    for line in md.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if not m:                                            # Docling sometimes makes a heading a list item ("- 1 INTRODUCTION", w05): B's rule decides
            item = re.match(r"^-\s+((?:[IVX]+|\d+(?:\.\d+)*)\.?\s+[A-Z][A-Z &/-]{3,})$", line.strip())
            m = item if item and heading_b(item.group(1)) else None
        if not m:
            lines.append(line)
            continue
        blocks.append((name, "\n".join(lines)))
        h = NUMBERED.match(m.group(1).strip())
        name, lines = (h.group(1) if h else m.group(1).strip()), []
    blocks.append((name, "\n".join(lines)))
    return sections_from(blocks)


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", rejoin(text).lower()).strip()


def score(result, exp):
    names = [s["name"] for s in result["sections"]]
    text_all = "\n".join(s["text"] for s in result["sections"])
    intro = [s for s in result["sections"] if "introduction" in rejoin(s["name"]).lower()]
    intro_ok = None if not exp["intro_starts"] else any(norm(exp["intro_starts"])[:40] in norm(s["text"])[:400] for s in intro)
    concl = result.get("conclusion", "")
    concl_ok = norm(exp["conclusion_starts"])[:40] in norm(concl)[:300]
    return {"intro": "n/a" if intro_ok is None else "yes" if intro_ok else "no", "conclusion": "yes" if concl_ok else "no", "citations_in_conclusion": len(CITATION.findall(concl)),
            "split_letters": len(SPLIT.findall(text_all)), "labels": len({re.sub(r" \(\d+\)$", "", n) for n in names}), "parts": len(names)}


def main():
    exp = json.load(open(os.path.join(D, "expected.json")))
    rows, out = [], {}
    for f in sorted(exp):
        a = json.load(open(os.path.join(D, "A", f + ".json")))
        b = reader_b(open(os.path.join(D, "raw", f + ".txt")).read())
        cpath = os.path.join(D, "C", f + ".md")
        c = reader_c(open(cpath).read()) if os.path.exists(cpath) else None
        os.makedirs(os.path.join(D, "B"), exist_ok=True)
        json.dump(b, open(os.path.join(D, "B", f + ".json"), "w"), indent=1)
        out[f] = {"A": score(a, exp[f]), "B": score(b, exp[f]), "C": score(c, exp[f]) if c else None,
                  "B_conclusion_from": b["conclusion_from"], "C_conclusion_from": c["conclusion_from"] if c else None}
    json.dump(out, open(os.path.join(D, "scores.json"), "w"), indent=1)
    print("%-4s | %-26s | %-26s | %-26s" % ("", "A today", "B small fixes", "C Docling"))
    print("%-4s | %-26s | %-26s | %-26s" % ("", "intro concl cit split", "intro concl cit split", "intro concl cit split"))
    tot = {k: [0, 0] for k in "ABC"}
    for f, r in out.items():
        cells = []
        for k in "ABC":
            s = r[k]
            if s is None:
                cells.append("(not run)")
                continue
            tot[k][0] += s["intro"] == "yes"; tot[k][1] += s["conclusion"] == "yes"
            cells.append("%-5s %-5s %3d %5d" % (s["intro"], s["conclusion"], s["citations_in_conclusion"], s["split_letters"]))
        print("%-4s | %-26s | %-26s | %-26s" % (f, *cells))
    n_i = sum(1 for f in out if exp[f]["intro_starts"]); n_c = len(out)
    print("found | " + " | ".join("intro %d/%d, conclusion %d/%d" % (tot[k][0], n_i, tot[k][1], n_c) for k in "ABC"))


if __name__ == "__main__":
    main()
