# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The context-graph builder (N-6.1, G-V4.BUILDER): read, chunk, ask, check, merge, the read stage. The interface is described in
tests/acceptance/builder_common.py and is built by the tasks of plan.md.

Reading, chunks, the two model steps and the checks are spike C's option 1 ported unchanged (D-525 (1), D-872): the owner's marks
carry over only while the builder proposes and refuses exactly what the spike did (REQ-CGB-028). Only the reasons are IF-107's codes."""
import contextvars
import copy
import difflib
import hashlib
import io
import json
import re
import time

try:
    # inside the package MIA (web_tools is not moved yet)
    from .. import web_tools
except ImportError:  # the flat layout: the repository on sys.path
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


def _squash(s):
    return " ".join(s.split())


def _stretch(passage, text):
    """the first stretch of the document whose words (letters and digits, case ignored) equal the passage's, with the punctuation that sticks to its
    ends; whole words first, then inside longer words, because `check` compares normalised strings without word boundaries"""
    words = re.findall(r"[^\W_]+", passage.casefold())
    glue = r"[\W_]+"
    for edge in (r"(?<![^\W_])", ""):
        found = re.search(edge + glue.join(map(re.escape, words)) + (r"(?![^\W_])" if edge else ""), text, re.IGNORECASE)
        if found:
            start, end = found.span()
            while start and not text[start - 1].isspace() and not text[start - 1].isalnum():
                start -= 1
            while end < len(text) and not text[end].isspace() and not text[end].isalnum():
                end += 1
            return text[start:end]
    return ""


def passage_match(passage, text):
    """IF-107 v1, REQ-CGB-048: {"match": "verbatim", "changes": []} when the passage stands in the document as given (white space aside), else
    "changed" with `changes`, each piece only the document or only the passage has, from a character comparison of the squashed texts.
    `changes` is never empty: `raw` is a slice of the document cut at non-white-space, so squash(raw) stands in squash(text); equal to `given` it
    would have made the passage verbatim above (or both empty, which is verbatim too), so some opcode is not "equal" """
    given = _squash(passage)
    if given in _squash(text):
        return {"match": "verbatim", "changes": []}
    raw = _squash(_stretch(passage, text))
    changes = [{"document": raw[a0:a1], "passage": given[b0:b1]}
               for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, raw, given, autojunk=False).get_opcodes() if op != "equal"]
    return {"match": "changed", "changes": changes}


def quote_check_event(record):
    """REQ-CGB-049: the run's one event of the check step: passages per match and the ids of the proposals with a changed passage"""
    got = [(p["id"], e["match"]) for p in record["proposals"] for e in p["passage_match"]]
    return {"kind": "quote_check", "verbatim": sum(1 for _, m in got if m == "verbatim"), "changed": sum(1 for _, m in got if m == "changed"),
            "proposals": list(dict.fromkeys(i for i, m in got if m == "changed"))}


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
    judged, not_read = [], 0
    for i, c in enumerate(chunks):
        if not gate():
            not_read = len(chunks) - i
            break
        try:
            got, detail = ask(c), None
        except Exception as e:  # a failed chunk is recorded, not hidden; the run goes on (REQ-CGB-018)
            got, detail = None, repr(e)[:200]
        judged.append(judge(c, got, text, rows, key, detail))
    return dict(fold(judged), not_read=not_read)


def judge(chunk, got, text, rows, key, detail=None):
    """one chunk's reply with every proposal checked against the whole document; got None = the reply was no answer (bad_reply). The stored workflow's
    map runs this per chunk, `fold` after it (REQ-CGB-002); keys are lists so that the judgement is plain JSON."""
    if got is None:
        return {"chunk": chunk[:80], "bad": True, "detail": detail, "rows": []}
    return {"chunk": chunk[:80], "bad": False, "detail": None,
            "rows": [_row(kind, p, key, text) for kind, field in rows for p in got[field]]}


def _row(kind, p, key, text):
    why = check(p, text)
    return {"kind": kind, "p": p, "key": list(key(kind, p)), "why": why, "match": None if why else passage_match(p["quote"], text)}


def fold(judged):
    """"also" is parallel to "accepted": the quotes of later duplicates that pass the checks, the merge's further passages (REQ-CGB-019);
    "match" and "also_match" are the matches of the first quote and of those (REQ-CGB-048)"""
    accepted, refused, also, seen, match, also_match = [], [], [], {}, [], []
    for j in judged:
        if j["bad"]:
            refused.append({"item": {"chunk": j["chunk"]}, "reason": "bad_reply", "detail": j["detail"]})
            continue
        for r in j["rows"]:
            k, p, why = tuple(r["key"]), r["p"], r["why"]
            if k in seen:
                if seen[k] is not None and not why:
                    also[seen[k]].append(p["quote"])
                    also_match[seen[k]].append(r["match"])
                continue
            seen[k] = None if why else len(accepted)
            if why:
                refused.append({"item": dict(p, kind=r["kind"]), "reason": why})
            else:
                accepted.append(dict(p, kind=r["kind"]))
                also.append([])
                match.append(r["match"])
                also_match.append([])
    return {"accepted": accepted, "refused": refused, "also": also, "match": match, "also_match": also_match}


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


# --- the app's model behind the builder's interface (the seam of the build route in web_app.py) ---

PROFILES = {"MP-light": "light", "MP-full": "full"}      # the pins of the builder are the profiles of the app's model (communicator.py)


class AppModel:
    """The builder calls chat(messages, schema, model=<pin>, options) and reads reply["message"]; the app's model (pipeline_model.OllamaModel) takes
    a profile, not a pin, and answers text. This adapter is the one place that knows both."""

    def __init__(self, pipeline_model):
        self.model = pipeline_model

    def chat(self, messages, schema=None, model="MP-light", options=None):
        options = {k: v for k, v in (options or {}).items() if k != "think"}      # the model's own switch (think=False) carries it
        text = self.model.chat(messages, schema=schema, profile=PROFILES[model], options=options)
        return {"message": text, "model": model}


def model_for(pipeline_model):
    """the object `build` takes as `chat`, over the app's model"""
    return AppModel(pipeline_model)


def build(name, data, chat, model="light", graph_items=None, settings=None, clock=None):
    """the IF-107 record of one document. Raises Refused for a document that cannot be read. Proposals only: nothing is confirmed here."""
    pin = PINS[model]
    settings = dict(DEFAULTS, **(settings or {}))
    measured = set(settings.get("measured", MEASURED))
    doc = read_document(name, data)
    found = flag(doc["text"])                            # before any chunk is read
    warm_up(chat, pin)                                   # REQ-CGB-044: before the first chunk
    kinds = step_kinds(pin, measured)
    got = checked(doc["text"], chat, pin, settings, clock, kinds)
    merged = merge_steps(got, kinds, graph_items)
    return record_of(name, hashlib.sha256(data).hexdigest(), doc, found, merged, pin, settings)


def step_kinds(pin, measured):
    """the model steps a run makes: the definitions step only for a measured pair (REQ-CGB-032)"""
    return ("items",) + (("definitions",) if (pin, KIND_NAMES[1]) in measured else ())


def merge_steps(got, kinds, graph_items=None):
    """the proposals and the refused of the steps that ran, in IF-107's shapes, without numbers and limits"""
    proposals, refused = [], []
    for step in kinds:
        proposals += _merge(got[step], graph_items)
        refused += _refused(got[step]["refused"], "item" if step == "items" else "definition")
    return {"proposals": proposals, "refused": refused, "chunks": got["chunks"], "chunks_not_read": got["chunks_not_read"]}


def record_of(name, sha256, doc, found, merged, pin, settings, measured=None):
    """numbers, limits and the rest of the record (REQ-CGB-003, 013, 022 to 025, 030, 031)"""
    settings = dict(DEFAULTS, **(settings or {}))
    measured = set(measured if measured is not None else settings.get("measured", MEASURED))
    proposals = merged["proposals"]
    for number, p in enumerate(proposals, start=1):
        p["id"] = "p%d" % number
    limit, kept = None, proposals[:settings["proposal_limit"]]
    # one limit is named: the seconds limit when chunks were skipped (it says what was not read), else the proposal limit when it cut
    if merged["chunks_not_read"]:
        limit = {"which": "seconds", "chunks_not_read": merged["chunks_not_read"]}
    elif len(kept) < len(proposals):
        limit = {"which": "proposals", "chunks_not_read": 0}
    return {"workflow": WORKFLOW, "version": WORKFLOW_VERSION, "model": pin,
            "document": {"name": name, "sha256": sha256, "format": doc["format"], "chars": len(doc["text"])},
            "flag": found, "proposals": kept, "refused": merged["refused"], "limit": limit,
            "unmeasured": [k for k in KIND_NAMES if (pin, k) not in measured], "chunks": merged["chunks"]}


def _merge(step, graph_items):
    """accepted proposals as IF-107 proposals; the same item name is already one proposal with all its passages (`also`, REQ-CGB-019: `_step` drops
    the later ones by `norm`, which is stricter than `same`);
    items matching the chosen graph name its item (REQ-CGB-020)"""
    ids = {}
    for item_id, item_name in graph_items or []:
        ids.setdefault(same(item_name), item_id)
    out = []
    for p, more, first, more_match in zip(step["accepted"], step["also"], step["match"], step["also_match"]):
        pairs = {}
        for quote, found in zip([p["quote"]] + more, [first] + more_match):
            pairs.setdefault(quote, found)
        passages, matches = list(pairs), list(pairs.values())
        kind = {"entity": "item"}.get(p["kind"], p["kind"])
        fields = {"item": ("name",), "relation": ("source", "target", "relation"), "definition": ("term", "definition"), "fact": ("statement",)}[kind]
        proposal = dict({f: p[f] for f in fields}, kind=kind, passages=passages, passage_match=matches, matches=None)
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
    relation types they need added to the header. An item whose name is already in the graph is not added again, nor a connection with the
    same ends and relation type."""
    new = copy.deepcopy(version)
    new["version"] = version["version"] + 1
    header = new.setdefault("header", {})
    categories, relations = header.setdefault("categories", []), header.setdefault("relations", [])
    nodes, edges = new.setdefault("nodes", []), new.setdefault("edges", [])
    doc = record["document"]
    by_name = {same(n["data"].get("name", "")): n["id"] for n in nodes if n["data"].get("type") == "item"}

    def mark(p):
        return {"run": run, "document": doc["name"], "sha256": doc["sha256"], "passages": list(p["passages"]),
                "passage_match": copy.deepcopy(p["passage_match"]), "original": copy.deepcopy(p)}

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
            if any((e["from"], e["to"], (e.get("data") or {}).get("relation")) == (a, b, p["relation"]) for e in edges):
                continue          # a rebuild finds its connection in the graph; a second one breaks the rule duplicate_connection
            edges.append({"id": "%s.e%d" % (run, len(edges) + 1), "from": a, "to": b,
                          "data": {"relation": p["relation"], "source": source(p), "proposed": mark(p)}})
        else:
            add_category(p["kind"])
            fields = {f: p[f] for f in CATEGORY_FIELDS[p["kind"]]}
            nodes.append({"id": "%s.n%d" % (run, len(nodes) + 1), "data": dict(fields, type=p["kind"], source=source(p), proposed=mark(p))})
    return new


# --- the nodes of the stored workflow context.build (REQ-CGB-001 to 004) ---
# Thin entries over the functions above: the library nodes (code.*) call these by name, so a run from the store and `build` give one record.
# They write nothing into a context graph (REQ-CGB-004) and take no tool: the only model calls are the two view nodes of the map.

# What the route's call gives the run besides the document: the model (its pin) and the items of the chosen graph. The workflow's inputs stay as stored
# (name, text, sha256); the nodes read these two here. A run without a call is MP-light over no items. The map copies the context into its threads.
_CALL = contextvars.ContextVar("context_builder_call", default={"model": "light", "items": None})
SKILLS = {"light": "context_build", "full": "context_build_full"}      # one skill per profile, one pipeline (the profile is the skill's)


def core_build(core):
    """the seam of the build route over Core: the stored workflow runs as a skill, so the run is logged and can be replayed (REQ-CGB-003, OC-5).
    `build(name, data, graph_items, model) -> IF-107 record`; a run that does not end done raises, as `build` raises for a document it cannot read."""
    def build(name, data, graph_items, model="light"):
        token = _CALL.set({"model": model, "items": graph_items})
        try:
            inputs = {"name": name, "text": data.decode("utf-8", "replace"), "sha256": hashlib.sha256(data).hexdigest()}
            result = core.run(SKILLS[model], inputs, started_by="command")
        finally:
            _CALL.reset(token)
        if result.status != "done":
            raise RuntimeError(result.error or "the build ended %s" % result.status)
        return result.answer
    return build


def node_read_document(name, text, sha256):
    """the text of the document as the route read it (PDF included, REQ-CGB-005 to 008); Refused for another format or no text"""
    fmt = name.rsplit(".", 1)[1].lower() if "." in name else ""
    if fmt not in FORMATS:
        raise Refused("unknown_format", "accepted: " + ", ".join("." + f for f in FORMATS))
    if not text.strip():
        raise Refused("no_text")
    return {"name": name, "sha256": sha256, "text": text, "format": fmt}


def node_flag(text):
    return flag(text)


def node_chunk(text, settings=None, clock=None):
    """the tickets the map goes over: the warm-up first (REQ-CGB-044), then one per chunk with the start of the time gate and the steps to run
    (REQ-CGB-023, 032). The start is read here, once, before the first request."""
    settings = dict(DEFAULTS, **(settings or {}))
    kinds = list(step_kinds(PINS[_CALL.get()["model"]], set(settings.get("measured", MEASURED))))
    started = (clock or time.monotonic)()
    return [{"warmup": True, "text": WARMUP_TEXT, "kinds": ["definitions"]}] + [
        {"warmup": False, "text": c, "kinds": kinds, "started": started, "limit": settings["seconds_limit"]} for c in chunk(text)]


def node_gate(ticket, clock=None):
    """what the model steps of one chunk get: the chunk under the name of each step to run, or nothing under it. A step without text is not asked
    (the reference does not resolve, the view's error policy is `default`): that is how a closed time gate and an unmeasured kind skip the model.
    No new chunk after the seconds limit; the warm-up is never gated."""
    open_ = ticket["warmup"] or (clock or time.monotonic)() - ticket["started"] <= ticket["limit"]
    return dict({"warmup": ticket["warmup"], "open": open_}, **({k: ticket["text"] for k in ticket["kinds"]} if open_ else {}))


STEPS = {"items": (ITEMS_SCHEMA, ITEM_KINDS, "_item_key"), "definitions": (DEFINITIONS_SCHEMA, DEFINITION_KINDS, "_definition_key")}


def node_check_chunk(text, ticket, offer, items=None, definitions=None):
    """REQ-CGB-014 to 018: every proposal of the replies of one chunk checked against the whole document. A step that was asked and gave no
    reply that fits its schema is a bad_reply; the warm-up's reply is dropped."""
    if ticket["warmup"]:
        return {"warmup": True}
    out = {"warmup": False, "read": offer["open"]}
    for name, got in (("items", items), ("definitions", definitions)):
        if name in ticket["kinds"] and offer["open"]:
            schema, rows, key = STEPS[name]
            out[name] = judge(ticket["text"], got if got is not None and _fits(got, schema) else None, text, rows, globals()[key])
    return out


def node_merge(judgements, graph_items=None):
    """REQ-CGB-019, 020: the judged chunks of each step folded into the proposals (the same item once, with all its passages) and the refused"""
    real = [j for j in judgements if not j["warmup"]]
    kinds = [k for k in ("items", "definitions") if any(k in j for j in real)] or ["items"]
    got = {"chunks": len(real), "chunks_not_read": sum(1 for j in real if not j["read"])}
    for name in kinds:
        got[name] = fold([j[name] for j in real if name in j])
    return merge_steps(got, kinds, _CALL.get()["items"] if graph_items is None else graph_items)


def node_collect(name, sha256, text, fmt, flagged, merged, settings=None):
    """the IF-107 record (REQ-CGB-003, 022 to 025, 030, 031); the pin is the call's model, MP-light without a call"""
    return record_of(name, sha256, {"text": text, "format": fmt}, flagged, merged, PINS[_CALL.get()["model"]], settings)


FUNCTIONS = {"builder_read": node_read_document, "builder_flag": node_flag, "builder_chunk": node_chunk, "builder_gate": node_gate,
             "builder_check": node_check_chunk, "builder_merge": node_merge, "builder_collect": node_collect}


# fields of an item that are no text for a step: `type` is a label, `source` and `proposed` are provenance (REQ-CGB-036, REQ-CGB-038)
_NOT_TEXT = ("type", "name", "source", "proposed")


def _item_text(data):
    """the name, then the other text fields, joined by ' - '"""
    return " - ".join([str(data.get("name", ""))] + [v for k, v in data.items() if k not in _NOT_TEXT and isinstance(v, str) and v.strip()])


def _words(text):
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


def read_context(store, descriptor, question):
    """REQ-CGB-033 to 038: the confirmed items of the descriptor's context graph, best word overlap with the question first, as many as fit
    the smaller of the descriptor's and the header's budget (tokens = characters / 4); the event is what the run record keeps (IF-401 unchanged)"""
    found = store.read(descriptor["graph"], descriptor.get("version"))
    wanted = _words(question)
    items = [n["data"] for n in found.get("nodes", []) if "proposed" not in n["data"]]
    # sorted() is stable: ties keep the order of the graph; the overlap is the number of the question's words in the item's text
    items = sorted(items, key=lambda d: -len(wanted & _words(_item_text(d))))
    budgets = [b for b in (descriptor.get("budget"), (found.get("header") or {}).get("budget")) if b is not None]
    budget = min(budgets) if budgets else None
    given, tokens = [], 0
    for data in items:
        cost = -(-len(_item_text(data)) // 4)       # rounded up (REQ-CGB-036)
        if budget is not None and tokens + cost > budget:
            break
        given.append(data)
        tokens += cost
    # the event first: the run log keeps only the first 200 characters of a step's output (pipeline._brief), and the items can be long;
    # the records apart from the text, as GraphRAG's context builder does: the text is what a model step's {{context.text}} gets
    return {"event": {"graph": descriptor["graph"], "version": found["version"], "items": len(given), "tokens": tokens},
            "text": "\n".join("[%d] %s" % (n, _item_text(data)) for n, data in enumerate(given, 1)), "items": given}


_CONTEXT_HEADER = ("categories", "relations", "budget")       # graph_model.CONTEXT_HEADER, not imported: this module needs no storage layer


class StoredContexts:
    """a GraphModel (graph_model.read_graph, graph_versions) as the store read_context reads: {version, header, nodes, edges}"""
    def __init__(self, graphs):
        self.graphs = graphs

    def read(self, graph, version=None):
        try:
            if version is None:      # the number first, then that version: a save in between does not mix two versions
                version = self.graphs.graph_versions(graph)[-1]["version"]
            found = self.graphs.read_graph(graph, version)
        except Exception as err:      # the storage layer's StorageError, matched by its code: this module needs no storage layer
            if getattr(err, "code", None) != "not_found":
                raise
            raise ValueError("no such context graph: %s" % graph) from err      # REQ-KOK-019: a plain error
        return {"version": version, "header": {k: found[k] for k in _CONTEXT_HEADER if k in found}, "nodes": found["nodes"], "edges": found["edges"]}


def build_read_context(graph_store):
    """the code function of `code.read_context`: the store is bound here (as checks.build_script_checks binds the sandbox), the descriptor and
    the question come from the workflow"""
    def read(descriptor, question):
        if graph_store is None:
            raise ValueError("no graph store: this MIA keeps no context graphs")
        return read_context(StoredContexts(graph_store), descriptor, question)
    return {"read_context": read}
