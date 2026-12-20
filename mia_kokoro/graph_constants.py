# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the graph machinery: node kinds, the editor's profiles, tables.

One module for the graph_* modules of the core (the constants live apart from the code,
conventions section 12). Immutable where it can be: tuples, frozensets, mappings.
"""

from types import MappingProxyType
from typing import Any, Final

# --- graph_rules ---------------------------------------------------------------------

NODE_KINDS: Final = ("process", "data")

# --- graph_profiles ------------------------------------------------------------------

NO_PROFILE: Final = (
    "The editor has no description of this kind of graph."  # REQ-API-071
)
UNKNOWN_REASON: Final = "The program does not know this kind of graph."

_TOOL = {
    "name": "toolbox_id",
    "label": "tool (toolbox entry)",
    "input": "choice",
    "list": "toolbox",
    "required": True,
    "keep_unknown": True,
}
# REQ-API-070, TR-EDIT-001: the forms of prototype round 02, unchanged (round 05
# finding 1)
_WORKFLOW = {
    "editable": True,
    "node_types": [
        {
            "type": "data",
            "name": "data step",
            "start": {"type": "data"},
            "closed": True,
            "fields": [
                {"name": "value", "label": "value (JSON)", "input": "json"},
                {
                    "name": "parameters",
                    "label": "parameters (JSON object)",
                    "input": "json",
                    "object": True,
                },
            ],
        },
        {
            "type": "transform",
            "name": "processing step",
            "start": {"type": "transform", "toolbox_id": ""},
            "closed": True,
            "fields": [
                dict(
                    _TOOL,
                    filter={"controller": False},
                    message="A processing step needs a tool.",
                )
            ],
        },
        {
            "type": "master",
            "name": "loop-controlling step",
            "start": {
                "type": "master",
                "toolbox_id": "",
                "stop": {"max_repetitions": 1},
            },
            "closed": True,
            "fields": [
                dict(
                    _TOOL,
                    filter={"controller": True},
                    message="A loop-controlling step needs a tool.",
                ),
                {
                    "name": "stop.max_repetitions",
                    "label": "stop after repetitions",
                    "input": "number",
                    "above": 0,
                    "whole": True,
                },
                {
                    "name": "stop.max_seconds",
                    "label": "stop after seconds",
                    "input": "number",
                    "above": 0,
                },
                {
                    "name": "task",
                    "label": "task (JSON object)",
                    "input": "json",
                    "object": True,
                },
            ],
            "need_one_of": [
                {
                    "fields": ["stop.max_repetitions", "stop.max_seconds"],
                    "message": (
                        "A loop-controlling step needs a limit: repetitions or seconds."
                    ),
                }
            ],
        },
    ],
    "connection_fields": [
        {
            "name": "role",
            "label": "role",
            "input": "choice",
            "options": ["", "settings", "order", "code"],
        },
        {"name": "as", "label": "name", "input": "text"},
    ],
}
# REQ-API-067: the step types are the categories of the graph's own header; every step
# and connection needs a source note, a connection a relation of the header (labels and
# messages of prototype round 06)
_SOURCE = {
    "name": "source",
    "label": "source note (where this comes from)",
    "input": "text",
    "required": True,
    "message": "Every item needs a source note.",
}
_CONTEXT = {
    "editable": True,
    "types_from": "header",
    "node_types": [],
    "node_fields": [_SOURCE],
    "connection_fields": [
        {
            "name": "relation",
            "label": "relation",
            "input": "choice",
            "list": "relations",
            "required": True,
            "message": "A connection needs a relation.",
        },
        _SOURCE,
    ],
}
PROFILES: Final = MappingProxyType({"workflow": _WORKFLOW, "context": _CONTEXT})
# REQ-API-071, ASM-11: a new kind of the registry is safe before its profile exists
NOT_DESCRIBED: Final = MappingProxyType(
    {"editable": False, "reason": NO_PROFILE, "node_types": [], "connection_fields": []}
)

# --- graph_tables --------------------------------------------------------------------

TABLES: Final = MappingProxyType(
    {
        "workflows": MappingProxyType({"versioned": True, "deletable": False}),
        "context_graphs": MappingProxyType({"versioned": True, "deletable": False}),
    }
)

# IF-301 v2 (A-90, G-V2.STORE): the graphs as separate records (REQ-GTB-005 to
# REQ-GTB-020). A-98: context_nodes and context_edges hold the nodes and edges of
# context graphs, so the check of a workflow node never sees a category.
RECORD_TABLES: Final = (
    "graph_nodes",
    "graph_edges",
    "graphs",
    "skills",
    "context_nodes",
    "context_edges",
)
SCOPED: Final = ("graph_nodes", "graph_edges", "context_nodes", "context_edges")
EDGE_TABLES: Final = ("graph_edges", "context_edges")

# The field language (IF-301 v6, D-633): one description of a type of step, a field
# list. The schema follows from it, for the fixed list and for the categories of a
# context graph alike.
INPUTS: Final = ("text", "json", "number", "choice")

# The fixed list of workflow node types as field lists (REQ-GTB-009, REQ-GTB-011,
# IF-301 v6); a new type is an amendment of IF-301. (type ID, fields, need_one_of); the
# order of the fields keeps the order of `required` of v5, so a step lacking two fields
# names the same one.
TYPE_FIELDS: Final[
    tuple[tuple[str, list[dict[str, Any]], list[dict[str, Any]] | None], ...]
] = (
    (
        "data",
        [
            {"name": "value", "input": "json"},
            {"name": "parameters", "input": "json", "object": True},
        ],
        None,
    ),
    (
        "transform",
        # not empty since v6 (REQ-GTB-067)
        [{"name": "toolbox_id", "input": "text", "required": True}],
        None,
    ),
    (
        "master",
        [
            {"name": "toolbox_id", "input": "text", "required": True},
            {
                "name": "stop.max_repetitions",
                "input": "number",
                "whole": True,
                "above": 0,
            },
            {"name": "stop.max_seconds", "input": "number", "above": 0},
            {"name": "task", "input": "json", "object": True},
        ],
        [{"fields": ["stop.max_repetitions", "stop.max_seconds"]}],
    ),
)

MAX_DEPTH: Final = 200  # levels of a record, the record itself is level 1 (REQ-GTB-027)
# values of a record, a value reached by two paths counted twice (REQ-GTB-028)
MAX_VALUES: Final = 100000
# bound: a caller with ever new schemas must not grow the cache without end (F-03)
MAX_VALIDATORS: Final = 128

# --- graph_rule_set ------------------------------------------------------------------

TEXTS: Final = MappingProxyType(
    {
        "step_identity": "a step has an empty name or a name used twice",
        "step_kind": "a step is not a data, processing or loop-controlling step",
        "connection_endpoints": (
            "a connection leads to or from a step that does not exist"
        ),
        "duplicate_connection": "the same connection is there twice",
        "adjacency": "a connection joins two data steps or two steps that are not data",
        "single_writer": "a piece of data is written by more than one step",
        "stop_limit": (
            "a session setting is wrong: a data step holds a stop or session setting, "
            "a step has more than one settings connection, "
            "or a loop-controlling step has no valid stop limit"
        ),
        "cycle": "the steps run in a circle",
        "header": "the graph's categories or relations are not well formed",
        "category": (
            "a step's category is not one of the graph's categories, "
            "or its fields do not match the category"
        ),
        "budget": "the graph's budget is not a positive number",
        "source_note": "a step or connection has no source note",
        "relation": (
            "a connection's relation is not one of the graph's relations, "
            "or it joins categories the relation does not allow"
        ),
        "unknown_kind": "the program does not know this kind of graph",
        "kind_cannot_run": "a graph of this kind cannot run",
        "unsupplied_input": (
            "an input of the step has no writer, no start value in the graph "
            "and no value given with the run"
        ),
    }
)
STEP_TYPES: Final = ("data", "transform", "master")

# --- graph_model ---------------------------------------------------------------------

TABLE: Final = (
    "workflow_graphs"  # the table of the fake; the real Storage keeps records
)
HEADER: Final = ("context_graph_id", "testbench_id", "description")
# a context graph's header also keeps its categories, relations and budget, each only
# when given (REQ-WFM-169, REQ-WFM-170, ASM-15)
CONTEXT_HEADER: Final = ("categories", "relations", "budget")
# the kind selects the tables (REQ-WFM-152)
MEMBER_TABLES: Final = MappingProxyType(
    {
        "workflow": ("graph_nodes", "graph_edges"),
        "context": ("context_nodes", "context_edges"),
    }
)
