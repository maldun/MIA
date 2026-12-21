# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The evidence events of a research or lookup run.

(ui/REQUIREMENTS_CORE.md 13d, step 4): what was searched, found, dropped, fetched,
quoted, claimed and checked, written as typed events (events.py) by the tools and code
steps themselves. This module only builds the payloads and emits them.

  E1  every helper does nothing outside a run (events.emit is a no-op without an
      active stream), so tools and code steps work the same with and without logging
  E2  logging must never break a run: an unexpected error in a helper is swallowed (an
      event that does not fit its schema is already handled by the stream: strict mode
      raises in tests, normal mode writes a log_error event)
  E3  names are stable across the steps: a web source is named by the address it was
      found under (ref), a passage by the hash of its source and text, a claim by the
      hash of its text, so that the events of different steps meet in the same graph
      node (context_graph.py)
  E4  the sub-question a step works on is the index of the map element it runs in
      (1-based): in the lookup pipelines the node "lookups" maps over the
      sub-questions
"""

import functools
from collections.abc import Callable, Iterable, Sequence
from typing import Any, ParamSpec, TypeVar

from . import events as ev
from .evidence_constants import (
    CLAIM_MAX,
    CLAIM_PREFIX,
    ELLIPSIS,
    HTTP_OK,
    ID_END,
    ID_START,
    MAX_CLAIM_PASSAGES,
    MAX_PLAN_CHECKS,
    MAX_SIGNALS,
    PASSAGE_PREFIX,
    QUOTE_CHARS,
    REF_CHARS,
    SMALL_CHARS,
    TARGET_CHARS,
)
from .json_types import Json, is_dict, is_list

__all__ = [
    "CLAIM_MAX",
    "answer_checked",
    "calculation_done",
    "claim_id",
    "fact_passages",
    "facts_open",
    "fetch_done",
    "fetch_failed",
    "passage_id",
    "passages_collected",
    "plan_checked",
    "search_done",
    "subtask",
    "urls_dropped",
]

Trust = Callable[[str], Json]
Params = ParamSpec("Params")
Result = TypeVar("Result")


def _safe(function: Callable[Params, Result]) -> Callable[Params, Result | None]:
    """Make a helper do nothing outside a run and never break one (E1, E2)."""

    @functools.wraps(function)
    def wrapper(*args: Params.args, **kwargs: Params.kwargs) -> Result | None:
        if not ev.active():
            return None
        try:
            return function(*args, **kwargs)
        except ev.EventError:
            raise
        except Exception:
            return None

    return wrapper


def subtask() -> int | None:
    """E4: the 1-based index of the map element the active node works on, or None."""
    item = ev.current_item()
    return item + 1 if isinstance(item, int) and not isinstance(item, bool) else None


def passage_id(ref: Any, text: Any) -> str:
    """The name of a passage: the hash of its source and text (E3)."""
    return PASSAGE_PREFIX + ev.digest(f"{ref}\n{text}")[ID_START:ID_END]


def claim_id(text: Any) -> str:
    """The name of a claim: the hash of its text (E3)."""
    return CLAIM_PREFIX + ev.digest(text)[ID_START:ID_END]


def _cut(text: Any, limit: int) -> str:
    text = str(text or "")
    return text if len(text) <= limit else text[: limit - 1] + ELLIPSIS


def _cut_if(text: Any, limit: int) -> str | None:
    """The text cut, or None where there is none."""
    return _cut(text, limit) if text else None


def _with(payload: Json, **optional: Any) -> Json:
    """The payload with the optional fields that have a value."""
    payload.update({k: v for k, v in optional.items() if v is not None})
    return payload


# --- search and fetch --------------------------------------------------------------


def _source_found(
    hit: Json, rank: int, query: Any, backend: Any, trust: Trust | None
) -> None:
    known: Json = trust(hit["url"]) if trust else {}
    payload: Json = {
        "ref": _cut(hit["url"], REF_CHARS),
        "title": _cut(hit.get("title") or hit["url"], TARGET_CHARS),
        "backend": hit.get("backend") or backend,
        "rank": rank,
        "query": _cut(query, TARGET_CHARS),
        "source_class": known.get("class"),
        "trust": known.get("score"),
    }
    ev.emit(
        "source_found",
        _with(
            payload,
            date=hit.get("date"),
            snippet=_cut_if(hit.get("snippet"), TARGET_CHARS),
            engine=_cut_if(hit.get("engine"), SMALL_CHARS),
        ),
    )


@_safe
def search_done(
    query: Any,
    result: Json | None = None,
    error: Any = None,
    trust: Trust | None = None,
) -> None:
    """Emit query_issued, then source_found for every result (rank 1, 2, ...).

    A failed search is a check_run that failed.
    """
    found: Json = result or {}
    backend = found.get("backend") or "none"
    ev.emit(
        "query_issued",
        _with(
            {"query": _cut(query, TARGET_CHARS), "backend": backend}, subtask=subtask()
        ),
    )
    if error is not None:
        ev.emit(
            "check_run",
            {
                "name": "search_backend",
                "target": _cut(query, TARGET_CHARS),
                "result": "fail",
                "detail": _cut(error, TARGET_CHARS),
            },
        )
        return
    hits: list[Json] = found.get("results") or []
    for rank, hit in enumerate(hits, 1):
        _source_found(hit, rank, query, backend, trust)


def _page_payload(ref: Any, page: Json, text: str, hash_: Any) -> Json:
    signals: list[Any] = page.get("signals") or []
    return {
        "ref": _cut(ref, REF_CHARS),
        "hash": hash_,
        "bytes": len(text.encode("utf-8", "replace")),
        "truncated": bool(page.get("clipped")),
        "status": HTTP_OK,
        "title": _cut(page.get("title"), TARGET_CHARS),
        "url": _cut(page.get("url") or ref, REF_CHARS),
        "content_type": _cut(page.get("content_type"), SMALL_CHARS),
        "signals": [_cut(x, SMALL_CHARS) for x in signals][:MAX_SIGNALS],
    }


@_safe
def fetch_done(ref: Any, page: Json, store: Any = None) -> None:
    """Emit page_fetched and a check_run for phrases that look like instructions.

    The text goes to the store, the event carries its hash.
    """
    text = page.get("text") or ""
    hash_ = store.put(text) if store is not None else ev.digest(text)
    ev.emit("page_fetched", _page_payload(ref, page, text, hash_))
    signals: list[Any] = page.get("signals") or []
    ev.emit(
        "check_run",
        _with(
            {
                "name": "injection_signals",
                "target": _cut(ref, TARGET_CHARS),
                "result": "fail" if signals else "pass",
            },
            detail=_cut("; ".join(signals), TARGET_CHARS) if signals else None,
        ),
    )


@_safe
def fetch_failed(ref: Any, error: Any) -> None:
    """Emit source_dropped for a page that could not be fetched."""
    ev.emit(
        "source_dropped",
        {
            "ref": _cut(ref, REF_CHARS),
            "stage": "fetch",
            "reason": "fetch_failed",
            "detail": _cut(error, TARGET_CHARS),
        },
    )


@_safe
def urls_dropped(pairs: Iterable[Sequence[Any]]) -> None:
    """Emit the results that were not chosen to be read, with the reason.

    [(url, "duplicate" | "not_selected")]; duplicate = read already or listed twice,
    not_selected = further down than the number to read.
    """
    for url, reason in pairs:
        ev.emit(
            "source_dropped",
            {"ref": _cut(url, REF_CHARS), "stage": "pick", "reason": reason},
        )


# --- passages, claims, checks ------------------------------------------------------


def _page_texts(pages: Any) -> dict[Any, str]:
    """The text of each page by its address."""
    texts: dict[Any, str] = {}
    for page in pages if is_list(pages) else []:
        if is_dict(page):
            texts[page.get("url")] = page.get("text") or ""
    return texts


def _passage_extracted(passage: Json, texts: dict[Any, str], anchored: Any) -> None:
    ref = passage.get("ref") or passage.get("url") or ""
    source_text = texts.get(passage.get("url"), "")
    start = source_text.find(passage["text"])
    payload: Json = {
        "id": passage_id(ref, passage["text"]),
        "source": _cut(ref, REF_CHARS),
        "quote": _cut(passage["text"], QUOTE_CHARS),
        "anchor_ok": bool(anchored(passage["text"], source_text)),
        "by": "collect_passages",
    }
    if start >= 0:
        payload.update(start=start, end=start + len(passage["text"]))
    ev.emit("passage_extracted", _with(payload, subtask=subtask()))


@_safe
def passages_collected(passages: Iterable[Json], pages: Any, anchored: Any) -> None:
    """Emit passage_extracted for every passage handed to the model.

    anchored(quote, page text) -> bool says whether it occurs in its page.
    """
    texts = _page_texts(pages)
    for p in passages:
        _passage_extracted(p, texts, anchored)


def _cited(answer: Any, passages: Any) -> list[tuple[Json, str]]:
    """The cited sources of an answer with the id of the passage each one quotes."""
    by_number = (
        {p.get("n"): p for p in passages if is_dict(p)} if is_list(passages) else {}
    )
    sources = answer.get("sources") if is_dict(answer) else None
    cited: list[tuple[Json, str]] = []
    for source in sources if is_list(sources) else []:
        passage = by_number.get(source.get("n")) if is_dict(source) else None
        if passage:
            ref = passage.get("ref") or passage.get("url")
            cited.append((source, passage_id(ref, passage["text"])))
    return cited


def _quote_checks(cited: list[tuple[Json, str]], outcome: Json, kept: set[Any]) -> None:
    """A check_run per cited quote and one per answer that cited no such passage."""
    for source, pid in cited:
        ok = str(source.get("quote", "")).strip() in kept
        ev.emit(
            "check_run",
            _with(
                {"name": "quote_in_source", "target": pid, "result": _result(ok)},
                detail=None if ok else "the quote is not in the passage",
            ),
        )
    for entry in outcome.get("dropped", []):
        if entry.get("reason") == "no such passage":
            ev.emit(
                "check_run",
                {
                    "name": "quote_in_source",
                    "target": "",
                    "result": "fail",
                    "detail": f"no such passage: {entry.get('n')}",
                },
            )


def _result(ok: Any) -> str:
    return "pass" if ok else "fail"


def _claimed_text(outcome: Json) -> str:
    """The text of what was claimed; empty where nothing was claimed."""
    if outcome.get("status") == "answered":
        text = outcome.get("answer")
    elif outcome.get("demoted"):
        # the model answered, but no quote held: its draft is a claim that was not
        # found in the pages
        text = outcome.get("draft")
    else:
        return ""  # the model itself said "unknown": nothing was claimed
    return str(text or "").strip()


@_safe
def answer_checked(answer: Any, outcome: Json, passages: Any) -> None:
    """Emit the quote check of an answer (anchor_answer).

    A check_run per cited quote, the claim, its verdict by the rule (style "anchor", no
    figure of confidence) and, for an answer, the sentence of the draft. answer: what
    the model gave; outcome: what anchor_answer made of it; passages: the numbered
    passages the model saw.
    """
    cited = _cited(answer, passages)
    kept_quotes = {k["quote"] for k in outcome.get("sources", [])}
    _quote_checks(cited, outcome, kept_quotes)
    text = _claimed_text(outcome)
    if not text:
        return
    answered = outcome.get("status") == "answered"
    cid = claim_id(text)
    ev.emit(
        "claim_made",
        _with(
            {
                "id": cid,
                "text": _cut(text, CLAIM_MAX),
                "passages": [pid for _, pid in cited][:MAX_CLAIM_PASSAGES],
                "by": "model",
            },
            subtask=subtask(),
        ),
    )
    kept_ids = [
        pid
        for source, pid in cited
        if str(source.get("quote", "")).strip() in kept_quotes
    ]
    ev.emit(
        "claim_verified",
        _with(
            {
                "claim": cid,
                "verdict": "supported" if answered else "not_found",
                "style": "anchor",
                "judge": {"actor": "rule:anchor_answer", "model": None},
                "confidence": None,
            },
            passage=kept_ids[0] if kept_ids else None,
        ),
    )
    if answered:
        ev.emit("draft_sentence", {"text": _cut(text, CLAIM_MAX), "claims": [cid]})


# --- plans, facts, calculations ----------------------------------------------------


def _plan_check(name: Any, ok: Any, detail: Any) -> Json:
    return _with(
        {"name": _cut(name, SMALL_CHARS), "result": _result(ok)},
        detail=_cut(detail, TARGET_CHARS) if detail else None,
    )


@_safe
def plan_checked(
    origin: Any,
    plan: Any,
    checks: Iterable[Sequence[Any]],
    goals: Any = None,
    subtasks: Any = None,
) -> None:
    """Emit plan_made: checks = [(name, passed, detail)]."""
    shown = [_plan_check(n, ok, d) for n, ok, d in checks][:MAX_PLAN_CHECKS]
    ev.emit(
        "plan_made",
        _with(
            {"origin": origin, "plan": plan, "checks": shown},
            goals=goals,
            subtasks=subtasks,
        ),
    )


@_safe
def fact_passages(facts: Iterable[Json]) -> None:
    """Emit the verified quotes behind the facts of a final answer as passages.

    They are passages of their own (a sub-passage of what was read): source = the
    address, anchor_ok because they passed the check.
    """
    for f in facts:
        payload = {
            "id": passage_id(f["url"], f["quote"]),
            "source": _cut(f["url"], REF_CHARS),
            "quote": _cut(f["quote"], QUOTE_CHARS),
            "anchor_ok": True,
            "by": "facts_table",
        }
        ev.emit("passage_extracted", _with(payload, subtask=f.get("sub")))


@_safe
def facts_open(open_slots: Iterable[Sequence[Any]]) -> None:
    """Emit slot_opened for every sub-question that no verified quote answered.

    [(sub id, question)]
    """
    for sub_id, question in open_slots:
        ev.emit(
            "slot_opened",
            {
                "subtask": str(sub_id),
                "target": _cut(question, TARGET_CHARS),
                "why": "no answer with a verified quote in the pages read",
            },
        )


@_safe
def calculation_done(request: Any, outcome: Json) -> None:
    """Emit the check_run of a calculation."""
    target = (request or {}).get("op") if is_dict(request) else ""
    ev.emit(
        "check_run",
        _with(
            {
                "name": "calculate",
                "target": _cut(target, TARGET_CHARS),
                "result": _result(outcome.get("ok")),
            },
            detail=_cut(outcome.get("text"), TARGET_CHARS),
        ),
    )
