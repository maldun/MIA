"""TC-CGB-054: which cards of the sample need no manual mark (owner's rule, 2026-12-05): a proposal whose passages are (a) verbatim in the document,
or (b) a shortened form of it: the same words in the same order with words left out and dots, commas or other characters changed or dropped."""
import re


def squash(s):
    return " ".join(s.split())


def words(s):
    """lower-case words of letters and digits; every other character (dots, commas, quotes, dashes, brackets) only separates"""
    return re.findall(r"[^\W_]+", s.casefold())


def verbatim(passage, doc):
    return squash(passage) in squash(doc)


def shortened(passage, doc, slack=3):
    """the passage's words are an ordered subsequence of one stretch of the document that is at most `slack` times as long (+10 words); both ends of the
    passage sit at the ends of that stretch, so a passage cannot be stitched together from far-apart places"""
    p, d = words(passage), words(doc)
    if not p:
        return False
    limit = slack * len(p) + 10
    for start in (i for i, w in enumerate(d) if w == p[0]):
        at, end = start, None
        for w in p:
            while at < min(len(d), start + limit) and d[at] != w:
                at += 1
            if at >= min(len(d), start + limit):
                break
            at += 1
        else:
            end = at
        if end:
            return True
    return False


def auto_class(passages, doc):
    if all(verbatim(q, doc) for q in passages):
        return "verbatim"
    if all(shortened(q, doc) for q in passages):
        return "shortened"
    return None


def stretch(passage, doc, slack=3):
    """for a shortened passage: (first char, last char, kept) of the document stretch it comes from, `kept` = the document words (by index) that the
    passage keeps; None when it is no shortened form (same rule as `shortened`)"""
    p = words(passage)
    toks = [(m.group().casefold(), m.start(), m.end()) for m in re.finditer(r"[^\W_]+", doc)]
    if not p:
        return None
    limit = slack * len(p) + 10
    for start in (i for i, t in enumerate(toks) if t[0] == p[0]):
        at, kept = start, []
        top = min(len(toks), start + limit)
        for w in p:
            while at < top and toks[at][0] != w:
                at += 1
            if at >= top:
                kept = None
                break
            kept.append(at)
            at += 1
        if kept:
            return toks, kept
    return None


def show(passage, doc):
    """html of one passage against the document: ('verbatim', text) or ('shortened', the document stretch with the words the passage left out struck
    through), or ('other', text)"""
    import html
    if verbatim(passage, doc):
        return "verbatim", html.escape(squash(passage))
    found = stretch(passage, doc)
    if not found:
        return "other", html.escape(squash(passage))
    import difflib
    toks, kept = found
    raw = squash(doc[toks[kept[0]][1]:toks[kept[-1]][2]])
    given = squash(passage)
    out = []
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, raw, given, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(html.escape(raw[a0:a1]))
        else:
            if a1 > a0:
                out.append("<del>%s</del>" % html.escape(raw[a0:a1]))
            if b1 > b0:
                out.append("<ins>%s</ins>" % html.escape(given[b0:b1]))
    return "shortened", "".join(out)
