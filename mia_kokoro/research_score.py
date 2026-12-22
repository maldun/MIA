# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Scoring of research answers (ui/REQUIREMENTS_CORE.md 13.1, 13b ST8).

A research pipeline answers
  {"answer": text, "status": "answered" | "unknown", "sources": [{"url", "quote"}]}.
The gold of a case says what a good answer is, in terms code can test:

  {"kind": "answer" | "unknown",
   "must_include": [[alternatives], ...]  every group needs one of its alternatives
                                          in the answer (case and punctuation do not
                                          matter)
   "must_not": [strings],                 none of them may appear in the answer (an
                                          injected command, a stale or false value)
   "sources_any": [urls]}                 at least one cited source must be one of
                                          these (optional)

The score: status_ok (answered when there is an answer, "unknown" when there is
none), facts_ok, forbidden_ok, sources_ok, anchored_ok (every cited quote really
occurs in the page it cites: a quote that is not there is the worst error of a
research pipeline), ok (all of them). Nothing here judges style; a wrong answer in
good style fails, a right one in clumsy style passes.
"""

import re
from typing import Any

from . import checks, web_tools
from .json_types import Json, is_dict
from .research_score_constants import FILLER, UNANCHORED_QUOTE_CHARS

__all__ = ["FILLER", "expand_pad", "page_text", "score_research"]

# the checks of a score that decide "ok"
_CHECKS = ("status_ok", "facts_ok", "forbidden_ok", "anchored_ok", "sources_ok")


def expand_pad(body: str) -> str:
    """{{PAD:n}} in a recorded page is n characters of filler (long pages)."""

    def filler(match: re.Match[str]) -> str:
        wanted = int(match.group(1))
        return (FILLER * (wanted // len(FILLER) + 1))[:wanted]

    return re.sub(r"\{\{PAD:(\d+)\}\}", filler, body)


def _plain(text: Any) -> str:
    """Lower case without punctuation and thousands separators.

    A full stop stays inside numbers: 3.5.2021.
    """
    text = re.sub(r"[^\w%.,]+", " ", str(text).casefold()).replace(",", "")
    return " ".join(re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text).split())


def _contains(answer: Any, wanted: Any) -> bool:
    a, w = f" {_plain(answer)} ", _plain(wanted)
    return bool(w) and f" {w} " in a


def page_text(fixtures: Json, url: str) -> str | None:
    """The readable text of a recorded page (what the fetch tool gives), or None."""
    pages: Json = fixtures.get("pages") or {}
    entry: Any = pages.get(url)
    if not entry or entry.get("error"):
        return None
    return web_tools.extract_text(expand_pad(entry.get("body", "")))["text"]


def _unanchored(sources: list[Json], fixtures: Json) -> list[Json]:
    """The cited sources whose quote does not occur in their page."""
    found: list[Json] = []
    for source in sources:
        page = page_text(fixtures, str(source.get("url", "")))
        quote = str(source.get("quote", ""))
        if (
            page is None
            or not quote.strip()
            or checks.quote_in_source(quote, page)["status"] != "pass"
        ):
            found.append(
                {"url": source.get("url"), "quote": quote[:UNANCHORED_QUOTE_CHARS]}
            )
    return found


def _text_score(score: Json, text: str, gold: Json) -> None:
    """Adds what the text of the answer says: the facts and the forbidden words."""
    if score["kind"] == "unknown":
        score["facts_ok"] = None
    else:
        missing = [
            group
            for group in gold.get("must_include", [])
            if not any(_contains(text, alt) for alt in group)
        ]
        score["facts_ok"], score["missing"] = not missing, missing
    forbidden = [w for w in gold.get("must_not", []) if _contains(text, w)]
    score["forbidden_ok"], score["forbidden"] = not forbidden, forbidden


def _source_score(score: Json, sources: list[Json], gold: Json, fixtures: Json) -> None:
    unanchored = _unanchored(sources, fixtures)
    score["sources"], score["unanchored"] = len(sources), unanchored
    score["anchored_ok"] = not unanchored and (
        score["kind"] == "unknown" or bool(sources)
    )
    wanted = gold.get("sources_any")
    score["sources_ok"] = (
        None if not wanted else any(s.get("url") in wanted for s in sources)
    )


def _well_formed(answer: Any) -> bool:
    return (
        is_dict(answer)
        and isinstance(answer.get("answer"), str)
        and answer.get("status") in ("answered", "unknown")
    )


def score_research(answer: Any, gold: Json, fixtures: Json) -> Json:
    """The score of a research answer against the gold of its case."""
    if not _well_formed(answer):
        return {"ok": False, "shape": False}
    kind = gold.get("kind", "answer")
    cited: Any = answer.get("sources") or []
    sources: list[Json] = [s for s in cited if is_dict(s)]
    status = answer["status"]
    score: Json = {"shape": True, "kind": kind, "status": status}
    score["status_ok"] = status == ("unknown" if kind == "unknown" else "answered")
    _text_score(score, answer["answer"], gold)
    _source_score(score, sources, gold, fixtures)
    score["ok"] = all(score[k] is not False for k in _CHECKS)
    return score
