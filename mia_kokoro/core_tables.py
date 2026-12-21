# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The core record tables (IF-302, the part every agent needs).

The lifecycle of workflows, transforms and their trust, snapshots, the arrangement
and the change record of graphs, runs, reports, source trust and the run records of
skills. Split out of record_tables (G-V4.KOKORO prototype, finding 3): the Storage
layer knows these and the graph tables and nothing of any agent; an agent's own
tables come through the TableSets of storage. record_tables.py keeps MIA's tables
and the union view that every existing caller has.

The constants are in core_tables_constants and stay reachable here.
"""

from collections.abc import Callable, Iterable
from types import MappingProxyType
from typing import Any, Final, cast

from .core_tables_constants import (
    CHANGE_KINDS,
    FIRST_VERSION,
    MAPPING_REQUIRED,
    MIGRATE,
    MIGRATE_SOURCES,
    NO_VERSION,
    PLACE_AXES,
    REQUIRED,
    TABLES,
    TRANSFORM_LIFECYCLE,
    TRANSFORM_TRUST,
    WORKFLOW_STATUS,
)
from .json_types import Json, is_dict, is_list

# the names of the constants stay reachable here (record_tables and the tests read them)
__all__ = [
    "CHANGE_KINDS",
    "MIGRATE_SOURCES",
    "REQUIRED",
    "TABLES",
    "TRANSFORM_LIFECYCLE",
    "TRANSFORM_TRUST",
    "WORKFLOW_STATUS",
    "definitions",
    "validate",
]

Refusal = Json | None
# a test of one field: the value of the field and the whole document
Test = Callable[[Any, Json], bool]
Checks = Iterable[tuple[str, Test]]


def _whole_number(value: Any, least: int) -> bool:
    # a bool or a float is no number here, as for the vote value
    return type(value) is int and value >= least


def _is_place(place: Any) -> bool:
    return (
        is_dict(place)
        and frozenset(place) == PLACE_AXES
        and all(type(place[axis]) is int for axis in PLACE_AXES)
    )


def _schema(detail: str) -> Json:
    return {"rule": "schema", "detail": detail}


def _anything(_value: Any, _doc: Json) -> bool:
    return True


def _text(value: Any, _doc: Json) -> bool:
    return isinstance(value, str) and value != ""


def _any_text(value: Any, _doc: Json) -> bool:
    return isinstance(value, str)


def _version(value: Any, _doc: Json) -> bool:
    # a bool or a float is no version number, as for the vote value
    return _whole_number(value, FIRST_VERSION)


def _from_version(value: Any, doc: Json) -> bool:
    # v16: the first moved version has no version before it
    return _whole_number(value, NO_VERSION if doc["version"] == 1 else FIRST_VERSION)


def _list(value: Any, _doc: Json) -> bool:
    return is_list(value)


def _mapping(value: Any, _doc: Json) -> bool:
    return is_dict(value)


def _positions(value: Any, _doc: Json) -> bool:
    if not isinstance(value, dict):
        return False
    # the keys of a document read from JSON are text, but a caller may hand in others
    steps = cast("dict[Any, Any]", value)
    return all(
        isinstance(step, str) and _is_place(place) for step, place in steps.items()
    )


def _is_migrate(value: Any, _doc: Json) -> bool:
    return value == MIGRATE


def _one_of(allowed: tuple[str, ...]) -> Test:
    def test(value: Any, _doc: Json) -> bool:
        return value in allowed

    return test


def _first_refused(doc: Json, checks: Checks) -> Refusal:
    """The refusal naming the first field that fails its test, else None."""
    for field, test in checks:
        if field not in doc or not test(doc[field], doc):
            return _schema(field)
    return None


# IF-302 v16 (REQ-RTB-040): `n` must be there, its value is not checked (golden 6
# and the mock, A-244)
_MIGRATE_ENTRY: Final = (
    ("n", _anything),
    ("op", _is_migrate),
    ("source_table", _one_of(MIGRATE_SOURCES)),
    ("source_id", _text),
    ("source_version", _version),
    ("source_author", _text),
    ("source_time", _any_text),
)


def _migrate_entries(entries: Any) -> Refusal:
    """IF-302 v16 (REQ-RTB-040): exactly one entry naming the old record.

    The old record is the one a moved version came from (golden 6 and the mock,
    A-244).
    """
    if len(entries) != 1 or not is_dict(entries[0]):
        return _schema("entries")
    return _first_refused(entries[0], _MIGRATE_ENTRY)


# Per table, the fields in the order they are tested: the first one that fails is the
# detail of the refusal. Every other field is kept as given.
_CHECKS: Final[MappingProxyType[str, Checks]] = MappingProxyType(
    {
        "workflow_meta": (("status", _one_of(WORKFLOW_STATUS)),),
        "transform_meta": (
            ("trust", _one_of(TRANSFORM_TRUST)),
            ("lifecycle", _one_of(TRANSFORM_LIFECYCLE)),
        ),
        # IF-302 v11 (A-112, REQ-RTB-009): inputs, outputs and code are free (a
        # missing, empty or null code is a stub); the toolbox checks the exchange form
        "transforms": (("id", _text), ("version", _version)),
        # IF-302 v13 (A-121, REQ-WFM-064): the pointer of an item to its current
        # version; that the version exists is checked by the library before the write
        "current_versions": (("version", _version),),
        # IF-302 v14 (A-161, REQ-WFM-061): written once, never deleted; the item list
        # and the pins are checked by their type only
        "snapshots": (("name", _text), ("items", _list), ("pins", _mapping)),
        # IF-302 v15 (A-172, REQ-RTB-010): one record per graph, a new version per save
        "arrangements": (("graph", _text), ("positions", _positions)),
        # IF-302 v15 (A-172, REQ-RTB-011): written once per kept graph version
        # (checked by the graph API, D-435); entries are IF-104 v2's
        "graph_changes": (
            ("graph", _text),
            ("version", _version),
            ("from_version", _from_version),
            ("kind", _one_of(CHANGE_KINDS)),
            ("entries", _list),
        ),
    }
)


def definitions() -> dict[str, dict[str, bool]]:
    """The core tables with their rules (versioned, deletable), as copies."""
    return {table: dict(rules) for table, rules in TABLES.items()}


def _shape_refusal(table: str, doc: Any) -> Refusal:
    """The refusal of a document that is no mapping or lacks a required field."""
    if not is_dict(doc):
        return _schema(MAPPING_REQUIRED)
    missing = (field for field in REQUIRED.get(table, ()) if field not in doc)
    return next((_schema(field) for field in missing), None)


def validate(table: str, doc: Any) -> Refusal:
    """None for a valid document, else {"rule": "schema", "detail"}.

    A table that is not defined here is a ValueError (ask IF-301).
    """
    if table not in TABLES:
        raise ValueError(f"not a core record table: {table}")
    refused = _shape_refusal(table, doc)
    if refused is None:
        refused = _first_refused(doc, _CHECKS.get(table, ()))
    if refused is None and table == "graph_changes" and doc["kind"] == MIGRATE:
        return _migrate_entries(doc["entries"])
    return refused
