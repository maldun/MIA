# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The objects of the node records of a workflow and of a context graph (REQ-GTB-009).

The type ID of a record alone decides its class (graph_schema_constants.CLASSES), so a
new type is a new class here and a new schema in graph_constants.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class DataNode:
    """A data step: a value and parameters."""

    id: str
    value: object = None
    parameters: dict[str, Any] = field(default_factory=dict[str, Any])


@dataclass
class TransformNode:
    """A processing step: the toolbox entry it runs."""

    id: str
    toolbox_id: str = ""


@dataclass
class MasterNode:
    """A loop-controlling step: a toolbox entry, a stop rule and a task."""

    id: str
    toolbox_id: str = ""
    stop: dict[str, Any] = field(default_factory=dict[str, Any])
    task: object = None


@dataclass
class ContextNode:
    """A node of a context graph: its category (type) and the rest of its JSON field."""

    id: str
    type: str
    fields: dict[str, Any] = field(default_factory=dict[str, Any])
