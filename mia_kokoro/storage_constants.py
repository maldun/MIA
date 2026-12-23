# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the Storage layer: the limits of a document, the words."""

from typing import Final

# levels of a document for every table, the document itself is level 1 (REQ-SLY-013)
MAX_DEPTH: Final = 200
# values of a document or record, every path to a value counted (REQ-SLY-015,
# REQ-GTB-028)
MAX_VALUES: Final = 100000

# the time of a version, UTC
TIME_FORMAT: Final = "%Y-%m-%dT%H:%M:%SZ"

# the rule of a StorageError("invalid") for a document the backends cannot keep alike
SCHEMA_RULE: Final = "schema"
# its details
NUL_CHARACTER: Final = "a NUL character"
NOT_FINITE: Final = "a number that is not finite"
CYCLIC: Final = "cyclic"
TOO_DEEP: Final = "nested too deep"
TOO_LARGE: Final = "too large"

# the records of the graphs name what is stored: an edge its two ends, a header its
# members (REQ-GTB-019, REQ-GTB-020)
EDGE_TABLES: Final = ("graph_edges", "context_edges")
HEADER_TABLE: Final = "graphs"
CONTEXT_EDGES: Final = "context_edges"
CONTEXT_KIND: Final = "context"
# what a record names, by the key of the checks (REQ-GTB-025, REQ-GTB-026): the keys
# and the tables the checks look in, for a context graph and for a workflow
CONTEXT_NAMES: Final = ("context_nodes", "context_edges")
CONTEXT_TABLES: Final = ("context_nodes", "context_edges")
WORKFLOW_NAMES: Final = ("nodes", "edges")
WORKFLOW_TABLES: Final = ("graph_nodes", "graph_edges")
