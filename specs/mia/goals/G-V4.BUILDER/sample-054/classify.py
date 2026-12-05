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
