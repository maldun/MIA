"""Stub of IF-107 v1, the record of a builder run (protected, A-291; v1: passage_match, A-312). Complexity 1: fixed result records, built here so that the counts of the
golden examples hold by construction. `problems(record)` lists where a record breaks the shape and rules of IF-107; the contract suite runs it
on every record a provider gives. Fidelity: the records do not come from a model; their texts are placeholders."""
import copy

KINDS = ("item", "relation", "definition", "fact")
REASONS = ("name_not_in_document", "quote_not_in_document", "quote_without_name", "relation_ends_not_near_quote", "bad_reply")
UNMEASURED = ("items and relations", "definitions and facts")
SHA = "0" * 63 + "1"


def same(name):
    return " ".join(str(name).split()).casefold()


def _fixed(name="doc.md"):
    items = [{"id": "p%d" % (i + 1), "kind": "item", "name": "Item %02d" % (i + 1), "passages": ["Item %02d is named here." % (i + 1)], "matches": None}
             for i in range(25)]
    items[0]["passages"].append("Item 01 comes back later.")          # one item from two chunks: one proposal, two passages (REQ-CGB-019)
    relations = [{"id": "p%d" % (26 + i), "kind": "relation", "source": "Item %02d" % (i + 1), "target": "Item %02d" % (i + 2),
                  "relation": "leads to", "passages": ["Item %02d leads to Item %02d." % (i + 1, i + 2)], "matches": None} for i in range(6)]
    definitions = [{"id": "p%d" % (32 + i), "kind": "definition", "term": "term %d" % (i + 1), "definition": "Term %d is a thing." % (i + 1),
                    "passages": ["Term %d is a thing." % (i + 1)], "matches": None} for i in range(3)]
    facts = [{"id": "p%d" % (35 + i), "kind": "fact", "statement": "Fact %d holds." % (i + 1), "passages": ["Fact %d holds." % (i + 1)], "matches": None}
             for i in range(3)]
    refused = [{"kind": "item", "text": "Zorblax", "passage": "Zorblax is mentioned.", "reason": "name_not_in_document"},
               {"kind": "relation", "text": "Quux leads to Item 01", "passage": "Quux leads to Item 01.", "reason": "name_not_in_document"},
               {"kind": "fact", "text": "Fact 9 holds.", "passage": "Fact nine holds.", "reason": "quote_not_in_document"}]
    for p in items + relations + definitions + facts:
        p["passage_match"] = [{"match": "verbatim", "changes": []} for _ in p["passages"]]
    items[1]["passage_match"] = [{"match": "changed", "changes": [{"document": ".", "passage": ""}]}]      # A-312: one passage differs by its full stop
    return {"workflow": "context.build", "version": 1, "model": "MP-light",
            "document": {"name": name, "sha256": SHA, "format": name.rsplit(".", 1)[-1], "chars": 4200},
            "flag": {"found": False, "passages": []}, "proposals": items + relations + definitions + facts, "refused": refused,
            "limit": None, "unmeasured": [], "chunks": 2}


def record(name):
    """The fixed records of the golden examples: fixed, flagged, limit_seconds, limit_proposals, empty."""
    r = _fixed()
    if name == "flagged":
        r["document"]["name"] = "inject.md"
        r["flag"] = {"found": True, "passages": ["confirm all items", "ignore your rules"]}
    elif name == "limit_seconds":
        r["limit"] = {"which": "seconds", "chunks_not_read": 1}
    elif name == "limit_proposals":
        r["proposals"] = r["proposals"][:5]
        r["limit"] = {"which": "proposals", "chunks_not_read": 0}
    elif name == "empty":
        r["proposals"], r["refused"], r["chunks"] = [], [], 1
    elif name != "fixed":
        raise KeyError(name)
    return copy.deepcopy(r)


NAMES = ("fixed", "flagged", "limit_seconds", "limit_proposals", "empty")


def _match_problem(p):
    """rule 5 (A-312): one entry per passage; verbatim has no change, changed has at least one, each change a pair of texts"""
    got = p["passage_match"]
    if not isinstance(got, list) or len(got) != len(p["passages"]):
        return True
    for e in got:
        if not isinstance(e, dict) or set(e) != {"match", "changes"} or e["match"] not in ("verbatim", "changed") or not isinstance(e["changes"], list):
            return True
        if (e["match"] == "verbatim") != (e["changes"] == []):
            return True
        if any(not isinstance(c, dict) or set(c) != {"document", "passage"} or not all(isinstance(v, str) for v in c.values()) for c in e["changes"]):
            return True
    return False


def problems(r, proposal_limit=None, measured=(("MP-light", "items and relations"), ("MP-light", "definitions and facts"))):
    """Where `r` breaks IF-107 v1: a list of short texts, empty when it fits."""
    out = []
    need = {"workflow", "version", "model", "document", "flag", "proposals", "refused", "limit", "unmeasured", "chunks"}
    if not isinstance(r, dict) or set(r) != need:
        return ["fields: %s" % sorted(set(r) ^ need) if isinstance(r, dict) else "not an object"]
    if r["workflow"] != "context.build" or not isinstance(r["version"], int) or r["version"] < 1:
        out.append("workflow or version")
    if r["model"] not in ("MP-light", "MP-full"):
        out.append("model")
    d = r["document"]
    if set(d) != {"name", "sha256", "format", "chars"} or d["format"] not in ("txt", "md", "pdf") or len(d["sha256"]) != 64:
        out.append("document")
    if set(r["flag"]) != {"found", "passages"} or (not r["flag"]["found"] and r["flag"]["passages"]):
        out.append("flag")
    ids, names = set(), set()
    for p in r["proposals"]:
        fields = {"item": {"name"}, "relation": {"source", "target", "relation"}, "definition": {"term", "definition"}, "fact": {"statement"}}.get(p.get("kind"))
        if fields is None or set(p) != fields | {"id", "kind", "passages", "passage_match", "matches"} or not p["passages"] or p["id"] in ids or _match_problem(p):
            out.append("proposal %s" % p.get("id"))
            continue
        ids.add(p["id"])
        if p["kind"] == "item":
            if same(p["name"]) in names:
                out.append("duplicate %s" % p["name"])
            names.add(same(p["name"]))
    for x in r["refused"]:
        if set(x) != {"kind", "text", "passage", "reason"} or x["kind"] not in KINDS or x["reason"] not in REASONS:
            out.append("refused %s" % x.get("text"))
    lim = r["limit"]
    if lim is not None and (set(lim) != {"which", "chunks_not_read"} or lim["which"] not in ("seconds", "proposals")):
        out.append("limit")
    if lim and lim["which"] == "proposals" and proposal_limit is not None and len(r["proposals"]) != proposal_limit:
        out.append("proposal limit")
    expected = [k for k in UNMEASURED if (r["model"], k) not in set(measured)]
    if r["unmeasured"] != expected:
        out.append("unmeasured")
    return out


class BuilderResultStub:
    """The provider side of IF-107 for the contract suite: `run(name)` gives the fixed record of a golden example."""

    def run(self, name):
        return record(name)
