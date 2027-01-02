"""Persona graph proposals (G-V4.CTXQUALITY A-415, REQ-CTQ-059, REQ-CTQ-060): entries come from sources, each names source and passage and is
only proposed; nothing reaches a model before a person confirmed it.
"""
import re

try:
    from review_comparison import Refused
except ImportError:      # imported as part of the package
    from .review_comparison import Refused

KEYS = ("id", "kind", "topics", "text", "always", "passage")


def _norm(text):
    return re.sub(r"\s+", " ", text).strip()


def propose(sources, extract):
    """entries of all sources; recorded sources first, agent notes (marked) after them; a passage not found in its source is dropped"""
    ordered = sorted(sources, key=lambda s: bool(s.get("agent_note")))      # stable: the given order stays within each group
    entries, seen = [], set()
    for source in ordered:
        text = _norm(source["text"])
        for raw in extract(source["id"], source["text"]):
            if _norm(raw["passage"]) not in text:
                continue
            if raw["id"] in seen:
                raise Refused("duplicate entry id: %s" % raw["id"])
            seen.add(raw["id"])
            entry = {k: raw[k] for k in KEYS}
            entry.update(source=source["id"], state="proposed", mark="agent-note" if source.get("agent_note") else "")
            entries.append(entry)
    return entries


def confirmed_only(entries):
    return [e for e in entries if e["state"] == "confirmed"]
