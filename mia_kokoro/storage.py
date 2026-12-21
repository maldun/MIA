# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The Storage layer: the one door to the shared state.

IF-102, REQ-SLY-002 to REQ-SLY-006, REQ-SLY-012. Storage holds the rules and a
backend holds the bytes, so the file backend and the PostgreSQL backend behave the
same:
  - every put is a new immutable version, counted from 1 per record, with author and
    time; expected_version guards against a lost update
  - the tables, and whether a record may be deleted, come from the Graph tables
    (IF-301) and the Record tables (IF-302)
  - a document is validated by the table definitions before anything is written; a
    refused document consumes no version
  - subscribers are told after every write, a delete included (version None; D-158)

A backend offers: versions(table, id) -> list of entries (oldest first),
append(table, id, entry), ids(table), remove(table, id). It does not know the rules.
Records are never changed in place; only append and remove (of a deletable table)
touch the data. A backend shared by several instances also offers publish(event) and
listen(callback): the notices of the other instances come through that channel,
tagged with the origin.

The constants are in storage_constants and stay reachable here.
"""

import logging
import math
import threading
import time
import uuid
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from typing import Any, Protocol, TypeGuard

from . import core_tables, graph_tables
from .json_types import Json
from .storage_constants import (
    CONTEXT_EDGES,
    CONTEXT_KIND,
    CONTEXT_NAMES,
    CONTEXT_TABLES,
    CYCLIC,
    EDGE_TABLES,
    HEADER_TABLE,
    MAX_DEPTH,
    MAX_VALUES,
    NOT_FINITE,
    NUL_CHARACTER,
    SCHEMA_RULE,
    TIME_FORMAT,
    TOO_DEEP,
    TOO_LARGE,
    WORKFLOW_NAMES,
    WORKFLOW_TABLES,
)

log = logging.getLogger("storage")

# the names of the constants stay reachable here
__all__ = [
    "MAX_DEPTH",
    "MAX_VALUES",
    "Backend",
    "Storage",
    "StorageError",
    "TableSet",
    "check_names",
    "refuse_unstorable",
    "table_definitions",
    "utc_now",
    "validate",
]

Container = dict[Any, Any] | list[Any] | tuple[Any, ...]
Refusal = Json | None
Validator = Callable[[str, Any], Refusal]


class StorageError(Exception):
    """A refusal of the Storage layer.

    code: invalid | not_found | conflict | immutable | unknown_table; rule: the
    broken rule for code invalid; detail: the cycle, the current version ...
    """

    def __init__(self, code: str, rule: str | None = None, detail: Any = None) -> None:
        """Make the error; its text is the code, then the rule when there is one."""
        suffix = f": {rule}" if rule else ""
        super().__init__(f"{code}{suffix}")
        self.code, self.rule, self.detail = code, rule, detail


class Backend(Protocol):
    """What a backend offers to Storage; publish and listen only a shared one do."""

    def versions(self, table: str, record_id: str) -> list[Json]:
        """The entries of a record, oldest first."""
        ...

    def append(self, table: str, record_id: str, entry: Json) -> None:
        """Add an entry."""
        ...

    def ids(self, table: str) -> list[str]:
        """The ids of the records of a table."""
        ...

    def remove(self, table: str, record_id: str) -> None:
        """Delete a record with all its versions."""
        ...


def utc_now() -> str:
    """The time of a version.

    The Storage layer owns its clock (it took it from MIA's chat log before,
    G-V4.KOKORO finding 3).
    """
    return time.strftime(TIME_FORMAT, time.gmtime())


def _accept_all(_table: str, _doc: Any) -> Refusal:
    return None


def _backend_key(namespace: str | None, table: str) -> str:
    """The name of a table in the backend: "<namespace>.<table>", or the plain one."""
    return f"{namespace}.{table}" if namespace else table


class TableSet:
    """The tables of one agent.

    `definitions` {table: {"versioned", "deletable"}}, `validate(table, doc)` -> None
    or {"rule", "detail"}, the vote-like `categories` it offers. `namespace` keeps the
    agent's records apart from another agent's of the same table name on one store
    (IF-407, D-972): None = the agent's `name`, "" = none (MIA: her records keep
    their plain table names, FR-118). The backend holds them as
    "<namespace>.<table>"; the agent addresses them by the plain name. The core's own
    tables (graph tables, core_tables) are shared and need no set. An agent hands her
    sets to Storage(backend, tables=[...]); there is no registry and no default.
    """

    def __init__(
        self,
        name: str,
        definitions: Mapping[str, Mapping[str, bool]],
        validate: Validator | None = None,
        categories: Iterable[str] = (),
        namespace: str | None = None,
    ) -> None:
        """Make the set; a set without `validate` accepts every document."""
        self.name = name
        self.definitions = {t: dict(r) for t, r in definitions.items()}
        self.categories = tuple(categories)
        self.validate: Validator = validate or _accept_all
        self.namespace = name if namespace is None else namespace

    def key(self, table: str) -> str:
        """The table's name in the backend."""
        return _backend_key(self.namespace, table)


def table_definitions(tables: Iterable[TableSet] = ()) -> dict[str, dict[str, bool]]:
    """The core's tables and those of the TableSets in `tables`.

    A table that two sets or a set and the core define is a ValueError (REQ-KOK-007).
    """
    out = graph_tables.definitions()
    out.update(graph_tables.record_definitions())
    out.update(core_tables.definitions())
    for table_set in tables:
        clash = sorted(set(out) & set(table_set.definitions))
        if clash:
            raise ValueError("tables of another set: " + ", ".join(clash))
        out.update(table_set.definitions)
    return out


class _CycleError(Exception):
    """A container that contains itself."""


def _is_container(value: Any) -> TypeGuard[Container]:
    return isinstance(value, (dict, list, tuple))


def _parts_of(container: Container) -> list[tuple[Any, bool]]:
    """The parts of a container, each with whether it is a value that counts.

    The keys of a dict are looked at but are no values: only the parts after the keys
    are counted.
    """
    if isinstance(container, dict):
        keys = [(key, False) for key in container]
        return keys + [(item, True) for item in container.values()]
    return [(item, True) for item in container]


def _scalar_problem(part: Any) -> str | None:
    """What one backend would keep and another refuse in a scalar, or None."""
    if isinstance(part, str):
        return NUL_CHARACTER if "\x00" in part else None
    if isinstance(part, float) and not math.isfinite(part):
        return NOT_FINITE
    return None


@dataclass
class _Frame:
    """A container being walked."""

    container: Container
    parts: Iterator[tuple[Any, bool]]
    counted: bool  # is it a value that counts
    height: int = 0  # of the highest part so far
    count: int = 1  # so far


class _Walk:
    """The iterative walk over a document that finds what _unstorable reports."""

    def __init__(self) -> None:
        """Start without a problem and without containers."""
        self.problem: str | None = None
        # finished containers by id: (height, count)
        self.finished: dict[int, tuple[int, int]] = {}
        # the containers being walked: meeting one again is a cycle
        self.on_path: set[int] = set()
        self.stack: list[_Frame] = []
        self.cap = MAX_VALUES + 1  # the counts stay small

    def enter(self, part: Any, counted: bool = True) -> tuple[int, int] | None:
        """(height, count) of a part that is known at once.

        None after the part was put on the stack.
        """
        if isinstance(part, (str, float)) or not _is_container(part):
            self.problem = self.problem or _scalar_problem(part)
            return 1, 1  # a scalar is a level: its parent is one level above it
        if id(part) in self.on_path:
            raise _CycleError
        if id(part) in self.finished:
            return self.finished[id(part)]
        self.on_path.add(id(part))
        self.stack.append(_Frame(part, iter(_parts_of(part)), counted))
        return None

    def add_to_top(self, height: int, count: int, counted: bool = True) -> None:
        """Add a finished part to the container on top of the stack."""
        top = self.stack[-1]
        top.height = max(top.height, height)
        if counted:
            top.count = min(self.cap, top.count + count)

    def advance(self) -> None:
        """Work on the top container until it puts a part on the stack or ends."""
        frame = self.stack[-1]
        for part, counted in frame.parts:
            result = self.enter(part, counted)
            if result is None:
                return  # the part is the new top of the stack
            self.add_to_top(*result, counted)
        self.stack.pop()
        self.on_path.discard(id(frame.container))
        result = (frame.height + 1, frame.count)
        self.finished[id(frame.container)] = result
        if self.stack:
            self.add_to_top(*result, frame.counted)

    def measure(self, value: Any) -> tuple[int, int]:
        """(height, count) of the document; raises _CycleError if one is in itself."""
        known = self.enter(value)
        while self.stack:
            self.advance()
        return known if known is not None else self.finished[id(value)]


def _unstorable(
    value: Any, check_depth: bool = True, check_size: bool = True
) -> str | None:
    """What one backend would keep and another refuse, or None.

    A NUL character in a text (PostgreSQL refuses it, F9), a number that is not
    finite (NaN, inf: JSON has no such number and PostgreSQL refuses it, R2), a
    container that contains itself ("cyclic", REQ-SLY-014), more than MAX_DEPTH
    levels, a scalar counting as one ("nested too deep", REQ-SLY-013) and more than
    MAX_VALUES values ("too large", REQ-SLY-015). Keys are looked at too, but only
    values are counted.

    Iterative, so a deep document is refused by a rule, not by a RecursionError
    (F-15); each container is walked once, however often the document names it, so a
    document of many paths through shared objects cannot make the check exponential
    (F-19, F-22). The depth is the height of the root, which an object shared on a
    short and a long path gets from the long one. The size counts every path, so a
    shared container contributes its count again each time it is named; the count is
    capped at MAX_VALUES + 1, so the numbers stay small.
    """
    walk = _Walk()
    try:
        height, count = walk.measure(value)
    except _CycleError:
        return CYCLIC
    if walk.problem:
        return walk.problem
    if check_depth and height > MAX_DEPTH:
        return TOO_DEEP
    return TOO_LARGE if check_size and count > MAX_VALUES else None


def refuse_unstorable(
    *values: Any, check_depth: bool = True, check_size: bool = True
) -> None:
    """Raise StorageError("invalid", "schema") for a value not every backend can keep.

    All the backends then refuse it alike.
    """
    problems = (_unstorable(value, check_depth, check_size) for value in values)
    found = next((found for found in problems if found), None)
    if found:
        raise StorageError("invalid", rule=SCHEMA_RULE, detail=found)


# the one iterative copy; the Graph tables need it too (to_object), and they cannot
# import this module
_copy = graph_tables.copy_document


def check_names(record_id: Any, author: Any) -> None:
    """Refuse an id that is no text, and a name that refuse_unstorable refuses.

    The id of a record is text (R2: anything else was a TypeError of the backend).
    """
    if not isinstance(record_id, str):
        raise StorageError("invalid", rule=SCHEMA_RULE, detail="an id that is not text")
    refuse_unstorable(record_id, author)


def _agent_validator(table: str, tables: Iterable[TableSet]) -> TableSet:
    """The set that defines the agent's table.

    A table nobody defines is a ValueError (ask the tables' owner).
    """
    for table_set in tables:
        if table in table_set.definitions:
            return table_set
    raise ValueError(f"not a table of the Storage layer: {table}")


def _validator_of(table: str, tables: Iterable[TableSet]) -> Validator:
    if table in graph_tables.TABLES:
        return graph_tables.validate
    if table in core_tables.TABLES:
        return core_tables.validate
    return _agent_validator(table, tables).validate


def _validated(table: str, doc: Any, tables: Iterable[TableSet]) -> Refusal:
    validate_table = _validator_of(table, tables)
    try:
        return validate_table(table, doc)
    except RecursionError:
        # the rules of the document tables recurse; a document this deep is
        # refused, not raised (F-15)
        raise StorageError("invalid", rule=SCHEMA_RULE, detail=TOO_DEEP) from None


def validate(table: str, doc: Any, tables: Iterable[TableSet] = ()) -> None:
    """Raise StorageError("invalid", rule, detail) for a document the tables refuse.

    REQ-SLY-004; put and the copies use it.
    """
    # a record of the graphs that is too deep or too large is refused by check_record
    # with its rule (schema_break, data), after the identity checks (REQ-GTB-027,
    # REQ-GTB-028); its walk stops at the limits, so it never expands a structure
    # that shares sub-objects
    own_rules = table in graph_tables.RECORD_TABLES
    refuse_unstorable(doc, check_depth=not own_rules, check_size=not own_rules)
    if own_rules:  # put calls check_record again with what is stored
        broken = graph_tables.check_record(table, doc)
    else:
        broken = _validated(table, doc, tables)
    if broken:
        raise StorageError("invalid", rule=broken["rule"], detail=broken["detail"])


def _named_ids(table: str, doc: Any) -> tuple[list[Any], list[Any]]:
    """The IDs a record of the graphs names, as ([node IDs], [edge IDs]).

    An edge's two ends, a header's members. A malformed record names none
    (check_record refuses it before it looks at what is stored).
    """
    try:
        if table in EDGE_TABLES:
            return [doc["from"], doc["to"]], []
        if table == HEADER_TABLE:
            members = doc["data"]
            return [m["id"] for m in members["nodes"]], [
                m["id"] for m in members["edges"]
            ]
    except (KeyError, TypeError):
        pass
    return [], []


class Storage:
    """The one door to the shared state: the rules over a backend."""

    def __init__(self, backend: Backend, tables: Iterable[TableSet] = ()) -> None:
        """Make the Storage layer over `backend`.

        `tables`: the agent's TableSets (none: the core's tables only).
        """
        self.backend = backend
        self._sets = list(tables)
        self.tables = table_definitions(self._sets)
        # the agent's tables in the backend, from the namespace alone: any object
        # with the attributes of IF-407 is a set
        self._keys = {
            table: _backend_key(table_set.namespace, table)
            for table_set in self._sets
            for table in table_set.definitions
        }
        self._plain = {key: table for table, key in self._keys.items()}
        self._lock = threading.Lock()
        self._listeners: dict[str, list[Callable[[Json], None]]] = {
            table: [] for table in self.tables
        }
        self._listening = False
        # tells the notices of this instance from those of the others
        self._id = uuid.uuid4().hex

    def _key(self, table: str) -> str:
        return self._keys.get(table, table)

    def _check(self, table: str) -> None:
        if table not in self.tables:
            raise StorageError("unknown_table", detail=table)

    def put(
        self,
        table: str,
        record_id: str,
        doc: Any,
        author: str,
        expected_version: int | None = None,
    ) -> dict[str, int]:
        """Write a new version; returns {"version": n}."""
        self._check(table)
        check_names(record_id, author)
        validate(table, doc, self._sets)
        # one writer at a time per process: the numbers of the versions have no gap
        with self._lock:
            version = self._append(table, record_id, doc, author, expected_version)
        self._tell(
            {"table": table, "id": record_id, "version": version, "author": author}
        )
        return {"version": version}

    def _append(
        self,
        table: str,
        record_id: str,
        doc: Any,
        author: str,
        expected_version: int | None,
    ) -> int:
        """Append the version under the lock; returns its number."""
        self._check_graph_record(table, record_id, doc)
        current = len(self.backend.versions(self._key(table), record_id))
        if expected_version is not None and expected_version != current:
            raise StorageError("conflict", detail={"current": current})
        version = current + 1
        try:
            entry = {
                "id": record_id,
                "version": version,
                "author": author,
                "time": utc_now(),
                "doc": _copy(doc),
            }
            self.backend.append(self._key(table), record_id, entry)
        except RecursionError:
            # a caller nearly out of stack: the copy of a dict subclass or the
            # backend's encoder ran out; the backends write atomically, so nothing
            # is stored; the document cannot be stored from here, so it is refused,
            # never raised (F-27)
            raise StorageError("invalid", rule=SCHEMA_RULE, detail=TOO_DEEP) from None
        return version

    def _stored_versions(
        self, table: str, record_ids: list[Any]
    ) -> dict[Any, list[int]]:
        """The stored version numbers of the records with an id that has some."""
        found = {
            i: [v["version"] for v in self.backend.versions(table, i)]
            for i in record_ids
            if isinstance(i, str)
        }
        return {i: versions for i, versions in found.items() if versions}

    def _check_graph_record(self, table: str, record_id: str, doc: Any) -> None:
        """A record of the graphs must name what is stored (REQ-GTB-019, REQ-GTB-020).

        The checks need only the versions of the IDs it names. Refused before the
        version number is taken, so a refused edit changes nothing (REQ-GTB-016).
        """
        if table not in graph_tables.RECORD_TABLES:
            return
        node_ids, edge_ids = _named_ids(table, doc)
        # a context edge or header looks in the context tables, everything else in
        # the workflow tables (REQ-GTB-025, REQ-GTB-026)
        in_context = table == CONTEXT_EDGES or (
            table == HEADER_TABLE and doc["data"]["kind"] == CONTEXT_KIND
        )
        names = CONTEXT_NAMES if in_context else WORKFLOW_NAMES
        tables = CONTEXT_TABLES if in_context else WORKFLOW_TABLES
        stored = {
            names[0]: self._stored_versions(tables[0], node_ids),
            names[1]: self._stored_versions(tables[1], edge_ids),
        }
        broken = graph_tables.check_record(
            table, doc, stored=stored, record_id=record_id
        )
        if broken:
            raise StorageError("invalid", rule=broken["rule"], detail=broken["detail"])

    def _tell(self, event: Json) -> None:
        # the subscribers of this instance hear it at once ...
        self._dispatch(event)
        # ... the other instances of a shared database through its channel
        publish = getattr(self.backend, "publish", None)
        if publish is not None:
            # another agent's Storage does not know the key and ignores it
            publish(dict(event, table=self._key(event["table"]), origin=self._id))

    def _on_remote(self, event: Json) -> None:
        # a notice without a table is a bad one: the listener logs it
        table = self._plain.get(event["table"], event["table"])
        # this instance has told its own subscribers already
        if (
            event.get("origin") != self._id
            and table in self.tables
            and self._keys.get(table, table) == event.get("table")
        ):
            kept = {k: v for k, v in event.items() if k != "origin"}
            self._dispatch(kept | {"table": table})

    def _dispatch(self, event: Json) -> None:
        for listener in list(self._listeners.get(event["table"], ())):
            try:
                listener(dict(event))
            except Exception:
                # one bad subscriber must not stop the others, the write or the
                # listener thread (F2)
                log.exception("a subscriber of %s failed", event["table"])

    def get(self, table: str, record_id: str, version: int | None = None) -> Json:
        """The entry of a version of a record (the latest by default), as a copy."""
        self._check(table)
        versions = self.backend.versions(self._key(table), record_id)
        if not versions or (version is not None and not 1 <= version <= len(versions)):
            raise StorageError("not_found")
        return _copy(versions[-1 if version is None else version - 1])

    def history(self, table: str, record_id: str) -> list[Json]:
        """The version, author and time of every version of a record."""
        self._check(table)
        versions = self.backend.versions(self._key(table), record_id)
        if not versions:
            raise StorageError("not_found")
        return [
            {"version": v["version"], "author": v["author"], "time": v["time"]}
            for v in versions
        ]

    def ids(self, table: str) -> list[str]:
        """The ids of the records of a table, sorted."""
        self._check(table)
        return sorted(self.backend.ids(self._key(table)))

    def delete(self, table: str, record_id: str, author: str) -> None:
        """Delete a record of a deletable table and tell the subscribers."""
        self._check(table)
        if not self.tables[table]["deletable"]:
            raise StorageError("immutable")
        if not self.backend.versions(self._key(table), record_id):
            raise StorageError("not_found")
        self.backend.remove(self._key(table), record_id)
        self._tell({"table": table, "id": record_id, "version": None, "author": author})

    def categories(self) -> list[str]:
        """The vote categories, in their order (IF-102, D-162).

        The consumers ask the storage instead of importing the list of IF-302.
        """
        return [c for table_set in self._sets for c in table_set.categories]

    def subscribe(
        self, table: str, callback: Callable[[Json], None]
    ) -> Callable[[], None]:
        """Call callback(event) after every write of the table.

        The event is {"table", "id", "version", "author"}, a delete has version None.
        Returns a function that unsubscribes.
        """
        self._check(table)
        listen = getattr(self.backend, "listen", None)
        if listen is not None and not self._listening:
            listen(self._on_remote)
            self._listening = True
        self._listeners[table].append(callback)

        def unsubscribe() -> None:
            if callback in self._listeners[table]:
                self._listeners[table].remove(callback)

        return unsubscribe
