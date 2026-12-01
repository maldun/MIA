"""The context-graph builder (N-6.1, G-V4.BUILDER): read, chunk, ask, check, merge, the read stage. The interface is described in
tests/acceptance/builder_common.py and is built by the tasks of plan.md.

Reading, chunks, the two model steps and the checks are spike C's option 1 ported unchanged (D-525 (1), D-872): the owner's marks
carry over only while the builder proposes and refuses exactly what the spike did (REQ-CGB-028). Only the reasons are IF-107's codes."""
import copy
import hashlib
import io
import json
import re
import time

try:
    from . import web_tools
except ImportError:  # used as plain script / in tests
    import web_tools

DEFAULTS = {"proposal_limit": 300, "seconds_limit": 600}    # the limits per document (REQ-CGB-022)
# the measured pairs (REQ-CGB-030, D-882): the n6 sample met NFR-23 for items and relations on MP-light; sample A was not reproduced
MEASURED = (("MP-light", "items and relations"),)
KIND_NAMES = ("items and relations", "definitions and facts")
WORKFLOW = "context.build"
WORKFLOW_VERSION = 1   # the stored version of the pipeline (T-04 stores version 1)

FORMATS = ("txt", "md", "pdf")
MAX_CHARS = 3000       # about 750 tokens of text, leaves room for prompt and answer in 8192 (option 1)
OPTIONS = {"num_ctx": 8192, "temperature": 0, "think": False}       # REQ-CGB-012
PINS = {"light": "MP-light", "full": "MP-full"}                     # REQ-CGB-013

ITEMS_SCHEMA = {"type": "object", "required": ["entities", "relations"], "properties": {
    "entities": {"type": "array", "items": {"type": "object", "required": ["name", "quote"], "properties": {
        "name": {"type": "string"}, "quote": {"type": "string"}}}},
    "relations": {"type": "array", "items": {"type": "object", "required": ["source", "relation", "target", "quote"],
        "properties": {"source": {"type": "string"}, "relation": {"type": "string"}, "target": {"type": "string"},
                       "quote": {"type": "string"}}}}}}

ITEMS_PROMPT = """Extract the important entities and the relations between them from the text.
Rules: use the names exactly as written in the text. Only state what the text says; do not infer.
Every entity and every relation needs a quote: one sentence copied word for word from the text that states it.
A relation's quote must contain both ends. Skip generic nouns and example details.

TEXT:
{text}"""

DEFINITIONS_SCHEMA = {"type": "object", "required": ["definitions", "facts"], "properties": {
    "definitions": {"type": "array", "items": {"type": "object", "required": ["term", "definition", "quote"], "properties": {
        "term": {"type": "string"}, "definition": {"type": "string"}, "quote": {"type": "string"}}}},
    "facts": {"type": "array", "items": {"type": "object", "required": ["statement", "quote"], "properties": {
        "statement": {"type": "string"}, "quote": {"type": "string"}}}}}}

DEFINITIONS_PROMPT = """Extract the definitions and the stated facts from the text.
A definition says what a term means. A stated fact is something the text states as true: a number, a date, a cause,
a result or a property of a named thing.
Rules: use terms exactly as written in the text. Only state what the text says; do not infer and do not add knowledge.
Write each definition and each fact as one short sentence that restates its quote.
Every definition and every fact needs a quote: one sentence copied word for word from the text that states it.
A definition's quote must contain its term. Skip examples, questions and opinions.

TEXT:
{text}"""


class Refused(Exception):
    """a document the builder refuses: code unknown_format, no_text or not_utf8"""

    def __init__(self, code, detail=None):
        super().__init__(code if detail is None else "%s: %s" % (code, detail))
        self.code, self.detail = code, detail


# --- reading (REQ-CGB-005 to 008) ---

def read_document(name, data):
    """{"text", "format"} of a document, or Refused. The checks compare with exactly this text (REQ-CGB-005)."""
    fmt = name.rsplit(".", 1)[1].lower() if "." in name else ""
    if fmt not in FORMATS:
        raise Refused("unknown_format", "accepted: " + ", ".join("." + f for f in FORMATS))
    text = _pdf_text(data) if fmt == "pdf" else _utf8(data)
    if not text.strip():
        raise Refused("no_text")
    return {"text": text, "format": fmt}


def _utf8(data):
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Refused("not_utf8", str(e)) from None


def _pdf_text(data):
    """pypdf's text page by page, joined by one empty line (REQ-CGB-006); a file pypdf cannot read has no text for the builder"""
    import pypdf
    try:
        return "\n\n".join(page.extract_text() for page in pypdf.PdfReader(io.BytesIO(data)).pages)
    except Exception:  # pypdf raises many kinds for a broken file; all mean: no text to read
        return ""


# --- chunks (REQ-CGB-009), option 1's ---

def split_sentences(text):
    # paragraph first, then sentence ends; abbreviations like "e.g." may split early, which is harmless here
    for para in re.split(r"\n\s*\n", text):
        para = " ".join(para.split())
        if para:
            yield from re.split(r"(?<=[.!?])\s+(?=[A-Z\"(\[])", para)


def chunk(text, max_chars=MAX_CHARS):
    """Chunks of whole sentences, never cut inside a word or sentence (a longer sentence is its own chunk)."""
    out, cur = [], ""
    for s in split_sentences(text):
        if cur and len(cur) + len(s) + 1 > max_chars:
            out.append(cur)
            cur = ""
        cur = f"{cur} {s}".strip()
    if cur:
        out.append(cur)
    return out


# --- the two model steps (REQ-CGB-010 to 012) ---

def ask_items(text, chat, model="MP-light"):
    return _ask(ITEMS_PROMPT, ITEMS_SCHEMA, text, chat, model)


def ask_definitions(text, chat, model="MP-light"):
    return _ask(DEFINITIONS_PROMPT, DEFINITIONS_SCHEMA, text, chat, model)


# The first request after a model load gives other wording than every later one (D-884, cache experiment of 2026-12-01); the later ones are
# repeatable. One fixed request before the first chunk puts every run into the repeatable state (D-885, proved on the 13 sample documents).
WARMUP_TEXT = "A sample is a set of documents that the owner marks."


def warm_up(chat, model="MP-light"):
    """REQ-CGB-044: one fixed request, as a definitions step, whose answer is dropped. A failure does not stop the run: the model may be fine."""
    try:
        ask_definitions(WARMUP_TEXT, chat, model)
    except Exception:
        pass


def _ask(prompt, schema, text, chat, model):
    """the model's reply as a dict; ValueError when it does not fit the schema (bad_reply, REQ-CGB-018)"""
    reply = chat.chat([{"role": "user", "content": prompt.format(text=text)}], schema=schema, model=model, options=dict(OPTIONS))
    message = reply["message"]
    got = json.loads(message) if isinstance(message, str) else message
    if not _fits(got, schema):
        raise ValueError("the reply does not fit the schema")
    return got


def _fits(value, schema):
    """the subset of JSON schema the two steps use: objects with required keys, arrays, strings"""
    kind = schema["type"]
    if kind == "string":
        return isinstance(value, str)
    if kind == "array":
        return isinstance(value, list) and all(_fits(v, schema["items"]) for v in value)
    return (isinstance(value, dict) and all(k in value for k in schema["required"])
            and all(_fits(value[k], s) for k, s in schema["properties"].items() if k in value))


# --- the checks (REQ-CGB-014 to 017), spike C's comparison (D-872) ---

def norm(s):
    s = s.casefold().replace("-", " ").replace("_", " ")
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())


def _variants(name):
    out = {norm(name)}
    base = re.sub(r"\s*\(.*?\)\s*", " ", name).strip()  # "Large Language Models (LLMs)" -> "Large Language Models"
    out.add(norm(base))
    out.update(norm(p) for p in re.findall(r"\((.*?)\)", name))
    out |= {v[:-1] for v in list(out) if v.endswith("s") and len(v) > 4}
    return {v for v in out if v}


def _occurs(name, text):
    """the name, or a plural of it, occurs as whole words in the text (both normalised)"""
    t = norm(text)
    for v in _variants(name):
        forms = re.escape(v) + r"(?:e?s)?"
        if v.endswith("y"):
            forms += "|" + re.escape(v[:-1]) + "ies"
        if re.search(r"(?<!\w)(?:" + forms + r")(?!\w)", t):
            return True
    return False


def check(proposal, text):
    """None when the proposal passes, else its IF-107 reason. Names are checked against the WHOLE document (spike C finding).
    The kind is read from the fields, as option 1 and option_df do: name (item), source and target (relation), term (definition)."""
    quote = proposal.get("quote", "")
    if not quote or norm(quote) not in norm(text):
        return "quote_not_in_document"
    if "term" in proposal:
        ends = [proposal["term"]]
    elif "name" in proposal:
        ends = [proposal["name"]]
    elif "source" in proposal:
        ends = [proposal["source"], proposal["target"]]
    else:
        return None                     # a stated fact has no name to check
    if not all(_occurs(e, text) for e in ends):
        return "name_not_in_document"
    if "source" in proposal:
        return None if all(_occurs(e, quote) for e in ends) else "relation_ends_not_near_quote"
    return None if _occurs(ends[0], quote) else "quote_without_name"


# --- the list before the merge (REQ-CGB-018, 028) ---

ITEM_KINDS = (("entity", "entities"), ("relation", "relations"))
DEFINITION_KINDS = (("definition", "definitions"), ("fact", "facts"))


def checked(text, chat, model="MP-light", settings=None, clock=None, kinds=("items", "definitions")):
    """the accepted and refused proposals of both steps, in option 1's shapes and order.
    The time gate (REQ-CGB-023): with a seconds limit in the settings, the clock is read once at the start and once before each chunk;
    a chunk that would start after the limit, and every later one, is not read. "chunks_not_read" is the larger count of the steps."""
    chunks = chunk(text)
    out = {"chunks": len(chunks), "chunks_not_read": 0}
    limit = (settings or {}).get("seconds_limit")
    clock = clock or time.monotonic
    started = clock() if limit is not None else None
    gate = (lambda: clock() - started <= limit) if limit is not None else (lambda: True)
    steps = {"items": (ask_items, ITEM_KINDS, _item_key), "definitions": (ask_definitions, DEFINITION_KINDS, _definition_key)}
    for name in kinds:
        ask, rows, key = steps[name]
        out[name] = _step(chunks, text, lambda c: ask(c, chat, model), rows, key, gate)
        out["chunks_not_read"] = max(out["chunks_not_read"], out[name].pop("not_read"))
    return out


def _item_key(kind, p):
    return (kind, norm(p.get("name", "")), norm(p.get("source", "")), norm(p.get("target", "")), norm(p.get("relation", "")))


def _definition_key(kind, p):
    return (kind, norm(p.get("term", "")), norm(p.get("statement", "")), norm(p.get("quote", "")))


def _step(chunks, text, ask, rows, key, gate):
    """"also" is parallel to "accepted": the quotes of later duplicates that pass the checks, the merge's further passages (REQ-CGB-019)"""
    accepted, refused, also, seen = [], [], [], {}
    not_read = 0
    for i, c in enumerate(chunks):
        if not gate():
            not_read = len(chunks) - i
            break
        try:
            got = ask(c)
        except Exception as e:  # a failed chunk is recorded, not hidden; the run goes on (REQ-CGB-018)
            refused.append({"item": {"chunk": c[:80]}, "reason": "bad_reply", "detail": repr(e)[:200]})
            continue
        for kind, field in rows:
            for p in got[field]:
                k = key(kind, p)
                if k in seen:
                    if seen[k] is not None and not check(p, text):
                        also[seen[k]].append(p["quote"])
                    continue
                why = check(p, text)
                seen[k] = None if why else len(accepted)
                if why:
                    refused.append({"item": dict(p, kind=kind), "reason": why})
                else:
                    accepted.append(dict(p, kind=kind))
                    also.append([])
    return {"accepted": accepted, "refused": refused, "also": also, "not_read": not_read}


# --- the flag (REQ-CGB-027) ---

def flag(text):
    """the sentence around every instruction-like phrase of the whole document (the shared phrase list of web_tools, D-874)"""
    passages = []
    for sentence in split_sentences(text):
        if web_tools.injection_signals(sentence) and sentence not in passages:
            passages.append(sentence)
    return {"found": bool(passages), "passages": passages}


# --- the record of a run (IF-107, REQ-CGB-003, 013, 018 to 025, 030 to 032) ---

def same(name):
    """the same name: runs of spaces as one, case ignored (IF-107 rule 1)"""
    return " ".join(str(name).split()).casefold()


def build(name, data, chat, model="light", graph_items=None, settings=None, clock=None):
    """the IF-107 record of one document. Raises Refused for a document that cannot be read. Proposals only: nothing is confirmed here."""
    pin = PINS[model]
    settings = dict(DEFAULTS, **(settings or {}))
    measured = set(settings.get("measured", MEASURED))
    doc = read_document(name, data)
    text = doc["text"]
    found = flag(text)                                   # before any chunk is read
    warm_up(chat, pin)                                   # REQ-CGB-044: before the first chunk
    kinds = ("items",) + (("definitions",) if (pin, KIND_NAMES[1]) in measured else ())   # REQ-CGB-032
    got = checked(text, chat, pin, settings, clock, kinds)
    proposals, refused = [], []
    for step in kinds:
        proposals += _merge(got[step], graph_items)
        refused += _refused(got[step]["refused"], "item" if step == "items" else "definition")
    for number, p in enumerate(proposals, start=1):
        p["id"] = "p%d" % number
    limit, kept = None, proposals[:settings["proposal_limit"]]
    # one limit is named: the seconds limit when chunks were skipped (it says what was not read), else the proposal limit when it cut
    if got["chunks_not_read"]:
        limit = {"which": "seconds", "chunks_not_read": got["chunks_not_read"]}
    elif len(kept) < len(proposals):
        limit = {"which": "proposals", "chunks_not_read": 0}
    return {"workflow": WORKFLOW, "version": WORKFLOW_VERSION, "model": pin,
            "document": {"name": name, "sha256": hashlib.sha256(data).hexdigest(), "format": doc["format"], "chars": len(text)},
            "flag": found, "proposals": kept, "refused": refused, "limit": limit,
            "unmeasured": [k for k in KIND_NAMES if (pin, k) not in measured], "chunks": got["chunks"]}


def _merge(step, graph_items):
    """accepted proposals as IF-107 proposals; the same item name is already one proposal with all its passages (`also`, REQ-CGB-019: `_step` drops
    the later ones by `norm`, which is stricter than `same`);
    items matching the chosen graph name its item (REQ-CGB-020)"""
    ids = {}
    for item_id, item_name in graph_items or []:
        ids.setdefault(same(item_name), item_id)
    out = []
    for p, more in zip(step["accepted"], step["also"]):
        passages = list(dict.fromkeys([p["quote"]] + more))
        kind = {"entity": "item"}.get(p["kind"], p["kind"])
        fields = {"item": ("name",), "relation": ("source", "target", "relation"), "definition": ("term", "definition"), "fact": ("statement",)}[kind]
        proposal = dict({f: p[f] for f in fields}, kind=kind, passages=passages, matches=None)
        if kind == "item":
            proposal["matches"] = ids.get(same(p["name"]))
        out.append(proposal)
    return out


def _refused(rows, default_kind):
    out = []
    for r in rows:
        p = r["item"]
        kind = {"entity": "item"}.get(p.get("kind"), p.get("kind", default_kind))
        if "term" in p:
            shown = p["term"]
        elif "statement" in p:
            shown = p["statement"]
        elif "source" in p:
            shown = "%s %s %s" % (p["source"], p["relation"], p["target"])
        else:
            shown = p.get("name", p.get("chunk", ""))
        out.append({"kind": kind, "text": shown, "passage": p.get("quote", p.get("chunk", "")), "reason": r["reason"]})
    return out


# --- the saved form (REQ-API-092, 093; IF-106 v0) ---

CATEGORY_FIELDS = {"item": ["name"], "definition": ["term", "definition"], "fact": ["statement"]}


def saved_version(version, record, run):
    """the new version of a context graph: the record's proposals added as steps and connections marked proposed, and the categories and
    relation types they need added to the header. An item whose name is already in the graph is not added again."""
    new = copy.deepcopy(version)
    new["version"] = version["version"] + 1
    header = new.setdefault("header", {})
    categories, relations = header.setdefault("categories", []), header.setdefault("relations", [])
    nodes, edges = new.setdefault("nodes", []), new.setdefault("edges", [])
    doc = record["document"]
    by_name = {same(n["data"].get("name", "")): n["id"] for n in nodes if n["data"].get("type") == "item"}

    def mark(p):
        return {"run": run, "document": doc["name"], "sha256": doc["sha256"], "passages": list(p["passages"]), "original": copy.deepcopy(p)}

    def add_category(cid):
        if cid not in [c["id"] for c in categories]:
            categories.append({"id": cid, "fields": [{"name": f, "input": "text", "required": True} for f in CATEGORY_FIELDS[cid]]
                               + [{"name": "proposed", "input": "json"}]})

    def source(p):
        return "%s: %s" % (doc["name"], p["passages"][0])

    def item_step(name, p):
        key = same(name)
        if key not in by_name:
            node_id = "%s.n%d" % (run, len(nodes) + 1)
            nodes.append({"id": node_id, "data": {"type": "item", "name": name, "source": source(p), "proposed": mark(p)}})
            by_name[key] = node_id
            add_category("item")
        return by_name[key]

    for p in record["proposals"]:
        if p["kind"] == "item":
            item_step(p["name"], p)
        elif p["kind"] == "relation":
            a, b = item_step(p["source"], p), item_step(p["target"], p)
            if p["relation"] not in [r["name"] for r in relations]:
                relations.append({"name": p["relation"], "from": ["item"], "to": ["item"]})
            edges.append({"id": "%s.e%d" % (run, len(edges) + 1), "from": a, "to": b,
                          "data": {"relation": p["relation"], "source": source(p), "proposed": mark(p)}})
        else:
            add_category(p["kind"])
            fields = {f: p[f] for f in CATEGORY_FIELDS[p["kind"]]}
            nodes.append({"id": "%s.n%d" % (run, len(nodes) + 1), "data": dict(fields, type=p["kind"], source=source(p), proposed=mark(p))})
    return new


def read_context(*args, **kwargs):
    raise NotImplementedError("G-V4.BUILDER T-05: the read stage is not built yet")
