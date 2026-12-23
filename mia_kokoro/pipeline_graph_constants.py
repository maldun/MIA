# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the pipeline-to-graph converter: node kinds, ID prefixes, texts."""

from typing import Final

CONSTRUCTS: Final = ("branch", "map", "loop")  # the kinds that are one control node
PICK: Final = "code.pick_field"  # the transform that picks a field of a value
INPUT: Final = "input"
LOOPING: Final = ("map", "loop")  # the constructs that make a master node

STEP_PREFIX: Final = "step."
SETTINGS_PREFIX: Final = "settings."
VARIABLE_PREFIX: Final = "var."
INPUT_PREFIX: Final = "input."
LITERAL_PREFIX: Final = "literal."
PICK_PREFIX: Final = "pick."
CONTROL_PREFIX: Final = "control."
DESCRIPTOR_MODEL: Final = "descriptor.model"
DESCRIPTOR_TOOL_PREFIX: Final = "descriptor.tool."

REASON_MISSING_NODE: Final = "the library node {use} is not available"
REASON_NO_PLACE: Final = "node kind {kind} has no place in a graph"
REASON_TWICE: Final = "the node ID is used twice"
REASON_UNKNOWN_VARIABLE: Final = "the variable {name} is not known at this step"
REASON_NO_RESULT: Final = "the result variable {name} is never written"
REASON_STEP_TWICE: Final = (
    "a step ID is used twice after the names of the picks are made"
)
REASON_NODE_TWICE: Final = "a node ID is used twice: {ids}"
NOTE_UNBOUNDED_MAP: Final = (
    "the map {id} has no bound of its own: stopped by max_seconds only"
)
