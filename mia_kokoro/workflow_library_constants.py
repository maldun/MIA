# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the library of workflows and context graphs (IF-203)."""

import inspect
from types import MappingProxyType
from typing import Final

KINDS: Final = ("skills", "workflows", "context_graphs", "transforms")
# IF-302 v14: the records of the snapshots; an internal kind of the library, not one of
# KINDS (the graph API offers only KINDS)
SNAPSHOTS: Final = "snapshots"
# IF-302 v13: one record per "<kind>/<id>", {"version", "reason"}; an item without a
# record reads as its newest version
POINTER: Final = "current_versions"
STATUSES: Final = ("draft", "tested", "trusted", "retired")
# the statuses a workflow reaches only with the parts of NEEDS (REQ-WFM-004)
PROMOTED: Final = ("tested", "trusted")
NEEDS: Final = ("specification", "benchmark")
# IF-302 v3 (A-15): the lifecycle of a workflow is one record of this table
WORKFLOW_META: Final = "workflow_meta"
TRANSFORM_META: Final = "transform_meta"
# the fields of a transform's meta record and their types (None: checked by the table,
# which knows the two lists of values)
TRANSFORM_FIELDS: Final = MappingProxyType(
    {
        "trust": None,
        "lifecycle": None,
        "reason": str,
        "evidence": str,
        "baseline_allowed": bool,
        "shipped": bool,
        "changed_by": str,
    }
)
# tokens of the view of a step whose node names no budget (the default of
# context_graph.render)
DEFAULT_STEP_BUDGET: Final = 800
NO_COST: Final = MappingProxyType({"seconds": 0.0, "calls": 0, "tokens": 0})
# the parts of a cost and of a budget (REQ-WFM-009)
COST_KEYS: Final = ("seconds", "calls", "tokens")

# the settings of a WorkflowLibrary that may be given by position, in their order
LIBRARY_POSITIONAL: Final = ("costs", "meta", "is_owner", "pins", "graphs")
# the parameters of WorkflowLibrary() as they were written out
LIBRARY_SIGNATURE: Final = inspect.Signature(
    [
        inspect.Parameter(name, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        for name in ("self", "storage")
    ]
    + [
        inspect.Parameter(name, inspect.Parameter.POSITIONAL_OR_KEYWORD, default=None)
        for name in LIBRARY_POSITIONAL
    ]
)
