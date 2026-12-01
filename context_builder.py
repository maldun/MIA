"""The context-graph builder (N-6.1, G-V4.BUILDER): read, chunk, ask, check, merge, the read stage. The interface is described in
tests/acceptance/builder_common.py and is built by the tasks of plan.md.

Reading, chunks, the two model steps and the checks are spike C's option 1 ported unchanged (D-525 (1), D-872): the owner's marks
carry over only while the builder proposes and refuses exactly what the spike did (REQ-CGB-028). Only the reasons are IF-107's codes."""
import io
import json
import re

DEFAULTS = {}          # the limits (REQ-CGB-022): set by the task
MEASURED = ()          # the measured pairs (REQ-CGB-030): set by the task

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
    """the accepted and refused proposals of both steps, in option 1's shapes and order"""
    chunks = chunk(text)
    out = {"chunks": len(chunks)}
    steps = {"items": (ask_items, ITEM_KINDS, _item_key), "definitions": (ask_definitions, DEFINITION_KINDS, _definition_key)}
    for name in kinds:
        ask, rows, key = steps[name]
        out[name] = _step(chunks, text, lambda c: ask(c, chat, model), rows, key)
    return out


def _item_key(kind, p):
    return (kind, norm(p.get("name", "")), norm(p.get("source", "")), norm(p.get("target", "")), norm(p.get("relation", "")))


def _definition_key(kind, p):
    return (kind, norm(p.get("term", "")), norm(p.get("statement", "")), norm(p.get("quote", "")))


def _step(chunks, text, ask, rows, key):
    accepted, refused, seen = [], [], set()
    for c in chunks:
        try:
            got = ask(c)
        except Exception as e:  # a failed chunk is recorded, not hidden; the run goes on (REQ-CGB-018)
            refused.append({"item": {"chunk": c[:80]}, "reason": "bad_reply", "detail": repr(e)[:200]})
            continue
        for kind, field in rows:
            for p in got[field]:
                k = key(kind, p)
                if k in seen:
                    continue
                seen.add(k)
                why = check(p, text)
                if why:
                    refused.append({"item": dict(p, kind=kind), "reason": why})
                else:
                    accepted.append(dict(p, kind=kind))
    return {"accepted": accepted, "refused": refused}


def _todo(*args, **kwargs):
    raise NotImplementedError("G-V4.BUILDER: not built yet (red tests of A-292)")


flag = build = saved_version = read_context = _todo
