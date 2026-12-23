# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the evaluation harness: kinds of suite, limits, addresses, texts."""

import inspect
from types import MappingProxyType
from typing import Final

from .research_score import FILLER as RESEARCH_FILLER

# the field that holds the input of a case, per kind of target of the core
INPUT_KEY: Final = MappingProxyType(
    {
        "workflow": "input",
        "checks": "claim",
        "pipeline": "input",
        "extraction": "input",
        "research": "input",
        "plan": "input",
    }
)
# the fields a case may have
CASE_KEYS: Final = frozenset(
    {"id", "tags", "claim", "input", "truth", "expect", "note", "gold"}
)
# the verifier statuses
STATUSES: Final = ("pass", "fail", "open", "not_applicable")
# "equal": an equivalence suite (G-V4.BUILDER, EV-builder_equiv) compares two paths, no
# verifier status; its test runs the comparison itself
EXPECTATIONS: Final = (*STATUSES, "equal")
# a longer output of a case is clipped in the record
MAX_OUTPUT_CHARS: Final = 3000
# the profiles of the app; any other model setting is the name of a model
MODEL_PROFILES: Final = ("light", "full", "current")
# the decimals of the seconds of a record
SECONDS_DIGITS: Final = 3
# the fields of a pin that go into the header of a run (REQ-EVAL-001)
PIN_KEYS: Final = ("id", "name", "digest", "seed", "temperature", "num_ctx")

# --- the recorded web ---
# the address the fixture session takes for the search backend
SEARXNG_FIXTURE_URL: Final = "http://localhost:8590"
# the filler of the long pages of a fixture, as the research score uses it
FILLER: Final = RESEARCH_FILLER
# the address the resolver of the fixture tools gives every host
FIXTURE_HOST_ADDRESS: Final = "93.184.216.34"
# the content type of a fixture response
HTML_TYPE: Final = "text/html; charset=utf-8"
# the status of a fixture response that says none
HTTP_OK: Final = 200
# the bytes of a part of a fixture response
CHUNK_BYTES: Final = 65536
# the characters of a snippet of the keyword search
SNIPPET_CHARS: Final = 160
# how many results the keyword search gives
KEYWORD_RESULTS: Final = 5
# --- judges and reports ---
# OPEN-7: Cohen's kappa against the users' ratings that a judge needs before its
# verdicts count (to be optimised later)
JUDGE_KAPPA_MIN: Final = 0.6
# how many wrong cases a part of the report lists
WORST_CASES: Final = 8
# the characters of the anchor of a missed claim in the report
ANCHOR_CHARS: Final = 40
# how many differing cases the refusal of a comparison names
NAMED_CASES: Final = 10
# how many cases of one side a comparison lists
LISTED_CASES: Final = 15
# below this p value the difference of two runs is more than chance
SIGNIFICANCE: Final = 0.05
# a share as percent
PERCENT: Final = 100

# --- the signature of Harness.run, which takes its arguments as they are bound -----
_RUN_DEFAULTS: Final = (
    ("variant", None),
    ("repeats", 1),
    ("tags", None),
    ("only", None),
    ("limit", None),
    ("progress", None),
    ("pin", None),
    ("include_retired", False),
)
_BY_NAME: Final = inspect.Parameter.POSITIONAL_OR_KEYWORD
RUN_SIGNATURE: Final = inspect.Signature(
    [
        inspect.Parameter("self", _BY_NAME),
        inspect.Parameter("suite", _BY_NAME),
        *[
            inspect.Parameter(name, _BY_NAME, default=default)
            for name, default in _RUN_DEFAULTS
        ],
    ]
)
