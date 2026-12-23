# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The code part of the verification gate verify.number_gate@1.

(specs/number-gate: REQ-GATE-001 to REQ-GATE-006, IF-003). The gate is a library
pipeline; the decisions that must not depend on a model are made here, in plain
functions:

  gate_prepare(given)        the route of a claim and the evidence cut to
                             EVIDENCE_LIMIT characters: "abstain" (a number and no
                             evidence: REQ-GATE-006), "single" (no number: as the
                             current release, REQ-GATE-004, or style single) or
                             "cops" (the default for a claim with a number)
  run_number_check(c, e)     checks.number_check, logged as a check_run event whenever
                             it runs (REQ-GATE-001; not applicable: skipped, D-153)
  gate_evidence(plan, check) the evidence the judgement steps see: the line of the
                             check result first, then the evidence (REQ-GATE-002,
                             -003); used by verify.number_gate@1 and by the style
                             single; gate_check_line gives the line alone, for the
                             prompts of verify.number_gate@2 that keep it outside the
                             evidence
  gate_record(...)           the result record of IF-003 from the tally of the
                             judgement style
  gate_abstain(plan)         the same record when nobody was asked
  limits_of(...)             the limits of a result, made by code (REQ-WFM-023, NFR-4):
                             a list of {code, text}; gate_record_limits and
                             gate_abstain_limits are the records of
                             verify.number_gate@5, which carry them (the older
                             versions keep their record)
"""

import re
import time
from typing import Any

from . import checks
from . import events as ev
from .json_types import Json
from .number_gate_constants import (
    ABSTAIN_DETAIL,
    ABSTAIN_REASON,
    CALLS,
    CONFIDENCE_BASIS,
    DEFAULT_STYLE,
    EVENT_RESULT,
    EVIDENCE_LIMIT,
    EVIDENCE_WITH_LINE,
    FUNCTIONS,
    LIMIT_CUT,
    LIMIT_INCONCLUSIVE,
    LIMIT_JUDGED_BY,
    LIMIT_NO_EVIDENCE,
    LIMIT_NO_NUMBER,
    LIMIT_NOT_CALIBRATED,
    LIMIT_UNCHECKED,
    LINE_CONTRADICTION,
    LINE_NOT_RUN,
    LINE_NUMBER_CHECK,
    RESULT_SKIPPED,
    ROUTE_ABSTAIN,
    ROUTE_SINGLE,
    SECONDS_DIGITS,
    STYLES,
    TARGET_CHARS,
)


def defang(evidence: str) -> str:
    """Keep the evidence from closing its own block.

    The prompts of verify.number_gate@2 quote the evidence between <<<EVIDENCE and
    EVIDENCE>>>; the evidence must not be able to close that block itself (THR-001).
    """
    return evidence.replace("<<<", "<<").replace(">>>", ">>")


def _route(numbered: bool, evidence: str, style: str) -> str:
    if not numbered:
        return ROUTE_SINGLE
    return ROUTE_ABSTAIN if not evidence.strip() else style


def gate_prepare(given: Any) -> Json:
    """The route of a claim and the evidence cut for the judges.

    given: the input of the run {claim, evidence, style (optional)}
    """
    claim = str(given.get("claim", ""))
    evidence = str(given.get("evidence") or "")
    style = given.get("style") or DEFAULT_STYLE
    if style not in STYLES:
        raise ValueError(f"style must be one of {', '.join(STYLES)}, not {style!r}")
    numbered = bool(re.search(r"\d", claim))
    shown = defang(evidence)
    return {
        "route": _route(numbered, evidence, style),
        "numbered": numbered,
        "evidence": shown[:EVIDENCE_LIMIT],
        "cut": len(shown) > EVIDENCE_LIMIT,
        "started": time.monotonic(),
    }


def run_number_check(claim: Any, evidence: Any) -> Json:
    """Run the number check and log it.

    Every check that ran is logged, also one that found nothing to compare (result
    skipped, detail not_applicable: D-153), so the run log shows the code check before
    the first model call of each claim.
    """
    outcome: Json = checks.number_check(claim, evidence)
    if outcome["status"] == checks.NOT_APPLICABLE:
        result = RESULT_SKIPPED
    else:
        result = EVENT_RESULT[outcome["status"]]
    # the slice cuts the pair, not the text: the detail is kept whole, as it always was
    detail = f"{outcome['status']}: {outcome['detail']}"
    ev.emit(
        "check_run",
        {
            "name": "number_check",
            "target": str(claim)[:TARGET_CHARS],
            "result": result,
            "detail": detail,
        },
    )
    return outcome


def check_line(check: Json) -> str:
    """The line of a check result for the judge; none when the check did not apply."""
    if check["status"] == checks.NOT_APPLICABLE:
        return ""
    line = LINE_NUMBER_CHECK.format(status=check["status"], detail=check["detail"])
    if check["status"] == checks.FAIL:
        line += LINE_CONTRADICTION
    return line


def gate_check_line(check: Json) -> str:
    """The line of the check result as a value of its own, outside the evidence block.

    (verify.number_gate@2)
    """
    return check_line(check) or LINE_NOT_RUN


def gate_evidence(plan: Json, check: Json) -> str:
    """The evidence the judges see: the line of the check first, then the evidence."""
    line = check_line(check)
    if not line:
        return plan["evidence"]
    return EVIDENCE_WITH_LINE.format(line=line, evidence=plan["evidence"])


def _record(plan: Json, tally: Json, check_status: str) -> Json:
    return dict(
        tally,
        calls=CALLS[plan["route"]],
        seconds=round(time.monotonic() - plan["started"], SECONDS_DIGITS),
        facts=[],
        number_check=check_status,
    )


def gate_record(plan: Json, check: Json, verdict: Json) -> Json:
    """The result record of IF-003 from the tally of the judgement style."""
    return _record(plan, verdict, check["status"])


def gate_abstain(plan: Json) -> Json:
    """The result record when nobody was asked."""
    tally = {
        "status": "inconclusive",
        "verdict": "unclear",
        "agreement": 0.0,
        "counts": {"supported": 0, "refuted": 0, "unclear": 0},
        "reasons": [ABSTAIN_REASON],
        "detail": ABSTAIN_DETAIL,
    }
    return _record(plan, tally, checks.NOT_APPLICABLE)


def _limit(code: str, text: str) -> Json:
    return {"code": code, "text": text}


def limits_of(plan: Json, check_status: str, tally: Json) -> list[Json]:
    """What a reader must know about a result (REQ-WFM-023).

    Only what code can see here: the evidence came with the claim and was not checked
    against a source, how much of it was used, whether the number check could compare,
    and what stands behind the verdict. Sources, fetch failures and dates belong to the
    pipelines that retrieve sources.
    """
    if plan["route"] == ROUTE_ABSTAIN:
        return [_limit("no_evidence", LIMIT_NO_EVIDENCE)]
    limits = [_limit("evidence_unchecked", LIMIT_UNCHECKED)]
    if plan.get("cut"):
        limits.append(_limit("evidence_cut", LIMIT_CUT.format(limit=EVIDENCE_LIMIT)))
    if not plan["numbered"]:
        limits.append(_limit("no_number_check", LIMIT_NO_NUMBER))
    elif check_status == checks.INCONCLUSIVE:
        limits.append(_limit("number_check_inconclusive", LIMIT_INCONCLUSIVE))
    basis = CONFIDENCE_BASIS[plan["route"]]
    limits.append(_limit("confidence_basis", basis + LIMIT_NOT_CALIBRATED))
    limits.append(_limit("judged_by", LIMIT_JUDGED_BY.format(route=plan["route"])))
    return limits


def gate_record_limits(plan: Json, check: Json, verdict: Json) -> Json:
    """The record of verify.number_gate@5: the result record with its limits."""
    record = _record(plan, verdict, check["status"])
    return dict(record, limits=limits_of(plan, check["status"], verdict))


def gate_abstain_limits(plan: Json) -> Json:
    """The abstaining record of verify.number_gate@5, with its limits."""
    record = gate_abstain(plan)
    return dict(record, limits=limits_of(plan, checks.NOT_APPLICABLE, record))


FUNCTIONS.update(
    {
        "gate_prepare": gate_prepare,
        "run_number_check": run_number_check,
        "gate_check_line": gate_check_line,
        "gate_evidence": gate_evidence,
        "gate_record": gate_record,
        "gate_abstain": gate_abstain,
        "gate_record_limits": gate_record_limits,
        "gate_abstain_limits": gate_abstain_limits,
    }
)
