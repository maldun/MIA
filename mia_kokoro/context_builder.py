# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The context-graph builder (N-6.1, G-V4.BUILDER): read, chunk, ask, check, merge.

The interface is described in tests/acceptance/builder_common.py and is built by the
tasks of plan.md.

Reading, chunks, the two model steps and the checks are spike C's option 1 ported
unchanged (D-525 (1), D-872): the owner's marks carry over only while the builder
proposes and refuses exactly what the spike did (REQ-CGB-028). Only the reasons are
IF-107's codes.
"""

import contextlib
import contextvars
import copy
import difflib
import hashlib
import io
import json
import re
import time
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from functools import partial
from types import MappingProxyType
from typing import Any, NotRequired, Protocol, TypedDict, Unpack

from . import web_tools
from .context_builder_constants import (
    BUILD_POSITIONAL,
    CATEGORY_FIELDS,
    CHARS_PER_TOKEN,
    CHECKED_POSITIONAL,
    CHUNK_LABEL_CHARS,
    COLLECT_POSITIONAL,
    CONTEXT_HEADER,
    DEFAULT_PIN,
    DEFAULTS,
    DEFINITION_KINDS,
    DEFINITIONS_PROMPT,
    DEFINITIONS_SCHEMA,
    FORMATS,
    FUNCTIONS,
    ITEM_KINDS,
    ITEMS_PROMPT,
    ITEMS_SCHEMA,
    JUDGE_POSITIONAL,
    KIND_FIELDS,
    KIND_NAMES,
    MAX_CHARS,
    MAX_DETAIL_CHARS,
    MEASURED,
    NOT_TEXT,
    OPTIONS,
    PINS,
    PLURAL_MIN_CHARS,
    PROFILES,
    RECORD_POSITIONAL,
    SKILLS,
    STEPS,
    WARMUP_TEXT,
    WORKFLOW,
    WORKFLOW_VERSION,
)
from .json_types import Json, is_dict, is_list
from .keywords import add_positional, check_keywords

__all__ = [
    "CATEGORY_FIELDS",
    "DEFAULTS",
    "DEFINITIONS_PROMPT",
    "DEFINITIONS_SCHEMA",
    "DEFINITION_KINDS",
    "FORMATS",
    "FUNCTIONS",
    "ITEMS_PROMPT",
    "ITEMS_SCHEMA",
    "ITEM_KINDS",
    "KIND_NAMES",
    "MAX_CHARS",
    "MEASURED",
    "OPTIONS",
    "PINS",
    "PROFILES",
    "SKILLS",
    "STEPS",
    "WARMUP_TEXT",
    "WORKFLOW",
    "WORKFLOW_VERSION",
    "AppModel",
    "ChatModel",
    "Refused",
    "RefusedError",
    "StoredContexts",
    "ask_definitions",
    "ask_items",
    "build",
    "build_read_context",
    "check",
    "checked",
    "chunk",
    "core_build",
    "flag",
    "fold",
    "judge",
    "merge_steps",
    "model_for",
    "node_check_chunk",
    "node_chunk",
    "node_collect",
    "node_flag",
    "node_gate",
    "node_merge",
    "node_read_document",
    "norm",
    "passage_match",
    "quote_check_event",
    "read_context",
    "read_document",
    "record_of",
    "same",
    "saved_version",
    "split_sentences",
    "step_kinds",
    "warm_up",
]

Clock = Callable[[], float]
Settings = Mapping[str, Any]
KeyFunction = Callable[[str, Json], tuple[str, ...]]


class ChatModel(Protocol):
    """The model the builder asks: an IF-103 chat that answers in `reply["message"]`."""

    def chat(
        self,
        messages: list[Json],
        schema: Mapping[str, Any] | None = None,
        model: str = DEFAULT_PIN,
        options: Mapping[str, Any] | None = None,
    ) -> Json:
        """Answer the messages; the reply holds the text or the dict under "message"."""
        ...


class _PipelineModel(Protocol):
    """The app's model (pipeline_model.OllamaModel): a profile, not a pin."""

    def chat(
        self,
        messages: list[Json],
        schema: Mapping[str, Any] | None = None,
        profile: str = "light",
        options: Mapping[str, Any] | None = None,
    ) -> Any:
        """Answer the messages as text."""
        ...


class _ContextStore(Protocol):
    """What read_context reads: {version, header, nodes, edges} of a context graph."""

    def read(self, graph: str, version: int | None = None) -> Json:
        """The context graph in its newest or the given version."""
        ...


class BuildOptions(TypedDict, total=False):
    """The settings and the clock of a build, given by keyword."""

    settings: Settings | None
    clock: Clock | None


class CheckedOptions(TypedDict, total=False):
    """The steps `checked` runs, given by keyword."""

    kinds: Sequence[str]


class JudgeExtra(TypedDict, total=False):
    """The error text of a chunk that got no answer, given by keyword."""

    detail: str | None


class RecordOptions(TypedDict):
    """What `record_of` needs besides the parts of the record, given by keyword."""

    pin: str
    settings: Settings | None
    measured: NotRequired[Iterable[Any] | None]


class CollectOptions(TypedDict):
    """The merged proposals and the settings of the collect node, given by keyword."""

    merged: Json
    settings: NotRequired[Settings | None]


class RefusedError(Exception):
    """A document the builder refuses: code unknown_format, no_text or not_utf8."""

    def __init__(self, code: str, detail: str | None = None) -> None:
        """Keep the code and the detail; the message names both."""
        super().__init__(code if detail is None else f"{code}: {detail}")
        self.code, self.detail = code, detail


Refused = RefusedError


def _with_defaults(settings: Settings | None) -> Json:
    """The settings over the defaults of the limits per document (REQ-CGB-022)."""
    merged: Json = {**DEFAULTS, **(settings or {})}
    return merged


# --- reading (REQ-CGB-005 to 008) ---


def _accepted_format(name: str) -> str:
    """The format a document name ends in; Refused for another one."""
    fmt = name.rsplit(".", 1)[1].lower() if "." in name else ""
    if fmt not in FORMATS:
        accepted = ", ".join("." + f for f in FORMATS)
        raise RefusedError("unknown_format", "accepted: " + accepted)
    return fmt


def read_document(name: str, data: bytes) -> Json:
    """{"text", "format"} of a document, or Refused.

    The checks compare with exactly this text (REQ-CGB-005).
    """
    fmt = _accepted_format(name)
    text = _pdf_text(data) if fmt == "pdf" else _utf8(data)
    if not text.strip():
        raise RefusedError("no_text")
    return {"text": text, "format": fmt}


def _utf8(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as e:
        raise RefusedError("not_utf8", str(e)) from None


def _pdf_text(data: bytes) -> str:
    """The text page by page, joined by one empty line (REQ-CGB-006).

    A file pypdf cannot read has no text for the builder.
    """
    import pypdf

    try:
        pages = pypdf.PdfReader(io.BytesIO(data)).pages
        return "\n\n".join(page.extract_text() for page in pages)
    except Exception:  # pypdf raises many kinds for a broken file: no text to read
        return ""


# --- chunks (REQ-CGB-009), option 1's ---


def split_sentences(text: str) -> Iterator[str]:
    """The sentences of the text, paragraph by paragraph.

    Abbreviations like "e.g." may split early, which is harmless here.
    """
    for paragraph in re.split(r"\n\s*\n", text):
        para = " ".join(paragraph.split())
        if para:
            yield from re.split(r"(?<=[.!?])\s+(?=[A-Z\"(\[])", para)


def chunk(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Chunks of whole sentences, never cut inside a word or sentence.

    A longer sentence is its own chunk.
    """
    out: list[str] = []
    cur = ""
    for s in split_sentences(text):
        if cur and len(cur) + len(s) + 1 > max_chars:
            out.append(cur)
            cur = ""
        cur = f"{cur} {s}".strip()
    if cur:
        out.append(cur)
    return out


# --- the two model steps (REQ-CGB-010 to 012) ---


def ask_items(text: str, chat: ChatModel, model: str = DEFAULT_PIN) -> Json:
    """The entities and relations of a chunk, as the model replies (REQ-CGB-010)."""
    return _ask(ITEMS_PROMPT, ITEMS_SCHEMA, text, chat, model)


def ask_definitions(text: str, chat: ChatModel, model: str = DEFAULT_PIN) -> Json:
    """The definitions and facts of a chunk, as the model replies (REQ-CGB-011)."""
    return _ask(DEFINITIONS_PROMPT, DEFINITIONS_SCHEMA, text, chat, model)


def warm_up(chat: ChatModel, model: str = DEFAULT_PIN) -> None:
    """REQ-CGB-044: one fixed request whose answer is dropped.

    It is a definitions step. A failure does not stop the run: the model may be fine.
    """
    with contextlib.suppress(Exception):
        ask_definitions(WARMUP_TEXT, chat, model)


def _ask(
    prompt: str, schema: Mapping[str, Any], text: str, chat: ChatModel, model: str
) -> Json:
    """The model's reply as a dict; ValueError when it does not fit the schema.

    A reply that does not fit is a bad_reply (REQ-CGB-018).
    """
    reply = chat.chat(
        [{"role": "user", "content": prompt.format(text=text)}],
        schema=dict(schema),
        model=model,
        options=dict(OPTIONS),
    )
    message = reply["message"]
    got = json.loads(message) if isinstance(message, str) else message
    if not _fits(got, schema):
        raise ValueError("the reply does not fit the schema")
    return got


def _fits(value: Any, schema: Mapping[str, Any]) -> bool:
    """The subset of JSON schema the two steps use: objects, arrays, strings."""
    kind = schema["type"]
    if kind == "string":
        return isinstance(value, str)
    if kind == "array":
        return is_list(value) and all(_fits(v, schema["items"]) for v in value)
    return (
        is_dict(value)
        and all(k in value for k in schema["required"])
        and all(
            _fits(value[k], s) for k, s in schema["properties"].items() if k in value
        )
    )


# --- the checks (REQ-CGB-014 to 017), spike C's comparison (D-872) ---


def norm(s: str) -> str:
    """The string folded for comparing: case, dashes, punctuation and spaces."""
    s = s.casefold().replace("-", " ").replace("_", " ")
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())


def _variants(name: str) -> set[str]:
    out = {norm(name)}
    # "Large Language Models (LLMs)" -> "Large Language Models"
    base = re.sub(r"\s*\(.*?\)\s*", " ", name).strip()
    out.add(norm(base))
    out.update(norm(p) for p in re.findall(r"\((.*?)\)", name))
    out |= {v[:-1] for v in list(out) if v.endswith("s") and len(v) > PLURAL_MIN_CHARS}
    return {v for v in out if v}


def _occurs(name: str, text: str) -> bool:
    """The name, or a plural of it, occurs as whole words in the text.

    Both are normalised.
    """
    t = norm(text)
    for v in _variants(name):
        forms = re.escape(v) + r"(?:e?s)?"
        if v.endswith("y"):
            forms += "|" + re.escape(v[:-1]) + "ies"
        if re.search(r"(?<!\w)(?:" + forms + r")(?!\w)", t):
            return True
    return False


def _ends_of(proposal: Json) -> list[str] | None:
    """The names a proposal states, None for a fact (it has no name to check)."""
    if "term" in proposal:
        return [proposal["term"]]
    if "name" in proposal:
        return [proposal["name"]]
    if "source" in proposal:
        return [proposal["source"], proposal["target"]]
    return None


def check(proposal: Json, text: str) -> str | None:
    """None when the proposal passes, else its IF-107 reason.

    Names are checked against the WHOLE document (spike C finding). The kind is read
    from the fields, as option 1 and option_df do: name (item), source and target
    (relation), term (definition).
    """
    quote = proposal.get("quote", "")
    if not quote or norm(quote) not in norm(text):
        return "quote_not_in_document"
    ends = _ends_of(proposal)
    if ends is None:  # a stated fact has no name to check
        return None
    if not all(_occurs(e, text) for e in ends):
        return "name_not_in_document"
    return _quote_problem(proposal, ends, quote)


def _quote_problem(proposal: Json, ends: list[str], quote: str) -> str | None:
    """The reason when the quote does not hold the names of the proposal, else None."""
    if "source" in proposal:
        near = all(_occurs(e, quote) for e in ends)
        return None if near else "relation_ends_not_near_quote"
    return None if _occurs(ends[0], quote) else "quote_without_name"


def _squash(s: str) -> str:
    return " ".join(s.split())


def _sticks(char: str) -> bool:
    """Punctuation that sticks to a word: neither white space nor a letter or digit."""
    return not char.isspace() and not char.isalnum()


def _with_punctuation(text: str, start: int, end: int) -> str:
    """The slice of the text grown over the punctuation that sticks to its ends."""
    while start and _sticks(text[start - 1]):
        start -= 1
    while end < len(text) and _sticks(text[end]):
        end += 1
    return text[start:end]


def _stretch(passage: str, text: str) -> str:
    """The first stretch of the document whose words equal the passage's.

    Letters and digits count, case is ignored; the punctuation that sticks to the
    ends comes with it. Whole words first, then inside longer words, because `check`
    compares normalised strings without word boundaries.
    """
    words = re.findall(r"[^\W_]+", passage.casefold())
    body = r"[\W_]+".join(map(re.escape, words))
    for head, tail in ((r"(?<![^\W_])", r"(?![^\W_])"), ("", "")):
        found = re.search(head + body + tail, text, re.IGNORECASE)
        if found:
            return _with_punctuation(text, *found.span())
    return ""


def passage_match(passage: str, text: str) -> Json:
    """IF-107 v1, REQ-CGB-048: whether the passage stands in the document as given.

    {"match": "verbatim", "changes": []} when it does (white space aside), else
    "changed" with `changes`, each piece only the document or only the passage has,
    from a character comparison of the squashed texts. `changes` is never empty:
    `raw` is a slice of the document cut at non-white-space, so squash(raw) stands in
    squash(text); equal to `given` it would have made the passage verbatim above (or
    both empty, which is verbatim too), so some opcode is not "equal".
    """
    given = _squash(passage)
    if given in _squash(text):
        return {"match": "verbatim", "changes": []}
    raw = _squash(_stretch(passage, text))
    opcodes = difflib.SequenceMatcher(None, raw, given, autojunk=False).get_opcodes()
    changes = [
        {"document": raw[a0:a1], "passage": given[b0:b1]}
        for op, a0, a1, b0, b1 in opcodes
        if op != "equal"
    ]
    return {"match": "changed", "changes": changes}


def quote_check_event(record: Json) -> Json:
    """REQ-CGB-049: the run's one event of the check step.

    It holds the passages per match and the ids of the proposals with a changed passage.
    """
    got = [
        (p["id"], e["match"]) for p in record["proposals"] for e in p["passage_match"]
    ]
    return {
        "kind": "quote_check",
        "verbatim": sum(1 for _, m in got if m == "verbatim"),
        "changed": sum(1 for _, m in got if m == "changed"),
        "proposals": list(dict.fromkeys(i for i, m in got if m == "changed")),
    }


# --- the list before the merge (REQ-CGB-018, 028) ---


def _time_gate(limit: float | None, clock: Clock) -> Callable[[], bool]:
    """The gate of REQ-CGB-023: the clock is read once now, and again at every call."""
    if limit is None:
        return lambda: True
    started = clock()
    return lambda: clock() - started <= limit


def checked(
    text: str,
    chat: ChatModel,
    model: str = DEFAULT_PIN,
    settings: Settings | None = None,
    clock: Clock | None = None,
    *positional: Any,
    **extra: Unpack[CheckedOptions],
) -> Json:
    """The accepted and refused proposals of both steps, in option 1's shapes and order.

    The time gate (REQ-CGB-023): with a seconds limit in the settings, the clock is read
    once at the start and once before each chunk; a chunk that would start after the
    limit, and every later one, is not read. "chunks_not_read" is the larger count of
    the steps.
    """
    given = CheckedOptions(
        **add_positional("checked", CHECKED_POSITIONAL, positional, extra)
    )
    check_keywords("checked", given, CheckedOptions.__optional_keys__)
    kinds = given.get("kinds", ("items", "definitions"))
    chunks = chunk(text)
    out: Json = {"chunks": len(chunks), "chunks_not_read": 0}
    gate = _time_gate((settings or {}).get("seconds_limit"), clock or time.monotonic)
    steps = {
        "items": (ask_items, ITEM_KINDS, _item_key),
        "definitions": (ask_definitions, DEFINITION_KINDS, _definition_key),
    }
    for name in kinds:
        ask, rows, key = steps[name]
        ask_chunk = partial(ask, chat=chat, model=model)
        judge_chunk = partial(judge, text=text, rows=rows, key=key)
        out[name] = _step(chunks, ask_chunk, judge_chunk, gate)
        out["chunks_not_read"] = max(out["chunks_not_read"], out[name].pop("not_read"))
    return out


def _item_key(kind: str, p: Json) -> tuple[str, ...]:
    return (
        kind,
        norm(p.get("name", "")),
        norm(p.get("source", "")),
        norm(p.get("target", "")),
        norm(p.get("relation", "")),
    )


def _definition_key(kind: str, p: Json) -> tuple[str, ...]:
    return (
        kind,
        norm(p.get("term", "")),
        norm(p.get("statement", "")),
        norm(p.get("quote", "")),
    )


_KEY_FUNCTIONS = MappingProxyType({"item": _item_key, "definition": _definition_key})


def _step(
    chunks: Sequence[str],
    ask_chunk: Callable[[str], Json],
    judge_chunk: Callable[..., Json],
    gate: Callable[[], bool],
) -> Json:
    judged: list[Json] = []
    not_read = 0
    for i, c in enumerate(chunks):
        if not gate():
            not_read = len(chunks) - i
            break
        try:
            got, detail = ask_chunk(c), None
        except Exception as e:  # a failed chunk is recorded, not hidden (REQ-CGB-018)
            got, detail = None, repr(e)[:MAX_DETAIL_CHARS]
        judged.append(judge_chunk(c, got, detail=detail))
    return dict(fold(judged), not_read=not_read)


def judge(
    chunk: str,
    got: Json | None,
    text: str,
    rows: Sequence[tuple[str, str]],
    key: KeyFunction,
    *positional: Any,
    **extra: Unpack[JudgeExtra],
) -> Json:
    """One chunk's reply with every proposal checked against the whole document.

    got None = the reply was no answer (bad_reply). The stored workflow's map runs
    this per chunk, `fold` after it (REQ-CGB-002); keys are lists so that the
    judgement is plain JSON.
    """
    given = JudgeExtra(**add_positional("judge", JUDGE_POSITIONAL, positional, extra))
    check_keywords("judge", given, JudgeExtra.__optional_keys__)
    label = chunk[:CHUNK_LABEL_CHARS]
    if got is None:
        return {"chunk": label, "bad": True, "detail": given.get("detail"), "rows": []}
    return {
        "chunk": label,
        "bad": False,
        "detail": None,
        "rows": [_row(kind, p, key, text) for kind, field in rows for p in got[field]],
    }


def _row(kind: str, p: Json, key: KeyFunction, text: str) -> Json:
    why = check(p, text)
    return {
        "kind": kind,
        "p": p,
        "key": list(key(kind, p)),
        "why": why,
        "match": None if why else passage_match(p["quote"], text),
    }


class _Fold:
    """The lists `fold` builds, row by row."""

    def __init__(self) -> None:
        self.accepted: list[Json] = []
        self.refused: list[Json] = []
        self.also: list[list[Any]] = []
        self.match: list[Any] = []
        self.also_match: list[list[Any]] = []
        self.seen: dict[tuple[Any, ...], int | None] = {}

    def add_bad(self, judgement: Json) -> None:
        """A chunk with no answer is refused as a whole."""
        self.refused.append(
            {
                "item": {"chunk": judgement["chunk"]},
                "reason": "bad_reply",
                "detail": judgement["detail"],
            }
        )

    def add(self, row: Json) -> None:
        """A row is accepted, refused, or the further passage of one that is known."""
        key = tuple(row["key"])
        if key in self.seen:
            self._again(self.seen[key], row)
            return
        why = row["why"]
        self.seen[key] = None if why else len(self.accepted)
        if why:
            item = dict(row["p"], kind=row["kind"])
            self.refused.append({"item": item, "reason": why})
        else:
            self.accepted.append(dict(row["p"], kind=row["kind"]))
            self.also.append([])
            self.match.append(row["match"])
            self.also_match.append([])

    def _again(self, index: int | None, row: Json) -> None:
        if index is not None and not row["why"]:
            self.also[index].append(row["p"]["quote"])
            self.also_match[index].append(row["match"])

    def result(self) -> Json:
        """The lists in the shape of option 1."""
        return {
            "accepted": self.accepted,
            "refused": self.refused,
            "also": self.also,
            "match": self.match,
            "also_match": self.also_match,
        }


def fold(judged: Sequence[Json]) -> Json:
    """The judged chunks as the accepted and refused proposals.

    "also" is parallel to "accepted": the quotes of later duplicates that pass the
    checks, the merge's further passages (REQ-CGB-019); "match" and "also_match" are
    the matches of the first quote and of those (REQ-CGB-048).
    """
    state = _Fold()
    for j in judged:
        if j["bad"]:
            state.add_bad(j)
            continue
        for r in j["rows"]:
            state.add(r)
    return state.result()


# --- the flag (REQ-CGB-027) ---


def flag(text: str) -> Json:
    """The sentence around every instruction-like phrase of the whole document.

    The phrases are the shared list of web_tools (D-874).
    """
    passages: list[str] = []
    for sentence in split_sentences(text):
        signals: Any = web_tools.injection_signals(sentence)
        if signals and sentence not in passages:
            passages.append(sentence)
    return {"found": bool(passages), "passages": passages}


# --- the record of a run (IF-107, REQ-CGB-003, 013, 018 to 025, 030 to 032) ---


def same(name: Any) -> str:
    """The same name: runs of spaces as one, case ignored (IF-107 rule 1)."""
    return " ".join(str(name).split()).casefold()


# --- the app's model behind the builder's interface (the seam of the build route) ---


class AppModel:
    """The builder's chat over the app's model.

    The builder calls chat(messages, schema, model=<pin>, options) and reads
    reply["message"]; the app's model (pipeline_model.OllamaModel) takes a profile, not
    a pin, and answers text. This adapter is the one place that knows both.
    """

    def __init__(self, pipeline_model: _PipelineModel) -> None:
        """Keep the app's model."""
        self.model = pipeline_model

    def chat(
        self,
        messages: list[Json],
        schema: Mapping[str, Any] | None = None,
        model: str = DEFAULT_PIN,
        options: Mapping[str, Any] | None = None,
    ) -> Json:
        """Ask the app's model under the profile of the pin; the reply is its text."""
        # the model's own switch (think=False) carries the option `think`
        kept = {k: v for k, v in (options or {}).items() if k != "think"}
        text = self.model.chat(
            messages, schema=schema, profile=PROFILES[model], options=kept
        )
        return {"message": text, "model": model}


def model_for(pipeline_model: _PipelineModel) -> AppModel:
    """The object `build` takes as `chat`, over the app's model."""
    return AppModel(pipeline_model)


def build(
    name: str,
    data: bytes,
    chat: ChatModel,
    model: str = "light",
    graph_items: Sequence[tuple[str, str]] | None = None,
    *positional: Any,
    **extra: Unpack[BuildOptions],
) -> Json:
    """The IF-107 record of one document.

    Raises Refused for a document that cannot be read. Proposals only: nothing is
    confirmed here.
    """
    given = BuildOptions(**add_positional("build", BUILD_POSITIONAL, positional, extra))
    check_keywords("build", given, BuildOptions.__optional_keys__)
    pin = PINS[model]
    settings = _with_defaults(given.get("settings"))
    measured = set(settings.get("measured", MEASURED))
    doc = read_document(name, data)
    found = flag(doc["text"])  # before any chunk is read
    warm_up(chat, pin)  # REQ-CGB-044: before the first chunk
    kinds = step_kinds(pin, measured)
    got = checked(doc["text"], chat, pin, settings, given.get("clock"), kinds=kinds)
    merged = merge_steps(got, kinds, graph_items)
    sha256 = hashlib.sha256(data).hexdigest()
    return record_of(name, sha256, doc, found, merged, pin=pin, settings=settings)


def step_kinds(pin: str, measured: Iterable[Any]) -> tuple[str, ...]:
    """The model steps a run makes.

    The definitions step only for a measured pair (REQ-CGB-032).
    """
    wanted = (pin, KIND_NAMES[1]) in measured
    return ("items",) + (("definitions",) if wanted else ())


def merge_steps(
    got: Json,
    kinds: Sequence[str],
    graph_items: Sequence[tuple[str, str]] | None = None,
) -> Json:
    """The proposals and the refused of the steps that ran, in IF-107's shapes.

    The numbers and the limits are not in it.
    """
    proposals: list[Json] = []
    refused: list[Json] = []
    for step in kinds:
        proposals += _merge(got[step], graph_items)
        refused += _refused(
            got[step]["refused"], "item" if step == "items" else "definition"
        )
    return {
        "proposals": proposals,
        "refused": refused,
        "chunks": got["chunks"],
        "chunks_not_read": got["chunks_not_read"],
    }


def _limit_of(
    merged: Json, proposals: Sequence[Json], kept: Sequence[Json]
) -> Json | None:
    """The one limit that is named.

    The seconds limit when chunks were skipped (it says what was not read), else the
    proposal limit when it cut.
    """
    if merged["chunks_not_read"]:
        return {"which": "seconds", "chunks_not_read": merged["chunks_not_read"]}
    if len(kept) < len(proposals):
        return {"which": "proposals", "chunks_not_read": 0}
    return None


def record_of(
    name: str,
    sha256: str,
    doc: Json,
    found: Json,
    merged: Json,
    *positional: Any,
    **extra: Unpack[RecordOptions],
) -> Json:
    """The numbers, limits and the rest of the record.

    REQ-CGB-003, 013, 022 to 025, 030, 031.
    """
    given = add_positional("record_of", RECORD_POSITIONAL, positional, extra)
    check_keywords(
        "record_of",
        given,
        RecordOptions.__optional_keys__,
        RecordOptions.__required_keys__,
    )
    pin = given["pin"]
    settings = _with_defaults(given.get("settings"))
    pairs = given.get("measured")
    measured = set(pairs if pairs is not None else settings.get("measured", MEASURED))
    proposals = merged["proposals"]
    for number, p in enumerate(proposals, start=1):
        p["id"] = f"p{number}"
    kept = proposals[: settings["proposal_limit"]]
    return {
        "workflow": WORKFLOW,
        "version": WORKFLOW_VERSION,
        "model": pin,
        "document": {
            "name": name,
            "sha256": sha256,
            "format": doc["format"],
            "chars": len(doc["text"]),
        },
        "flag": found,
        "proposals": kept,
        "refused": merged["refused"],
        "limit": _limit_of(merged, proposals, kept),
        "unmeasured": [k for k in KIND_NAMES if (pin, k) not in measured],
        "chunks": merged["chunks"],
    }


def _merge(step: Json, graph_items: Sequence[tuple[str, str]] | None) -> list[Json]:
    """The accepted proposals as IF-107 proposals.

    The same item name is already one proposal with all its passages (`also`,
    REQ-CGB-019: `_step` drops the later ones by `norm`, which is stricter than
    `same`); items matching the chosen graph name its item (REQ-CGB-020).
    """
    ids: dict[str, str] = {}
    for item_id, item_name in graph_items or []:
        ids.setdefault(same(item_name), item_id)
    rows = zip(
        step["accepted"], step["also"], step["match"], step["also_match"], strict=False
    )
    return [
        _proposal(p, more, first, more_match, ids)
        for p, more, first, more_match in rows
    ]


def _proposal(
    p: Json, more: list[str], first: Any, more_match: list[Any], ids: Mapping[str, str]
) -> Json:
    """One accepted proposal with its passages, each once, and their matches."""
    pairs: dict[str, Any] = {}
    for quote, found in zip([p["quote"], *more], [first, *more_match], strict=False):
        pairs.setdefault(quote, found)
    kind = _item_kind(p["kind"])
    proposal = dict(
        {f: p[f] for f in KIND_FIELDS[kind]},
        kind=kind,
        passages=list(pairs),
        passage_match=list(pairs.values()),
        matches=None,
    )
    if kind == "item":
        proposal["matches"] = ids.get(same(p["name"]))
    return proposal


def _item_kind(kind: Any) -> Any:
    """The kind of a proposal in IF-107: an entity is an item."""
    return "item" if kind == "entity" else kind


def _shown(p: Json) -> str:
    """The text a refused proposal is shown by."""
    if "term" in p:
        return p["term"]
    if "statement" in p:
        return p["statement"]
    if "source" in p:
        return f"{p['source']} {p['relation']} {p['target']}"
    return p.get("name", p.get("chunk", ""))


def _refused(rows: Sequence[Json], default_kind: str) -> list[Json]:
    out: list[Json] = []
    for r in rows:
        p = r["item"]
        kind = _item_kind(p.get("kind", default_kind))
        out.append(
            {
                "kind": kind,
                "text": _shown(p),
                "passage": p.get("quote", p.get("chunk", "")),
                "reason": r["reason"],
            }
        )
    return out


# --- the saved form (REQ-API-092, 093; IF-106 v0) ---


def _relation_of(edge: Json) -> Any:
    """The relation type a connection is marked with, None for none."""
    data: Json = edge.get("data") or {}
    return data.get("relation")


class _Saved:
    """The new version of a context graph, built proposal by proposal."""

    def __init__(self, version: Json, record: Json, run: str) -> None:
        self.new: Json = copy.deepcopy(version)
        self.new["version"] = version["version"] + 1
        header = self.new.setdefault("header", {})
        self.categories: list[Json] = header.setdefault("categories", [])
        self.relations: list[Json] = header.setdefault("relations", [])
        self.nodes: list[Json] = self.new.setdefault("nodes", [])
        self.edges: list[Json] = self.new.setdefault("edges", [])
        self.doc: Json = record["document"]
        self.run = run
        self.by_name = {
            same(n["data"].get("name", "")): n["id"]
            for n in self.nodes
            if n["data"].get("type") == "item"
        }

    def mark(self, p: Json) -> Json:
        """The provenance of a proposal: which run, document and passages made it."""
        return {
            "run": self.run,
            "document": self.doc["name"],
            "sha256": self.doc["sha256"],
            "passages": list(p["passages"]),
            "passage_match": copy.deepcopy(p["passage_match"]),
            "original": copy.deepcopy(p),
        }

    def source(self, p: Json) -> str:
        """The document and the first passage of a proposal."""
        return f"{self.doc['name']}: {p['passages'][0]}"

    def add_category(self, cid: str) -> None:
        """The category in the header, with its fields and `proposed`, once."""
        if cid not in [c["id"] for c in self.categories]:
            fields = [
                {"name": f, "input": "text", "required": True}
                for f in CATEGORY_FIELDS[cid]
            ]
            self.categories.append(
                {"id": cid, "fields": [*fields, {"name": "proposed", "input": "json"}]}
            )

    def item_step(self, name: str, p: Json) -> str:
        """The step of the item of that name; a new one when the graph has none."""
        key = same(name)
        if key not in self.by_name:
            node_id = f"{self.run}.n{len(self.nodes) + 1}"
            data = {
                "type": "item",
                "name": name,
                "source": self.source(p),
                "proposed": self.mark(p),
            }
            self.nodes.append({"id": node_id, "data": data})
            self.by_name[key] = node_id
            self.add_category("item")
        return self.by_name[key]

    def add_relation(self, p: Json) -> None:
        """The connection of a relation proposal, unless the graph has it."""
        a, b = self.item_step(p["source"], p), self.item_step(p["target"], p)
        if p["relation"] not in [r["name"] for r in self.relations]:
            self.relations.append(
                {"name": p["relation"], "from": ["item"], "to": ["item"]}
            )
        wanted = (a, b, p["relation"])
        if any((e["from"], e["to"], _relation_of(e)) == wanted for e in self.edges):
            # a rebuild finds its connection in the graph; a second one breaks the
            # rule duplicate_connection
            return
        data = {
            "relation": p["relation"],
            "source": self.source(p),
            "proposed": self.mark(p),
        }
        edge_id = f"{self.run}.e{len(self.edges) + 1}"
        self.edges.append({"id": edge_id, "from": a, "to": b, "data": data})

    def add_other(self, p: Json) -> None:
        """A definition or a fact is a step of its own."""
        self.add_category(p["kind"])
        fields = {f: p[f] for f in CATEGORY_FIELDS[p["kind"]]}
        node_id = f"{self.run}.n{len(self.nodes) + 1}"
        data = dict(
            fields, type=p["kind"], source=self.source(p), proposed=self.mark(p)
        )
        self.nodes.append({"id": node_id, "data": data})

    def add(self, p: Json) -> None:
        """The proposal as a step, or as a connection with its two steps."""
        if p["kind"] == "item":
            self.item_step(p["name"], p)
        elif p["kind"] == "relation":
            self.add_relation(p)
        else:
            self.add_other(p)


def saved_version(version: Json, record: Json, run: str) -> Json:
    """The new version of a context graph: the record's proposals added as steps.

    The connections are marked proposed, and the categories and relation types they
    need are added to the header. An item whose name is already in the graph is not
    added again, nor a connection with the same ends and relation type.
    """
    saved = _Saved(version, record, run)
    for p in record["proposals"]:
        saved.add(p)
    return saved.new


# --- the nodes of the stored workflow context.build (REQ-CGB-001 to 004) ---
# Thin entries over the functions above: the library nodes (code.*) call these by name,
# so a run from the store and `build` give one record. They write nothing into a
# context graph (REQ-CGB-004) and take no tool: the only model calls are the two view
# nodes of the map.

# What the route's call gives the run besides the document: the model (its pin) and the
# items of the chosen graph. The workflow's inputs stay as stored (name, text, sha256);
# the nodes read these two here. A run without a call is MP-light over no items. The
# map copies the context into its threads.
_CALL: contextvars.ContextVar[Mapping[str, Any]] = contextvars.ContextVar(
    "context_builder_call", default=MappingProxyType({"model": "light", "items": None})
)


def core_build(core: Any) -> Callable[..., Any]:
    """The seam of the build route over Core: the stored workflow runs as a skill.

    So the run is logged and can be replayed (REQ-CGB-003, OC-5).
    `build(name, data, graph_items, model) -> IF-107 record`; a run that does not end
    done raises, as `build` raises for a document it cannot read.
    """

    def build(name: str, data: bytes, graph_items: Any, model: str = "light") -> Any:
        token = _CALL.set({"model": model, "items": graph_items})
        try:
            inputs = {
                "name": name,
                "text": data.decode("utf-8", "replace"),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
            result = core.run(SKILLS[model], inputs, started_by="command")
        finally:
            _CALL.reset(token)
        if result.status != "done":
            raise RuntimeError(result.error or f"the build ended {result.status}")
        return result.answer

    return build


def node_read_document(name: str, text: str, sha256: str) -> Json:
    """The text of the document as the route read it (PDF included, REQ-CGB-005 to 008).

    Refused for another format or no text.
    """
    fmt = _accepted_format(name)
    if not text.strip():
        raise RefusedError("no_text")
    return {"name": name, "sha256": sha256, "text": text, "format": fmt}


def node_flag(text: str) -> Json:
    """The flag of the document (REQ-CGB-027)."""
    return flag(text)


def node_chunk(
    text: str, settings: Settings | None = None, clock: Clock | None = None
) -> list[Json]:
    """The tickets the map goes over.

    The warm-up first (REQ-CGB-044), then one per chunk with the start of the time gate
    and the steps to run (REQ-CGB-023, 032). The start is read here, once, before the
    first request.
    """
    limits = _with_defaults(settings)
    kinds = list(
        step_kinds(PINS[_CALL.get()["model"]], set(limits.get("measured", MEASURED)))
    )
    started = (clock or time.monotonic)()
    warm_up_ticket = {"warmup": True, "text": WARMUP_TEXT, "kinds": ["definitions"]}
    return [
        warm_up_ticket,
        *(
            {
                "warmup": False,
                "text": c,
                "kinds": kinds,
                "started": started,
                "limit": limits["seconds_limit"],
            }
            for c in chunk(text)
        ),
    ]


def node_gate(ticket: Json, clock: Clock | None = None) -> Json:
    """What the model steps of one chunk get.

    The chunk under the name of each step to run, or nothing under it. A step without
    text is not asked (the reference does not resolve, the view's error policy is
    `default`): that is how a closed time gate and an unmeasured kind skip the model.
    No new chunk after the seconds limit; the warm-up is never gated.
    """
    reading = clock or time.monotonic
    open_ = ticket["warmup"] or reading() - ticket["started"] <= ticket["limit"]
    texts = dict.fromkeys(ticket["kinds"], ticket["text"]) if open_ else {}
    return dict({"warmup": ticket["warmup"], "open": open_}, **texts)


def node_check_chunk(
    text: str,
    ticket: Json,
    offer: Json,
    items: Json | None = None,
    definitions: Json | None = None,
) -> Json:
    """REQ-CGB-014 to 018: every proposal of the replies of one chunk checked.

    They are checked against the whole document. A step that was asked and gave no
    reply that fits its schema is a bad_reply; the warm-up's reply is dropped.
    """
    if ticket["warmup"]:
        return {"warmup": True}
    out: Json = {"warmup": False, "read": offer["open"]}
    for name, got in (("items", items), ("definitions", definitions)):
        if name in ticket["kinds"] and offer["open"]:
            schema, rows, key = STEPS[name]
            fitting = got if got is not None and _fits(got, schema) else None
            out[name] = judge(ticket["text"], fitting, text, rows, _KEY_FUNCTIONS[key])
    return out


def node_merge(
    judgements: Sequence[Json], graph_items: Sequence[tuple[str, str]] | None = None
) -> Json:
    """REQ-CGB-019, 020: the judged chunks of each step folded into the proposals.

    The same item is one proposal, with all its passages; the refused come with them.
    """
    real = [j for j in judgements if not j["warmup"]]
    kinds = [k for k in ("items", "definitions") if any(k in j for j in real)] or [
        "items"
    ]
    got: Json = {
        "chunks": len(real),
        "chunks_not_read": sum(1 for j in real if not j["read"]),
    }
    for name in kinds:
        got[name] = fold([j[name] for j in real if name in j])
    items = _CALL.get()["items"] if graph_items is None else graph_items
    return merge_steps(got, kinds, items)


def node_collect(
    name: str,
    sha256: str,
    text: str,
    fmt: str,
    flagged: Json,
    *positional: Any,
    **rest: Unpack[CollectOptions],
) -> Json:
    """The IF-107 record (REQ-CGB-003, 022 to 025, 030, 031).

    The pin is the call's model, MP-light without a call.
    """
    given = add_positional("node_collect", COLLECT_POSITIONAL, positional, rest)
    check_keywords(
        "node_collect",
        given,
        CollectOptions.__optional_keys__,
        CollectOptions.__required_keys__,
    )
    return record_of(
        name,
        sha256,
        {"text": text, "format": fmt},
        flagged,
        given["merged"],
        pin=PINS[_CALL.get()["model"]],
        settings=given.get("settings"),
    )


FUNCTIONS.update(
    {
        "builder_read": node_read_document,
        "builder_flag": node_flag,
        "builder_chunk": node_chunk,
        "builder_gate": node_gate,
        "builder_check": node_check_chunk,
        "builder_merge": node_merge,
        "builder_collect": node_collect,
    }
)


def _item_text(data: Json) -> str:
    """The name, then the other text fields, joined by ' - '."""
    others = [
        v
        for k, v in data.items()
        if k not in NOT_TEXT and isinstance(v, str) and v.strip()
    ]
    return " - ".join([str(data.get("name", "")), *others])


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


def _budget_of(descriptor: Json, found: Json) -> int | None:
    """The smaller of the descriptor's and the header's budget, None for neither."""
    header: Json = found.get("header") or {}
    asked: list[int | None] = [descriptor.get("budget"), header.get("budget")]
    budgets = [b for b in asked if b is not None]
    return min(budgets) if budgets else None


def _fit(items: Sequence[Json], budget: int | None) -> tuple[list[Json], int]:
    """The items that fit the budget, in order, and their tokens."""
    given: list[Json] = []
    tokens = 0
    for data in items:
        cost = -(-len(_item_text(data)) // CHARS_PER_TOKEN)  # rounded up (REQ-CGB-036)
        if budget is not None and tokens + cost > budget:
            break
        given.append(data)
        tokens += cost
    return given, tokens


def read_context(store: _ContextStore, descriptor: Json, question: str) -> Json:
    """REQ-CGB-033 to 038: the confirmed items of the descriptor's context graph.

    Best word overlap with the question first, as many as fit the smaller of the
    descriptor's and the header's budget (tokens = characters / 4); the event is what
    the run record keeps (IF-401 unchanged).
    """
    found = store.read(descriptor["graph"], descriptor.get("version"))
    wanted = _words(question)
    items = [n["data"] for n in found.get("nodes", []) if "proposed" not in n["data"]]
    # sorted() is stable: ties keep the order of the graph; the overlap is the number
    # of the question's words in the item's text
    ranked = sorted(items, key=lambda d: -len(wanted & _words(_item_text(d))))
    given, tokens = _fit(ranked, _budget_of(descriptor, found))
    # the event first: the run log keeps only the first 200 characters of a step's
    # output (pipeline._brief), and the items can be long; the records apart from the
    # text, as GraphRAG's context builder does: the text is what a model step's
    # {{context.text}} gets
    event = {
        "graph": descriptor["graph"],
        "version": found["version"],
        "items": len(given),
        "tokens": tokens,
    }
    lines = "\n".join(f"[{n}] {_item_text(data)}" for n, data in enumerate(given, 1))
    return {"event": event, "text": lines, "items": given}


class StoredContexts:
    """A GraphModel as the store read_context reads: {version, header, nodes, edges}."""

    def __init__(self, graphs: Any) -> None:
        """Keep the graph model (graph_model.read_graph, graph_versions)."""
        self.graphs = graphs

    def read(self, graph: str, version: int | None = None) -> Json:
        """The context graph in its newest or the given version.

        ValueError when it is not stored.
        """
        try:
            # the number first, then that version: a save in between does not mix two
            # versions
            if version is None:
                version = self.graphs.graph_versions(graph)[-1]["version"]
            found = self.graphs.read_graph(graph, version)
        except Exception as err:  # the storage layer's StorageError, by its code
            if getattr(err, "code", None) != "not_found":
                raise
            raise ValueError(f"no such context graph: {graph}") from err  # REQ-KOK-019
        return {
            "version": version,
            "header": {k: found[k] for k in CONTEXT_HEADER if k in found},
            "nodes": found["nodes"],
            "edges": found["edges"],
        }


def build_read_context(graph_store: Any) -> dict[str, Callable[[Json, str], Json]]:
    """The code function of `code.read_context`: the store is bound here.

    As checks.build_script_checks binds the sandbox; the descriptor and the question
    come from the workflow.
    """

    def read(descriptor: Json, question: str) -> Json:
        if graph_store is None:
            raise ValueError("no graph store: this agent keeps no context graphs")
        return read_context(StoredContexts(graph_store), descriptor, question)

    return {"read_context": read}
