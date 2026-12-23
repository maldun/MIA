# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The code steps of the research pipelines (ui/REQUIREMENTS_CORE.md 13.1, 13b).

The pipelines themselves are library entries; what is decided by code, not by a
model, lives here:

  top_urls(hits, n)        the first n distinct addresses of a search result
  collect_passages(question, pages, ...)
                           the passages of the fetched pages that share most words
                           with the question, numbered, within a character budget,
                           rendered as untrusted web text
  check_plan(plan, question)
                           normalize_plan plus the checks of 13b ST11: what asks for
                           what the question states, what has little to do with the
                           question, near-duplicates, multi-step plans that lose the
                           question, the question's own words for a single lookup,
                           calculations flagged by wording; every change is reported
  check_typed_plan / typed_prepare / typed_lookup_record / typed_other /
  typed_summary            a typed plan (13b ST10) is checked, then run step by step:
                           the next step with the results of the earlier ones
                           substituted (#2 becomes "Nordbau"), a lookup answered with
                           a quote and a bare value, an operation done by code,
                           blocked when a step it needs has no value
  normalize_plan(plan, question)
                           the plan of a model made safe: one to four sub-questions
                           with a query each (the question itself when the plan is
                           empty), and whether it is a single lookup
  facts_table(subquestions, results)
                           the verified answers of the sub-questions as numbered
                           facts for the final answer (and as passages to anchor it
                           again)
  calculate(request)       the calculation a model asked for, done by code: weekday,
                           years_between, days_between, add_days (dates as
                           YYYY-MM-DD, years as YYYY)
  only_result(results)     the first result of a list (a single lookup needs no
                           composing)
  anchor_answer(answer, passages)
                           what a model answered, made safe: a source stays only if
                           its quote really occurs in the passage it cites; an answer
                           without a single verified source is demoted to "unknown"
                           (a research pipeline never states what it cannot quote)
"""

import datetime
import re
from collections.abc import Callable
from typing import Any

from . import checks, evidence, plans, web_tools
from .json_types import Json, is_dict, is_list
from .research_constants import (
    ASK_WORDS,
    CONTEXT_BUDGET,
    DROPPED_QUOTE_CHARS,
    FUNCTIONS,
    MAX_STEPS,
    MAX_SUBQUESTIONS,
    MIN_COVERAGE,
    MIN_QUESTION_CHARS,
    MIN_SHARED,
    MIN_WORD_CHARS,
    MONTHS,
    NO_ANSWER,
    PASSAGE_CHARS,
    PASSAGE_OVERLAP,
    SIMILAR,
    STEM_CHARS,
    STOP_WORDS,
    TOP_URLS,
)
from .research_constants import CALCULATION as _CALCULATION
from .research_constants import COMPOUND as _COMPOUND
from .research_constants import NAME_OF as _NAME_OF

__all__ = [
    "FUNCTIONS",
    "MAX_SUBQUESTIONS",
    "NO_ANSWER",
    "anchor_answer",
    "calculate",
    "check_plan",
    "check_typed_plan",
    "collect_passages",
    "facts_table",
    "normalize_plan",
    "only_result",
    "to_date",
    "to_number",
    "top_urls",
    "typed_lookup_record",
    "typed_other",
    "typed_prepare",
    "typed_start",
    "typed_summary",
]


def _words(text: Any) -> set[str]:
    found = re.findall(r"[^\W_]{3,}", str(text).casefold())
    return {w for w in found if w not in STOP_WORDS}


# --- choosing pages and passages ------------------------------------------------------


def _excluded(exclude: Any) -> set[str]:
    if not is_list(exclude):
        return set()
    return {web_tools.normalize_url(u) for u in exclude if isinstance(u, str)}


def _web_address(item: Any) -> str | None:
    url = item.get("url") if is_dict(item) else None
    if isinstance(url, str) and url.startswith(("http://", "https://")):
        return url
    return None


def top_urls(hits: Any, n: Any = TOP_URLS, exclude: Any = None) -> list[str]:
    """The first n distinct web addresses of a search result, without the excluded."""
    results: Any = hits.get("results") if is_dict(hits) else hits
    urls: list[str] = []
    seen = _excluded(exclude)
    dropped: list[tuple[str, str]] = []
    for item in results if is_list(results) else []:
        url = _web_address(item)
        if url is None:
            continue
        if len(urls) >= max(0, int(n)):
            dropped.append((url, "not_selected"))
            continue
        key = web_tools.normalize_url(url)
        if key not in seen:
            seen.add(key)
            urls.append(url)
        else:
            dropped.append((url, "duplicate"))
    evidence.urls_dropped(dropped)
    return urls


# a candidate passage: score, -index, url, title, text, ref
_Candidate = tuple[int, int, str, str, str, str]


def _page_candidates(
    wanted: set[str], page: Json, per_page: Any, size: int
) -> list[_Candidate]:
    """The best passages of one page."""
    chunks = web_tools.chunk_text(page["text"], size=size, overlap=PASSAGE_OVERLAP)
    scored = [
        (len(wanted & _words(chunk)), -index, chunk)
        for index, chunk in enumerate(chunks)
    ]
    best = sorted(scored, reverse=True)[: max(1, int(per_page))]
    url = page.get("url", "")
    title = page.get("title", "")
    ref = page.get("ref") or page.get("url", "")
    return [(score, -index, url, title, chunk, ref) for score, index, chunk in best]


def _within_budget(candidates: list[_Candidate], budget: int) -> list[Json]:
    """The numbered passages, best first, up to the budget (at least one)."""
    passages: list[Json] = []
    total = 0
    for score, _, url, title, chunk, ref in sorted(
        candidates, key=lambda c: (-c[0], c[1])
    ):
        if total + len(chunk) > budget and passages:
            continue
        passages.append(
            {
                "n": len(passages) + 1,
                "url": url,
                "ref": ref,
                "title": title,
                "text": chunk,
                "score": score,
            }
        )
        total += len(chunk)
    return passages


def _quoted_in(quote: str, source: str) -> bool:
    return checks.quote_in_source(quote, source)["status"] == "pass"


def _context(passages: list[Json]) -> str:
    blocks = [
        f"[{p['n']}] {p['title'] or 'page'} ({p['url']})\n"
        f"{web_tools.untrusted(p['text'], p['url'])}"
        for p in passages
    ]
    return "\n\n".join(blocks) or "(no pages could be read)"


def collect_passages(
    question: Any,
    pages: Any,
    per_page: Any = 2,
    size: int = PASSAGE_CHARS,
    budget: int = CONTEXT_BUDGET,
) -> Json:
    """The passages of the pages that share most words with the question.

    Returns:
        {"passages": [{n, url, title, text, score}], "context": text for the model,
        "signals": phrases that look like instructions, "pages": number used}
    """
    wanted = _words(question)
    candidates: list[_Candidate] = []
    signals: set[str] = set()
    used = 0
    for page in pages if is_list(pages) else []:
        if not is_dict(page) or not page.get("text"):
            continue
        used += 1
        signals.update(page.get("signals") or [])
        candidates.extend(_page_candidates(wanted, page, per_page, size))
    passages = _within_budget(candidates, budget)
    evidence.passages_collected(passages, pages, _quoted_in)
    return {
        "passages": passages,
        "context": _context(passages),
        "signals": sorted(signals),
        "pages": used,
    }


# --- anchoring the answer -------------------------------------------------------------


def _plain_value(text: Any) -> str:
    """A value as plain words for the comparison with a quote.

    Lower case, no punctuation, no thousands separators.
    """
    joined = re.sub(r"(?<=\d),(?=\d{3})", "", str(text))
    return " ".join(re.sub(r"[^\w.]+", " ", joined.casefold()).split())


def anchor_answer(answer: Any, passages: Any) -> Json:
    """The answer of a model with only the sources that really quote a passage.

    Inside a run the check is logged: a check_run per cited quote, the claim, the
    verdict of the rule and the sentence of the draft (evidence.py).

    Returns:
        {"answer", "status": answered | unknown, "sources": [{url, quote}],
        "dropped": [...], "demoted": bool,
        "draft": the model's answer when it was demoted}
    """
    outcome = _anchor(answer, passages)
    evidence.answer_checked(answer, outcome, passages)
    return outcome


def _drop(number: Any, quote: str, passage: Any) -> Json:
    reason = "no such passage" if not passage else "the quote is not in the passage"
    return {"n": number, "quote": quote[:DROPPED_QUOTE_CHARS], "reason": reason}


def _numbered(passages: Any) -> dict[Any, Json]:
    """The passages by their number."""
    listed: Any = passages if is_list(passages) else []
    return {p.get("n"): p for p in listed if is_dict(p)}


def _sources(answer: Json, by_number: dict[Any, Json]) -> tuple[list[Json], list[Json]]:
    """The cited sources that hold, and those that are dropped."""
    cited: Any = answer.get("sources")
    kept: list[Json] = []
    dropped: list[Json] = []
    for source in cited if is_list(cited) else []:
        if not is_dict(source):
            continue
        passage = by_number.get(source.get("n"))
        quote = str(source.get("quote", "")).strip()
        if passage and quote and _quoted_in(quote, passage["text"]):
            entry = {"url": passage["url"], "quote": quote}
            if entry not in kept:
                kept.append(entry)
        else:
            dropped.append(_drop(source.get("n"), quote, passage))
    return kept, dropped


def _bare_value(answer: Json, kept: list[Json]) -> Json:
    """The bare value of a lookup (a name, a number, a date).

    Only if it stands in a verified quote; {} for an answer without a value.
    """
    if "value" not in answer:
        return {}
    value = str(answer.get("value") or "").strip()
    stands = value and any(
        _plain_value(value) in _plain_value(k["quote"]) for k in kept
    )
    return {"value": value if stands else None}


def _unknown(text: str, dropped: list[Json], extra: Json, draft: str = "") -> Json:
    """An answer without sources; with a draft it is a demoted one."""
    outcome: Json = {
        "answer": text,
        "status": "unknown",
        "sources": [],
        "dropped": dropped,
        "demoted": bool(draft),
    }
    if draft:
        outcome["draft"] = draft
    if extra:
        outcome["value"] = None
    return outcome


def _anchor(answer: Any, passages: Any) -> Json:
    # numbered before the answer is looked at: a number that cannot be a key is an error
    by_number = _numbered(passages)
    if not is_dict(answer):
        return _unknown(NO_ANSWER, [], {})
    kept, dropped = _sources(answer, by_number)
    text, status = str(answer.get("answer", "")).strip(), answer.get("status")
    extra = _bare_value(answer, kept)
    if status != "answered" or not text:
        return _unknown(text or NO_ANSWER, dropped, extra)
    if not kept:
        return _unknown(NO_ANSWER, dropped, extra, draft=text)
    return {
        "answer": text,
        "status": "answered",
        "sources": kept,
        "dropped": dropped,
        "demoted": False,
        **extra,
    }


# --- numbers and dates ----------------------------------------------------------------


def to_number(value: Any) -> float | None:
    """The first number in a text (thousands separators allowed), or None."""
    match = re.search(r"-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?", str(value))
    return float(match.group(0).replace(",", "")) if match else None


def _named_date(year: str, month: str, day: str) -> datetime.date | None:
    number = MONTHS.get(month.lower())
    return datetime.date(int(year), number, int(day)) if number else None


def _iso_date(text: str) -> datetime.date | None:
    match = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if not match:
        return None
    year, month, day = match.groups()
    return datetime.date(int(year), int(month), int(day))


def _day_first_date(text: str) -> datetime.date | None:
    pattern = r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3,9})\.?,?\s+(\d{4})\b"
    match = re.search(pattern, text)
    if not match:
        return None
    day, month, year = match.groups()
    return _named_date(year, month, day)


def _month_first_date(text: str) -> datetime.date | None:
    pattern = r"\b([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})\b"
    match = re.search(pattern, text)
    if not match:
        return None
    month, day, year = match.groups()
    return _named_date(year, month, day)


def to_date(value: Any) -> datetime.date | None:
    """A date in a text (YYYY-MM-DD, 5 June 1998, June 5, 1998), or None."""
    text = str(value)
    try:
        for read in (_iso_date, _day_first_date, _month_first_date):
            day = read(text)
            if day:
                return day
    except ValueError:
        return None
    return None


def _as_year_or_date(value: Any) -> str | None:
    day = to_date(value)
    if day:
        return day.isoformat()
    match = re.search(r"\b(\d{4})\b", str(value))
    return match.group(1) if match else None


def _number_text(number: float) -> str:
    return str(int(number)) if float(number).is_integer() else f"{number:g}"


# --- typed plans ----------------------------------------------------------------------


def _rule_problem(plan: Any, question: Any) -> str | None:
    """The first rule a structurally sound plan breaks."""
    if not any(is_dict(s) and s.get("op") == "lookup" for s in plan["steps"]):
        return "a plan needs at least one lookup"
    if len(plan["steps"]) > MAX_STEPS:
        return f"more than {MAX_STEPS} steps"
    if not (_COMPOUND.search(str(question)) or _CALCULATION.search(str(question))):
        return "a simple question needs no plan"
    return None


def check_typed_plan(plan: Any, question: Any) -> Json:
    """Says whether a typed plan is run.

    Only if its structure is sound (plans.typed_problems) and the question is one for
    a plan (a comparison, a chain, two questions in one, or a calculation); a simple
    question takes the cheap way.

    Returns:
        {"valid", "plan", "problems"}
    """
    problems = plans.typed_problems(plan)
    broken = None if problems else _rule_problem(plan, question)
    if broken:
        problems.append(broken)
    given: Any = (plan.get("steps") if is_dict(plan) else []) or []
    steps: list[Json] = [s for s in given if is_dict(s)]
    goals = {
        str(s.get("id")): _label(s)
        for s in steps
        if s.get("op") == "lookup" and s.get("id") is not None
    }
    found = [("typed_plan", False, p) for p in problems] or [("typed_plan", True, "")]
    evidence.plan_checked(
        "typed", plan if is_dict(plan) else {}, found, goals=goals, subtasks=len(steps)
    )
    return {
        "valid": not problems,
        "plan": plan if is_dict(plan) else {},
        "problems": problems,
    }


def typed_start() -> list[Json]:
    """The values before the first step."""
    return []


def _label(step: Json, entity: str | None = None) -> str:
    named = entity if entity is not None else step.get("entity", "")
    return f"{step.get('attribute', '')} of {named}"


def _other(step: Json, blocked: bool) -> Json:
    return {"done": False, "kind": "other", "step": step, "blocked": blocked}


def _prepare_lookup(step: Json, finished: dict[Any, Json]) -> Json:
    """A runnable lookup with its entity substituted, or a blocked step."""
    entity = step["entity"]
    if str(entity).startswith("#"):
        source = finished.get(int(str(entity)[1:]))
        if not source or not source.get("ok"):
            return _other(step, True)
        entity = str(source["value"])
    return {
        "done": False,
        "kind": "lookup",
        "step": step,
        "label": _label(step, entity),
        "question": f"What is the {step['attribute']} of {entity}?",
        "query": f"{step['attribute']} {entity}",
    }


def _blocked(step: Json, finished: dict[Any, Json]) -> bool:
    refs = [a for a in step.get("args", []) if str(a).startswith("#")]
    return any(not finished.get(int(str(r)[1:]), {}).get("ok") for r in refs)


def typed_prepare(plan: Json, values: Any, question: str = "") -> Json:
    """The next step to run.

    Returns:
        {"done": True}, or {"done": False, "kind": "lookup", "step", "question",
        "query", "label"} (a runnable lookup, its entity substituted), or
        {"done": False, "kind": "other", "step"} for an operation or a step that is
        blocked because a step it needs has no value
    """
    finished: dict[Any, Json] = {v["id"]: v for v in values}
    for step in plan.get("steps", []):
        if step["id"] in finished:
            continue
        if step["op"] == "lookup":
            return _prepare_lookup(step, finished)
        return _other(step, _blocked(step, finished))
    return {"done": True}


def typed_lookup_record(values: Any, current: Json, attempt: Any) -> list[Json]:
    """The values so far plus the result of the lookup just run.

    It is ok only if the answer is supported by a quote and has a bare value that
    stands in the quote.
    """
    given: Json = attempt if is_dict(attempt) else {}
    ok = given.get("status") == "answered" and bool(given.get("value"))
    step = current["step"]
    record = {
        "id": step["id"],
        "kind": "lookup",
        "label": current["label"],
        "question": current["question"],
        "ok": ok,
        "value": given.get("value") if ok else None,
        "result": {k: given.get(k) for k in ("answer", "status", "sources")},
    }
    return [*values, record]


def _operand(args: Any, finished: dict[Any, Json], index: int) -> Json:
    a = args[index]
    if str(a).startswith("#"):
        return finished[int(a[1:])]
    return {"value": a, "label": str(a), "ok": True}


def _difference(
    step: Json, first: Json, second: Json, numbers: tuple[float, float]
) -> Json:
    na, nb = numbers
    unit = f" {step['unit']}" if step.get("unit") else ""
    gap = _number_text(abs(na - nb))
    text = (
        f"{first['label']} = {_number_text(na)}, "
        f"{second['label']} = {_number_text(nb)}: "
        f"the difference is {gap}{unit}."
    )
    return {"ok": True, "value": gap, "text": text}


def _comparison(first: Json, second: Json, numbers: tuple[float, float]) -> Json:
    na, nb = numbers
    high, low = (first, second) if na >= nb else (second, first)
    text = (
        f"{first['label']} = {_number_text(na)}, "
        f"{second['label']} = {_number_text(nb)}: "
        f"the larger value is {high['label']}, the smaller value is {low['label']}."
    )
    return {"ok": True, "value": high["label"], "text": text}


def _of_numbers(step: Json, first: Json, second: Any) -> Json:
    """The outcome of difference or compare."""
    na, nb = to_number(first["value"]), to_number(second["value"])
    if na is None or nb is None:
        text = (
            f"(the values {first['value']!r} and {second['value']!r} are not numbers)"
        )
        return {"text": text}
    if step["op"] == "difference":
        return _difference(step, first, second, (na, nb))
    return _comparison(first, second, (na, nb))


def _full_date(value: Any) -> str | None:
    day = to_date(value)
    return day.isoformat() if day else None


def _date_request(op: str, first: Json, second: Json | None) -> Json:
    """What calculate() is asked for an operation on dates."""
    request: Json = {"op": op}
    if op == "weekday":
        request["a"] = _full_date(first["value"])
    elif op == "add_days":
        number = to_number(second["value"]) if second else None
        request["a"] = _full_date(first["value"])
        request["n"] = int(number) if number is not None else None
    elif op in ("days_between", "years_between"):
        request["a"] = _as_year_or_date(first["value"])
        request["b"] = _as_year_or_date(second["value"]) if second else None
    return request


def _of_dates(op: str, first: Json, second: Json | None) -> Json:
    request = _date_request(op, first, second)
    if request.get("a"):
        done = calculate(request)
    else:
        text = f"(no usable date or year in {first['value']!r})"
        done = {"ok": False, "text": text}
    return {
        "ok": done["ok"],
        "text": f"{first['label'] if op == 'weekday' else op}: {done['text']}",
        "value": done["text"] if done["ok"] else None,
    }


def _operation(step: Json, finished: dict[Any, Json]) -> Json:
    args: Any = step.get("args", [])
    first = _operand(args, finished, 0)
    second = _operand(args, finished, 1) if len(args) > 1 else None
    op = step["op"]
    if op in ("difference", "compare"):
        return _of_numbers(step, first, second)
    return _of_dates(op, first, second)


def typed_other(values: Any, current: Json) -> list[Json]:
    """Runs the operation of the step, or records that it is blocked.

    The operations are difference, compare, weekday, days_between, years_between and
    add_days, with the values so far.
    """
    step = current["step"]
    finished: dict[Any, Json] = {v["id"]: v for v in values}
    entry: Json = {
        "id": step["id"],
        "kind": "op",
        "op": step["op"],
        "label": step["op"],
        "ok": False,
        "value": None,
        "text": "(blocked: a step it needs has no value)",
    }
    if not current.get("blocked"):
        entry.update(_operation(step, finished))
    return [*values, entry]


def typed_summary(plan: Any, values: Any, question: str = "") -> Json:
    """The lookups as numbered facts and the operations as one text.

    Returns:
        {"facts" ..., "context", "passages", "answered", "open", "calculation"}
    """
    lookups = [v for v in values if v["kind"] == "lookup"]
    asked = [{"id": v["id"], "question": v["question"]} for v in lookups]
    results = [
        dict(v["result"], status="answered" if v["ok"] else "unknown") for v in lookups
    ]
    table = facts_table(asked, results)
    table["calculation"] = (
        "\n".join(
            f"Step {int(v['id'])} ({v['op']}): {v['text']}"
            for v in values
            if v["kind"] == "op"
        )
        or "(no calculation)"
    )
    return table


# --- free plans -----------------------------------------------------------------------


def normalize_plan(plan: Any, question: Any) -> Json:
    """The plan of a model made safe. Inside a run: plan_made (origin free).

    Returns:
        {"subquestions": [{id, question, query}], "needs_calculation": bool,
        "single": bool}
    """
    result = _normalize(plan, question)
    goals = {str(s["id"]): s["question"] for s in result["subquestions"]}
    evidence.plan_checked(
        "free", result, [], goals=goals, subtasks=len(result["subquestions"])
    )
    return result


def _whole_question(question: Any) -> list[Json]:
    """The question itself as the only lookup."""
    return [{"id": 1, "question": str(question), "query": str(question)}]


def _sub_questions(items: Any) -> list[Json]:
    subs: list[Json] = []
    seen: set[str] = set()
    for item in items if is_list(items) else []:
        text = str(item.get("question", "")).strip() if is_dict(item) else ""
        if len(text) < MIN_QUESTION_CHARS or text.casefold() in seen:
            continue
        seen.add(text.casefold())
        query = " ".join(str(item.get("query", "")).split()) or text
        subs.append({"id": len(subs) + 1, "question": text, "query": query})
        if len(subs) >= MAX_SUBQUESTIONS:
            break
    return subs


def _normalize(plan: Any, question: Any) -> Json:
    items = plan.get("subquestions") if is_dict(plan) else None
    subs = _sub_questions(items) or _whole_question(question)
    needs = bool(plan.get("needs_calculation")) if is_dict(plan) else False
    return {"subquestions": subs, "needs_calculation": needs, "single": len(subs) == 1}


def _stems(text: Any) -> set[str]:
    """The content words of a text, cut to four letters (founded = founding)."""
    return {
        w[:STEM_CHARS]
        for w in re.findall(r"[^\W_]+", str(text).casefold())
        if len(w) >= MIN_WORD_CHARS and w not in STOP_WORDS and w not in ASK_WORDS
    }


def _same_lookup(a: set[str], b: set[str]) -> bool:
    """Two lookups are the same when one has no word the other lacks, or nearly so."""
    return bool(a and b) and (a <= b or b <= a or len(a & b) / len(a | b) >= SIMILAR)


def _change(rule: str, detail: str) -> Json:
    """One reported change of a plan."""
    return {"rule": rule, "detail": detail}


def _off_plan(sub: Json, question: Any, wanted: set[str]) -> Json | None:
    """Why a sub-question of several is dropped, or None."""
    asked = sub["question"]
    named = _NAME_OF.search(asked.strip())
    if named and named.group(1).casefold() in str(question).casefold():
        return _change(
            "nothing new",
            f"dropped {asked!r}: it asks for the name of {named.group(1)}, "
            "which the question already names",
        )
    if len(_stems(asked) & wanted) < MIN_SHARED:
        return _change(
            "off topic",
            f"dropped {asked!r}: it shares fewer than {MIN_SHARED} content words "
            "with the question",
        )
    return None


def _on_topic(
    subs: list[Json], question: Any, wanted: set[str], changes: list[Json]
) -> list[Json]:
    if len(subs) <= 1:
        return subs
    kept: list[Json] = []
    for sub in subs:
        dropped = _off_plan(sub, question, wanted)
        if dropped:
            changes.append(dropped)
        else:
            kept.append(sub)
    return kept


def _merge(merged: list[Json], sub: Json, changes: list[Json]) -> None:
    """Adds a lookup to the merged ones unless it says what one of them says."""
    own = _stems(sub["question"])
    twin = next(
        (m for m in merged if own and _same_lookup(own, _stems(m["question"]))), None
    )
    if twin is None:
        merged.append(sub)
    elif own > _stems(twin["question"]):
        # the later one says everything the earlier said and more: it replaces it
        detail = (
            f"dropped {twin['question']!r}: {sub['question']!r} says the same and more"
        )
        changes.append(_change("redundant", detail))
        merged[merged.index(twin)] = sub
    else:
        detail = f"dropped {sub['question']!r}: the same lookup as {twin['question']!r}"
        changes.append(_change("redundant", detail))


def _covers(subs: list[Json], wanted: set[str], changes: list[Json]) -> bool:
    """False when a plan of several lookups loses too much of the question."""
    if len(subs) <= 1:
        return True
    covered = set[str]().union(
        *(_stems(s["question"] + " " + s["query"]) for s in subs)
    )
    share = len(covered & wanted) / len(wanted) if wanted else 1.0
    if share >= MIN_COVERAGE:
        return True
    detail = (
        f"the plan keeps only {share:.0%} of the question's content words: "
        "the question itself is used"
    )
    changes.append(_change("coverage", detail))
    return False


def _verbatim(
    subs: list[Json], question: Any, fallback: bool, changes: list[Json]
) -> list[Json]:
    """A single lookup keeps the question's own words."""
    asked = str(question).strip()
    only = subs[0]
    if only["question"].strip() == asked and only["query"].strip() == asked:
        return subs
    if not fallback:
        detail = (
            f"a single lookup keeps the question's own words (was {only['question']!r})"
        )
        changes.append(_change("verbatim", detail))
    return _whole_question(question)


def _checked_lookups(
    subs: list[Json], question: Any, calculation: bool, changes: list[Json]
) -> tuple[list[Json], bool]:
    """The lookups after the checks, and whether the question replaced them."""
    compound = _COMPOUND.search(str(question))
    if len(subs) > 1 and not compound and not calculation:
        detail = (
            "the question has no sign of a comparison, a chain or two questions in "
            "one: the question itself is the only lookup "
            f"(the planner wrote {len(subs)})"
        )
        changes.append(_change("simple question", detail))
        subs = []
    wanted = _stems(question)
    merged: list[Json] = []
    for sub in _on_topic(subs, question, wanted, changes):
        _merge(merged, sub, changes)
    fallback = not _covers(merged, wanted, changes)
    if fallback:
        merged = []
    if not merged:
        merged, fallback = _whole_question(question), True
    if len(merged) == 1 and not calculation:
        merged = _verbatim(merged, question, fallback, changes)
    return merged, fallback


def check_plan(plan: Any, question: Any) -> Json:
    """normalize_plan plus the checks of 13b ST11.

    Returns:
        The plan with "checks": [{rule, detail}] (what was changed and why) and
        "fallback": True when the plan was replaced by the question itself.
    """
    base = _normalize(plan, question)
    changes: list[Json] = []
    needs = base["needs_calculation"]
    # then the lookups are the facts the calculation needs, not the question itself
    calculation = needs or bool(_CALCULATION.search(str(question)))
    subs, fallback = _checked_lookups(
        list(base["subquestions"]), question, calculation, changes
    )
    for index, sub in enumerate(subs, 1):
        sub["id"] = index
    if not needs and calculation:
        needs = True
        detail = "the wording of the question asks for a calculation"
        changes.append(_change("calculation", detail))
    result = {
        "subquestions": subs,
        "needs_calculation": needs,
        "single": len(subs) == 1,
        "checks": changes,
        "fallback": fallback,
    }
    found = [(c["rule"], False, c["detail"]) for c in changes] or [
        ("plan_rules", True, "")
    ]
    evidence.plan_checked(
        "free",
        {k: v for k, v in result.items() if k != "checks"},
        found,
        goals={str(s["id"]): s["question"] for s in subs},
        subtasks=len(subs),
    )
    return result


# --- composing ------------------------------------------------------------------------


def only_result(results: Any) -> Any:
    """The first result of a list."""
    if is_list(results) and results:
        return results[0]
    return {"answer": NO_ANSWER, "status": "unknown", "sources": []}


def _result_of(results: Any, index: int) -> Json:
    if is_list(results) and index < len(results) and is_dict(results[index]):
        return results[index]
    return {}


def _add_facts(sub: Json, result: Json, facts: list[Json], lines: list[str]) -> None:
    """The numbered quotes of one answered sub-question."""
    lines.append(
        f"Sub-question {sub.get('id')}: {sub.get('question')}\n"
        f"  Answer: {result.get('answer')}"
    )
    for source in result["sources"]:
        n = len(facts) + 1
        facts.append(
            {
                "n": n,
                "sub": sub.get("id"),
                "question": sub.get("question"),
                "answer": result.get("answer"),
                "url": source["url"],
                "quote": source["quote"],
            }
        )
        lines.append(f'  [{n}] quote from {source["url"]}: "{source["quote"]}"')


def facts_table(subquestions: Any, results: Any) -> Json:
    """The verified answers of the sub-questions as numbered facts.

    Returns:
        {"facts": [{n, sub, question, answer, url, quote}],
        "passages": [{n, url, text}], "context": text, "answered": int,
        "open": [questions]}
    """
    facts: list[Json] = []
    lines: list[str] = []
    open_questions: list[Any] = []
    subs: list[Any] = subquestions if is_list(subquestions) else []
    for index, sub in enumerate(subs):
        result = _result_of(results, index)
        if result.get("status") != "answered" or not result.get("sources"):
            open_questions.append(sub.get("question"))
            lines.append(
                f"Sub-question {sub.get('id')}: {sub.get('question')}\n"
                "  No answer was found in the pages read."
            )
            continue
        _add_facts(sub, result, facts, lines)
    evidence.fact_passages(facts)
    evidence.facts_open(
        [
            (sub.get("id"), sub.get("question"))
            for sub in subs
            if sub.get("question") in open_questions
        ]
    )
    return {
        "facts": facts,
        "passages": [{"n": f["n"], "url": f["url"], "text": f["quote"]} for f in facts],
        "context": "\n".join(lines) or "(nothing was found)",
        "answered": len({f["sub"] for f in facts}),
        "open": open_questions,
    }


# --- calculations ---------------------------------------------------------------------

# a date or a year: the year, and the day when the date is full
_When = tuple[int | None, datetime.date | None]


def _date(value: Any) -> _When:
    text = str(value).strip()
    if re.fullmatch(r"\d{4}", text):
        return int(text), None
    try:
        day = datetime.date.fromisoformat(text)
    except ValueError:
        return None, None
    return day.year, day


def calculate(request: Any) -> Json:
    """The calculation a model asked for.

    Args:
        request: {"op": weekday | years_between | days_between | add_days | none,
            "a", "b", "n"}

    Returns:
        {"ok", "text"}
    """
    outcome = _calculate(request)
    if is_dict(request) and request.get("op") not in (None, "", "none"):
        evidence.calculation_done(request, outcome)
    return outcome


def _failed(text: str) -> Json:
    return {"ok": False, "text": text}


def _done(text: str) -> Json:
    return {"ok": True, "text": text}


def _weekday(request: Json, a: _When, b: _When) -> Json:
    day = a[1]
    if day is None:
        return _failed("(the weekday needs a full date YYYY-MM-DD)")
    return _done(f"{day.isoformat()} was a {day.strftime('%A')}.")


def _full_years(a: datetime.date, b: datetime.date) -> int:
    early, late = sorted((a, b))
    before = (late.month, late.day) < (early.month, early.day)
    return late.year - early.year - before


def _years_between(request: Json, a: _When, b: _When) -> Json:
    (year_a, day_a), (year_b, day_b) = a, b
    if year_a is None or year_b is None:
        return _failed("(the years could not be read)")
    text = (
        f"{max(year_a, year_b)} - {min(year_a, year_b)} = {abs(year_b - year_a)} "
        f"calendar years between {request.get('a')} and {request.get('b')}."
    )
    if day_a and day_b:
        full = _full_years(day_a, day_b)
        text += f" Full years elapsed between the two dates: {full}."
    if year_a != year_b:
        earlier = request.get("a") if year_a < year_b else request.get("b")
        text += f" The earlier one is {earlier}."
    return _done(text)


def _days_between(request: Json, a: _When, b: _When) -> Json:
    day_a, day_b = a[1], b[1]
    if day_a is None or day_b is None:
        return _failed("(days between need two full dates)")
    return _done(
        f"{abs((day_b - day_a).days)} days between {day_a.isoformat()} "
        f"and {day_b.isoformat()}."
    )


def _add_days(request: Json, a: _When, b: _When) -> Json:
    day = a[1]
    needed = "(a full date and a number of days are needed)"
    if day is None:
        return _failed(needed)
    number: Any = request.get("n")
    try:
        moved = day + datetime.timedelta(days=int(number))
    except (TypeError, ValueError, AttributeError, OverflowError):
        return _failed(needed)
    return _done(f"{day.isoformat()} plus {number} days is {moved.isoformat()}.")


_CALCULATIONS: dict[str, Callable[[Json, _When, _When], Json]] = {
    "weekday": _weekday,
    "years_between": _years_between,
    "days_between": _days_between,
    "add_days": _add_days,
}


def _calculate(request: Any) -> Json:
    if not is_dict(request) or request.get("op") in (None, "", "none"):
        return _done("(no calculation)")
    op = request["op"]
    a, b = _date(request.get("a")), _date(request.get("b"))
    known = _CALCULATIONS.get(op) if isinstance(op, str) else None
    if known is None:
        return _failed(f"(unknown calculation {op})")
    return known(request, a, b)


FUNCTIONS.update(
    {
        "top_urls": top_urls,
        "collect_passages": collect_passages,
        "anchor_answer": anchor_answer,
        "normalize_plan": normalize_plan,
        "facts_table": facts_table,
        "calculate": calculate,
        "only_result": only_result,
        "check_plan": check_plan,
        "check_typed_plan": check_typed_plan,
        "typed_start": typed_start,
        "typed_prepare": typed_prepare,
        "typed_lookup_record": typed_lookup_record,
        "typed_other": typed_other,
        "typed_summary": typed_summary,
    }
)
