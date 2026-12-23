# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the evaluation numbers: the statuses, the keys of the scores."""

from typing import Final

# the statuses of a record, and the decisions a verifier makes
OPEN: Final = "open"
PASS: Final = "pass"
FAIL: Final = "fail"
ABSTAIN: Final = "abstain"
# what a verifier calls its doubts, all of them `open`
DOUBTS: Final = ("inconclusive", "none")
ABSTAIN_STATUSES: Final = ("open", "inconclusive", "not_applicable", "none")
ERROR_PREFIX: Final = "error"

# the z of the 95 percent interval of Wilson, and the 4 of its spread
WILSON_Z: Final = 1.96
WILSON_FOURTH: Final = 4
# the tag of a record that has none
NO_TAG: Final = "(none)"

# the cells of the confusion of decisions against truth, in the order they are shown
CONFUSION_CELLS: Final = (
    "tp",
    "fp",
    "tn",
    "fn",
    "abstain_true",
    "abstain_false",
)
# the problems an extraction score counts, in the order they are shown
EXTRACTION_PROBLEMS: Final = (
    "missed",
    "wrong_data",
    "wrong_type",
    "spurious",
    "duplicates",
    "unanchored",
    "invalid",
)
# the properties of a plan score that are rated where they apply
PLAN_PROPERTIES: Final = (
    "n_ok",
    "coverage_ok",
    "drift_ok",
    "redundancy_ok",
    "verbatim_ok",
    "structure_ok",
    "dependent_ok",
    "ops_ok",
    "calculation_ok",
)
# the kinds of a research question
KIND_ANSWER: Final = "answer"
KIND_UNKNOWN: Final = "unknown"
