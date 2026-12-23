# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Verification styles (ui/REQUIREMENTS_CORE.md 12.1): the code part.

The styles themselves are pipelines of the library (verify.single, verify.consistency,
verify.jury, verify.cops, verify.trial) built from a few model views (what each voice
says) and the functions here (what is decided by counting, never by a model):

  tally(verdicts)   votes of {"verdict": "supported" | "refuted" | "unclear", "reason",
                    "confidence"} (one object or a list) -> the result in the
                    vocabulary of the hard checks: {"status": "pass" | "fail" |
                    "inconclusive", "verdict", "agreement", "counts", "reasons",
                    "detail"}. Rules: the majority of the votes that take a side wins;
                    a tie, no vote that takes a side, or fewer than half of all votes
                    for the winner is "unclear" (inconclusive): a split jury is not a
                    verdict. "agreement" is the share of all votes for the winner.
  sequence(n)       [0, 1, ..., n-1] (to ask the same question several times in a map
                    node)
  experts(experts)  the experts of a jury: the given list, or the default panel (voices
                    that look at the claim from different sides)
"""

from typing import Any

from .json_types import Json, is_dict, is_sequence
from .verification_constants import (
    AGREEMENT_DIGITS,
    DEFAULT_EXPERTS,
    DETAIL_NO_VOTES,
    FUNCTIONS,
    HALF,
    MAX_SEQUENCE,
    SIDES,
    SPLIT_LEADERS,
    STATUS,
    UNCLEAR,
    VERDICTS,
)


def _as_list(votes: Any) -> list[Any]:
    if is_dict(votes):
        return [votes]
    return list(votes) if is_sequence(votes) else []


def _normalised(vote: Any) -> Json:
    """The vote with a known word; a vote that is no object says nothing."""
    if not is_dict(vote):
        return {"verdict": UNCLEAR, "reason": "", "confidence": None}
    word = str(vote.get("verdict", "")).strip().lower()
    return {
        "verdict": word if word in VERDICTS else UNCLEAR,
        "reason": str(vote.get("reason", "")),
        "confidence": vote.get("confidence"),
    }


def _winner(counts: Json, total: int) -> tuple[str, int]:
    """The verdict of the counts and how many sides lead (a tie has two)."""
    sides = {name: counts[name] for name in SIDES}
    best = max(sides.values())
    leaders = [name for name, n in sides.items() if n == best and n > 0]
    if total and len(leaders) == 1 and best * HALF >= total:
        return leaders[0], len(leaders)
    return UNCLEAR, len(leaders)


def _detail(verdict: str, counts: Json, total: int, leaders: int) -> str:
    if not total:
        return DETAIL_NO_VOTES
    shown = (
        f"{counts['supported']} supported, {counts['refuted']} refuted,"
        f" {counts['unclear']} unclear"
    )
    if verdict != UNCLEAR:
        return f"{counts[verdict]} of {total} votes {verdict}"
    if leaders == SPLIT_LEADERS:
        return f"the votes are split ({shown}): no verdict"
    return f"no side has the majority ({shown})"


def tally(verdicts: Any) -> Json:
    """Count the votes (one object or a list) into a result of the hard checks."""
    votes = [_normalised(vote) for vote in _as_list(verdicts)]
    counts = {name: sum(1 for v in votes if v["verdict"] == name) for name in VERDICTS}
    total = len(votes)
    verdict, leaders = _winner(counts, total)
    agreement = round(counts[verdict] / total, AGREEMENT_DIGITS) if total else 0.0
    return {
        "status": STATUS[verdict],
        "verdict": verdict,
        "agreement": agreement,
        "counts": counts,
        "reasons": [v["reason"] for v in votes if v["reason"]],
        "detail": _detail(verdict, counts, total, leaders),
    }


def sequence(n: Any) -> list[int]:
    """The numbers 0 to n-1, at most MAX_SEQUENCE of them; none for a bad n."""
    try:
        count = int(n)
    except (TypeError, ValueError):
        count = 0
    return list(range(max(0, min(count, MAX_SEQUENCE))))


def experts(experts: Any = None) -> list[Json]:
    """The experts that have a context, or a copy of the default panel."""
    given = [
        e
        for e in (experts if is_sequence(experts) else [])
        if is_dict(e) and e.get("context")
    ]
    return [dict(e) for e in (given or DEFAULT_EXPERTS)]


FUNCTIONS.update({"tally": tally, "sequence": sequence, "experts": experts})
