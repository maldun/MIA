# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of core.py."""

from typing import Final

# the decimals of the duration of a converted run, in its result and its run_end event
SECONDS_DIGITS: Final = 3

# Core(): the options that may be given by position, in their order
CORE_POSITIONAL: Final = (
    "model",
    "tools",
    "functions",
    "rng",
    "sandbox",
    "broker_factory",
    "environment",
    "store",
    "store_texts",
    "tool_calls",
    "door_tools",
    "run_events",
    "conversion_dir",
    "graph_store",
    "registry",
)
