# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the code part of the number gate: limits, routes, texts."""

from collections.abc import Callable
from types import MappingProxyType
from typing import Any, Final

from .json_types import OpenTable

# the evidence the judgement steps see is cut to this many characters
EVIDENCE_LIMIT: Final = 4000
# the judgement styles of a claim that has a number
STYLES: Final = ("cops", "single")
DEFAULT_STYLE: Final = "cops"
# the routes of a claim
ROUTE_ABSTAIN: Final = "abstain"
ROUTE_SINGLE: Final = "single"
# the vocabulary of the check_run event for the status of a check
EVENT_RESULT: Final = MappingProxyType(
    {"pass": "pass", "fail": "fail", "inconclusive": "skipped"}
)
RESULT_SKIPPED: Final = "skipped"
# the model calls each route makes
CALLS: Final = MappingProxyType({"abstain": 0, "single": 1, "cops": 3})
# the width of the target and the detail of a check_run event
TARGET_CHARS: Final = 380
# the digits of the seconds of a record
SECONDS_DIGITS: Final = 3

LINE_NUMBER_CHECK: Final = "Number check: {status} - {detail}"
LINE_CONTRADICTION: Final = (
    ". Code found a contradiction between the claim and the evidence."
)
LINE_NOT_RUN: Final = "not run (the claim has no number to compare)"
EVIDENCE_WITH_LINE: Final = "{line}\n\n---\n{evidence}"

ABSTAIN_REASON: Final = "a claim with a number and no evidence is not decided"
ABSTAIN_DETAIL: Final = "no evidence: the gate does not guess"

LIMIT_NO_EVIDENCE: Final = "no evidence given: no verdict"
LIMIT_UNCHECKED: Final = (
    "the evidence was given with the claim; it was not checked against a source"
)
LIMIT_CUT: Final = "the evidence was cut to {limit} characters"
LIMIT_NO_NUMBER: Final = "no number check: the claim has no number"
LIMIT_INCONCLUSIVE: Final = (
    "the number check could not compare the numbers of the claim with the evidence"
)
LIMIT_NOT_CALIBRATED: Final = "; it is not calibrated"
LIMIT_JUDGED_BY: Final = "judged by the {route} style on one model"
# what stands behind the verdict of each route: the tally holds one vote in both
# styles (the judge's ruling, or the single voice), so an "agreement" of 1.0 would
# suggest a confidence that nothing backs
CONFIDENCE_BASIS: Final = MappingProxyType(
    {
        "cops": (
            "the verdict is the ruling of one judge after the arguments for and"
            " against; no vote count stands behind it"
        ),
        "single": (
            "the verdict is the answer of one model voice; no vote count stands"
            " behind it"
        ),
    }
)

# the steps of the number gate; number_gate.py adds them
FUNCTIONS: Final = OpenTable[Callable[..., Any]]()
