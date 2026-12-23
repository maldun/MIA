# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of converted_run.py."""

from typing import Final

# the time budget of a conversion when the skill names none (D-253)
DEFAULT_BUDGET_SECONDS: Final = 300
# the hex digits of the id of a run that was given none
RUN_ID_HEX_CHARS: Final = 8

# run_converted: the options that may be given by position, in their order
CONVERT_POSITIONAL: Final = (
    "model",
    "tools",
    "skills_dir",
    "library_dir",
    "runs_dir",
    "skill_changes",
    "functions",
    "sandbox",
    "broker_factory",
    "tool_calls",
    "door_tools",
    "should_stop",
    "run_id",
    "graph",
)
