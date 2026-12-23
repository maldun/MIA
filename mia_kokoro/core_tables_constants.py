# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the core record tables (IF-302): tables, fields, words.

Required fields are those a document must have; every other field is kept as given.
"""

from types import MappingProxyType
from typing import Final

SKILL_RUNS: Final = "skill_runs"  # the only core table whose records may be deleted
TABLE_NAMES: Final = (
    "runs",
    "source_trust",
    "workflow_meta",
    "reports",
    SKILL_RUNS,
    "transform_meta",
    "transforms",
    "current_versions",
    "snapshots",
    "arrangements",
    "graph_changes",
)
TABLES: Final = MappingProxyType(
    {
        name: MappingProxyType({"versioned": True, "deletable": name == SKILL_RUNS})
        for name in TABLE_NAMES
    }
)
REQUIRED: Final = MappingProxyType(
    {
        SKILL_RUNS: ("run", "skill", "skill_version", "account", "started", "state"),
        "reports": (
            "task",
            "skill",
            "skill_version",
            "question",
            "account",
            "model_pin",
            "report",
        ),
        "workflow_meta": ("status",),
        "transform_meta": ("trust", "lifecycle"),
        "transforms": ("id", "version"),
        "current_versions": ("version",),
        "snapshots": ("name", "time", "author", "items", "pins"),
        "arrangements": ("graph", "positions"),
        "graph_changes": ("graph", "version", "from_version", "kind", "entries"),
        "runs": ("workflow", "workflow_version", "model_pin", "benchmark_version"),
    }
)

# IF-302 v3 (REQ-WFM-002): the lifecycle of a workflow; its specification and
# benchmark are free
WORKFLOW_STATUS: Final = ("draft", "tested", "trusted", "retired")
# IF-302 v10 (A-110, REQ-RTB-008): trust and lifecycle of a transform; reason,
# evidence, baseline_allowed, shipped and changed_by are free
TRANSFORM_TRUST: Final = ("untrusted", "trusted")
TRANSFORM_LIFECYCLE: Final = ("draft", "tested", "retired")
# IF-302 v15 (A-172, REQ-RTB-011): `before_the_record` is only an answer of the
# changes route, never stored; v16 (A-241): `migrate`
CHANGE_KINDS: Final = ("editor", "derived", "restore", "migrate")
MIGRATE: Final = "migrate"  # the change kind of a moved graph version
# IF-302 v16 (A-241, REQ-RTB-040): the old tables a moved graph version comes from
MIGRATE_SOURCES: Final = ("workflows", "context_graphs")

# a place of a step in an arrangement: an integer on each of the two axes
PLACE_AXES: Final = frozenset({"x", "y"})
FIRST_VERSION: Final = 1  # a version number counts from here; the first change has no
# version before it (v16: the first moved version starts from 0)
NO_VERSION: Final = 0
MAPPING_REQUIRED: Final = "a document must be a mapping"  # the text of the refusal
