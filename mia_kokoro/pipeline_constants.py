# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the pipeline runner: the kinds of nodes, the limits, the texts."""

import operator
import re
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Any, Final

KINDS: Final = ("model", "tool", "code", "script", "map", "branch", "loop", "ask_user")
MAX_LOOP: Final = 20  # a loop may repeat 1 to this many times
MAX_PLAIN: Final = 160  # the status line shows what happens, not whole documents
ON_ERROR: Final = ("fail", "skip", "default")
# the errors of IF-402 after which the door has counted nothing
NOT_COUNTED: Final = ("unknown_tool", "bad_arguments", "budget")
OPS: Final = (
    "==",
    "!=",
    "<",
    "<=",
    ">",
    ">=",
    "in",
    "not_in",
    "empty",
    "not_empty",
    "true",
    "false",
)
# the event types of IF-401 (contracts/IF-401-run-events.md); the other events of a run
# stay in the run log only
IF401_TYPES: Final = (
    "run_start",
    "run_end",
    "model_call",
    "tool_call",
    "check_run",
    "query_issued",
    "source_found",
    "passage_extracted",
    "claim_made",
    "claim_verified",
    "stop_decision",
    "budget_spent",
    "router_decision",
    "error",
)
DEFAULT_LINES: Final = MappingProxyType(
    {
        "model": ("Thinking…",),
        "tool": ("Working on it…",),
        "code": ("Calculating…",),
        "map": ("One by one…",),
        "ask_user": ("Over to you…",),
    }
)
INTERNET_TOOLS: Final = (
    "web_search",
    "fetch_page",
    "fetch_passages",
    "scholar_search",
    "source_record",
)

# what `lookup` gives for a path that is not in the context
MISSING: Final = object()

# conditions: the operators that compare, those that look at one value
COMPARISONS: Final[Mapping[str, Callable[[Any, Any], bool]]] = MappingProxyType(
    {
        "==": operator.eq,
        "!=": operator.ne,
        "<": operator.lt,
        "<=": operator.le,
        ">": operator.gt,
        ">=": operator.ge,
        "in": lambda value, other: value in other,
        "not_in": lambda value, other: value not in other,
    }
)
SINGLE_TESTS: Final[Mapping[str, Callable[[Any], bool]]] = MappingProxyType(
    {
        "empty": lambda value: value in (None, "", [], {}),
        "not_empty": lambda value: value not in (None, "", [], {}),
        "true": bool,
        "false": lambda value: not value,
    }
)

NODE_ID: Final = re.compile(r"[A-Za-z][\w\-]{0,39}")
TEMPLATE_VARIABLE: Final = re.compile(r"\{\{\s*([A-Za-z_][\w.\-]*)\s*\}\}")
FENCED_JSON: Final = re.compile(r"\s*```(?:json)?\s*\n(.*?)```\s*$", re.DOTALL)

# the keys of a script node that go to the sandbox
OPERATION_KEYS: Final = ("kind", "origin", "tainted", "stakes")
LIMIT_KEYS: Final = ("timeout", "memory_mb", "cpu_seconds", "max_output")

DEFAULT_SECONDS: Final = 600  # the budget of a skill that names none
DEFAULT_STEPS: Final = 50
SCRIPT_TIMEOUT: Final = 60  # seconds a script may run if its node says nothing
DEFAULT_MAX_INPUT_TOKENS: Final = 4096  # half of the context window (REQ-RUN-005)
CHARS_PER_TOKEN: Final = 4  # a model that reports no count is estimated at this
BRIEF_CHARS: Final = 200  # the run log keeps this much of the output of a step
QUESTION_CHARS: Final = 500  # the question at the root of the context graph (13c)
STOP_DETAIL_CHARS: Final = 200
MARKER_CHARS: Final = 100  # the condition of a branch in its router_decision event
PROBLEMS_SHOWN: Final = 3  # the problems of a reply in the error that ends the node
PROBLEMS_TOLD: Final = 5  # ... and in the request to answer again
RUN_ID_BYTES: Final = 6  # random bytes of the id of a run without a run log
SECONDS_DIGITS: Final = 3

STOP_REASONS: Final = MappingProxyType(
    {"done": "sufficient", "stopped": "user", "budget": "budget", "error": "error"}
)

# Runner(): the options that may be given by position, in their order
RUNNER_POSITIONAL: Final = (
    "rng",
    "clock",
    "sandbox",
    "broker_factory",
    "environment",
    "strict_events",
    "store",
    "store_texts",
    "max_input_tokens",
    "tool_calls",
    "door_tools",
    "run_events",
)

# Runner.run: the options that may be given by position, in their order
RUN_POSITIONAL: Final = (
    "on_event",
    "should_stop",
    "ask",
    "functions",
    "tools",
    "task",
    "started_by",
    "user",
)
