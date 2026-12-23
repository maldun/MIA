# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the common operations."""

from collections.abc import Callable
from typing import Any, Final

from .json_types import OpenTable

# functions the app builds from its wiring (core.py, web_app.py); read_context: the
# store is the app's (context_builder.build_read_context, G-V4.BUILDER T-05)
APP_BUILT: Final = (
    "citation_check",
    "web_confirm",
    "script_check",
    "script_check_web",
    "hard_checks_offline",
    "hard_checks_web",
    "read_context",
)
# schema problems named in the NodeError, and told to the model for its repair
SHOWN_PROBLEMS: Final = 3
TOLD_PROBLEMS: Final = 5

# {name: function} of every shipped code node; common_operations.py adds them
FUNCTIONS: Final = OpenTable[Callable[..., Any]]()
