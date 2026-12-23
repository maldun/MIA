# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Snapshots of the skill set (part snapshotStore, FR-47, G-V2.SNAPSHOT, T-SN-01).

Requirements REQ-WFM-061 to 066. A snapshot is a named record that is written once:
every item of the kinds skills, workflows, context_graphs and transforms with its
current version (a transform also with trust and lifecycle) and the model pins in
force. A restore never deletes a version: it first keeps the current state as a
snapshot of its own, then moves the pointer of every item to the stored version
(`set_current_version`, A-121, D-241; `restore` of IF-203 keeps its v0 meaning and is
not used here).

`library` offers IF-203 v2 as far as snapshots need it: list_ids(kind), read(kind, id,
version=None), save(kind, id, doc, author), set_current_version(kind, id, version,
author), get_trust(id), set_trust(id, trust, author), get_lifecycle(id),
set_lifecycle(id, lifecycle, author, evidence=None), pins(); the snapshots themselves
are records of the kind `snapshots`. IF-203 v4 (A-240) adds the stored graphs:
graph_ids(), newest_graph_version(id), restore_graph(id, version, author, reason),
has_record(kind, id), migrated_versions(table, id); a graph item is restored as a new
version, and an item of an old kind whose record is gone through its `migrate` entry
(an item no entry names is skipped and listed in the answer, A-244).
`accounts.is_owner(account)` says whether an account is the owner (the account that
creates accounts, REQ-WFM-066).
"""

import logging
import time
from collections.abc import Callable
from typing import Any, Protocol

from .json_types import Json, is_dict, is_list
from .snapshot_store_constants import (
    FORMAT,
    GRAPHS,
    KEPT_NAME,
    KEPT_NAME_AGAIN,
    KINDS,
    OLD_KINDS,
    PUT_BACK_REASON,
    RESTORE_REASON,
    SNAPSHOTS,
    TRANSFORMS,
)

__all__ = [
    "FORMAT",
    "GRAPHS",
    "KINDS",
    "OLD_KINDS",
    "Conflict",
    "ConflictError",
    "InvalidName",
    "InvalidNameError",
    "ItemNotFound",
    "ItemNotFoundError",
    "Malformed",
    "MalformedError",
    "NotFound",
    "NotFoundError",
    "Refused",
    "RefusedError",
    "SnapshotStore",
]

log = logging.getLogger("snapshot_store")


class ConflictError(Exception):
    """A snapshot name that exists (A-121: `conflict`, D-240 O3)."""


class InvalidNameError(ValueError):
    """An empty or missing snapshot name.

    A class of its own so that no other ValueError is taken for it (F-04).
    """


class MalformedError(Exception):
    """A stored snapshot whose items cannot be restored.

    A missing field, a kind that does not exist; nothing was changed (F-04).
    """


class ItemNotFoundError(Exception):
    """An item of an old kind whose record is gone and that no `migrate` entry names.

    IF-203 v4; nothing was changed.
    """

    def __init__(self, item: Json) -> None:
        """Keep the item that could not be found."""
        super().__init__(item)
        self.item = item


class RefusedError(Exception):
    """A request of an account that is not the owner (REQ-WFM-066)."""


class NotFoundError(Exception):
    """A snapshot name that does not exist (A-121: `not_found`)."""


# the names the callers use (workflow_library catches these)
Conflict = ConflictError
InvalidName = InvalidNameError
Malformed = MalformedError
ItemNotFound = ItemNotFoundError
Refused = RefusedError
NotFound = NotFoundError


class SnapshotLibrary(Protocol):
    """The part of the library that snapshots use (IF-203 v2, v4 for stored graphs)."""

    def list_ids(self, kind: str) -> list[str]:
        """The IDs of the records of a kind."""
        ...

    def read(self, kind: str, record_id: str) -> Json:
        """The newest version of a record."""
        ...

    def save(self, kind: str, record_id: str, doc: Json, author: str) -> Any:
        """Write a new version of a record."""
        ...

    def set_current_version(
        self, kind: str, record_id: str, version: int, author: str
    ) -> Any:
        """Move the pointer of a record to a version."""
        ...

    def get_trust(self, record_id: str) -> str:
        """The trust of a transform."""
        ...

    def set_trust(self, record_id: str, trust: str, author: str) -> Any:
        """Set the trust of a transform."""
        ...

    def get_lifecycle(self, record_id: str) -> str:
        """The lifecycle of a transform."""
        ...

    def set_lifecycle(
        self,
        record_id: str,
        lifecycle: str,
        author: str,
        evidence: str | None = None,
    ) -> Any:
        """Set the lifecycle of a transform."""
        ...

    def pins(self) -> Json:
        """The model pins in force."""
        ...

    def graph_ids(self) -> list[str]:
        """The IDs of the stored graphs (v4)."""
        ...

    def newest_graph_version(self, graph_id: str) -> int:
        """The newest version of a stored graph (v4)."""
        ...

    def restore_graph(
        self, graph_id: str, version: int, author: str, reason: str
    ) -> Any:
        """Save a stored version of a graph as a new version (v4)."""
        ...

    def has_record(self, kind: str, record_id: str) -> bool:
        """Whether the record of an old kind still exists (v4)."""
        ...

    def migrated_versions(self, table: str, record_id: str) -> dict[int, int]:
        """The stored graph version for each old version (v4)."""
        ...


class SnapshotAccounts(Protocol):
    """The accounts of the app: only the owner may take and restore snapshots."""

    def is_owner(self, account: str) -> bool:
        """Whether the account is the owner."""
        ...


def _valid_item(item: object) -> bool:
    """Whether a stored item has the fields its kind needs."""
    if not is_dict(item):
        return False
    if item.get("kind") not in (*KINDS, GRAPHS):
        return False
    if not isinstance(item.get("id"), str) or type(item.get("version")) is not int:
        return False
    return item["kind"] != TRANSFORMS or ("trust" in item and "lifecycle" in item)


class SnapshotStore:
    """Takes, lists and restores snapshots on a library; owner only."""

    def __init__(
        self,
        library: SnapshotLibrary,
        accounts: SnapshotAccounts,
        clock: Callable[[], float] = time.time,
    ) -> None:
        """Work on `library` for the accounts `accounts`; `clock` gives the time."""
        self.library, self.accounts, self.clock = library, accounts, clock
        # a library of IF-203 v4; one of v2 (such as the snapshot lab of the tests)
        # has no stored graphs
        self.graphs = hasattr(library, "graph_ids")

    def _owner_only(self, account: str) -> None:
        if not self.accounts.is_owner(account):
            raise RefusedError(account)

    def _items(self) -> list[Json]:
        """Every item of the four kinds with its current version (REQ-WFM-061).

        A transform also with trust and lifecycle.
        """
        items = [
            self._state_of(kind, record_id)
            for kind in KINDS
            for record_id in self.library.list_ids(kind)
        ]
        items += [self._state_of(GRAPHS, graph_id) for graph_id in self._graph_ids()]
        return items

    def _graph_ids(self) -> list[str]:
        return self.library.graph_ids() if self.graphs else []

    @staticmethod
    def _check_items(name: str, stored: object) -> None:
        """Look at every item before the first write.

        A snapshot is data from the database: a broken item changes nothing and costs
        no automatic snapshot.
        """
        items = stored.get("items") if is_dict(stored) else None
        if not is_list(items) or not all(_valid_item(item) for item in items):
            raise MalformedError(name)

    def _write(self, name: object, account: str) -> Json:
        if not isinstance(name, str) or not name:
            raise InvalidNameError("a snapshot needs a name")
        if name in self.library.list_ids(SNAPSHOTS):
            raise ConflictError(name)
        doc = {
            "name": name,
            "time": self.clock(),
            "author": account,
            "items": self._items(),
            "pins": self.library.pins(),
            "format": FORMAT,
        }
        # written once: the name was free above and nothing else changes a snapshot
        self.library.save(SNAPSHOTS, name, doc, account)
        return {"name": name, "time": doc["time"], "author": account}

    def snapshot(self, name: str, account: str) -> Json:
        """Store the state under `name` (REQ-WFM-061, 066).

        Raises:
            RefusedError: If the account is not the owner.
            ConflictError: If the name exists.
        """
        self._owner_only(account)
        return self._write(name, account)

    def read_snapshot(self, name: str) -> Json:
        """The record as stored.

        Returns:
            {"name", "time", "author", "items": [{"kind", "id", "version", ("trust",
            "lifecycle" for a transform)}], "pins": {...}, ...}
        """
        if name not in self.library.list_ids(SNAPSHOTS):
            raise NotFoundError(name)
        return self.library.read(SNAPSHOTS, name)["doc"]

    def list_snapshots(self, account: str) -> list[Json]:
        """The snapshots, oldest first, exactly name, time and author; owner only.

        REQ-WFM-062.
        """
        self._owner_only(account)
        docs = [self.read_snapshot(n) for n in self.library.list_ids(SNAPSHOTS)]
        docs.sort(key=lambda d: (d["time"], d["name"]))
        return [
            {"name": d["name"], "time": d["time"], "author": d["author"]} for d in docs
        ]

    def _keep_current(self, name: str, account: str) -> str:
        """Store the state as "before restore of <name>" and return that name."""
        kept = KEPT_NAME.format(name=name)
        taken, count = set(self.library.list_ids(SNAPSHOTS)), 1
        while kept in taken:
            count += 1
            kept = KEPT_NAME_AGAIN.format(name=name, count=count)
        self._write(kept, account)
        return kept

    def restore_snapshot(self, name: str, account: str) -> Json:
        """Give every item the version, trust and lifecycle of the snapshot.

        REQ-WFM-063 to 066. It keeps the current state as "before restore of <name>"
        (` (2)`, ` (3)` ... when that name exists; author: the owner) and deletes no
        version. If a step fails, the items already changed are changed back, the kept
        snapshot stays and the error is raised. A non-owner is refused and nothing
        changes.

        Returns:
            {"kept_as": name of the kept snapshot, "skipped": items no `migrate` entry
            names (only when there are some)}
        """
        self._owner_only(account)
        stored = self.read_snapshot(name)
        self._check_items(name, stored)
        resolved = [(item, self._resolved(item)) for item in stored["items"]]
        items = [target for _, target in resolved if target is not None]
        skipped = [dict(item) for item, target in resolved if target is None]
        kept = self._keep_current(name, account)
        undo: list[Json] = []  # what each item was before, in the order changed
        try:
            for item in items:
                self._restore_item(item, account, name, undo)
        except Exception:
            self._undo(undo, account, name)
            raise
        return {"kept_as": kept, **({"skipped": skipped} if skipped else {})}

    def _restore_item(
        self, item: Json, account: str, name: str, undo: list[Json]
    ) -> None:
        kind, record_id = item["kind"], item["id"]
        state = self._state_of(kind, record_id)
        reason = RESTORE_REASON.format(name=name)
        if kind == GRAPHS:  # a refused graph is not changed, so it has no way back
            self.library.restore_graph(record_id, item["version"], account, reason)
            undo.append(state)
            return
        undo.append(state)
        self.library.set_current_version(kind, record_id, item["version"], account)
        if kind == TRANSFORMS:
            self.library.set_trust(record_id, item["trust"], account)
            self.library.set_lifecycle(
                record_id, item["lifecycle"], account, evidence=reason
            )

    def _undo(self, undo: list[Json], account: str, name: str) -> None:
        for before in reversed(undo):
            try:
                self._put_back(before, account, name)
            except Exception:
                # the caller must see the error that started the restore, not one of
                # the way back
                log.exception(
                    "snapshot restore: could not change %s/%s back",
                    before["kind"],
                    before["id"],
                )

    def _resolved(self, item: Json) -> Json | None:
        """The item itself, a stored graph version for it, or None.

        An old-kind item whose record is gone becomes the stored graph version made
        from the greatest old version up to its own (a version the move did not keep
        had the content of the one before it). None when no `migrate` entry names its
        table and ID: after the move that is a derived document, which is skipped
        (REQ-WFM-225, A-244).
        """
        if (
            not self.graphs
            or item["kind"] not in OLD_KINDS
            or self.library.has_record(item["kind"], item["id"])
        ):
            return item
        moved = self.library.migrated_versions(item["kind"], item["id"])
        if not moved:
            return None
        earlier = [n for n in moved if n <= item["version"]]
        if not earlier:
            raise ItemNotFoundError(dict(item))
        return {"kind": GRAPHS, "id": item["id"], "version": moved[max(earlier)]}

    def _state_of(self, kind: str, record_id: str) -> Json:
        if kind == GRAPHS:
            version = self.library.newest_graph_version(record_id)
            return {"kind": kind, "id": record_id, "version": version}
        version = self.library.read(kind, record_id)["version"]
        state: Json = {"kind": kind, "id": record_id, "version": version}
        if kind == TRANSFORMS:
            state["trust"] = self.library.get_trust(record_id)
            state["lifecycle"] = self.library.get_lifecycle(record_id)
        return state

    def _put_back(self, state: Json, account: str, name: str) -> None:
        if state["kind"] == GRAPHS:
            # a graph goes back by saving its content from before the call as a new
            # version (REQ-WFM-224)
            reason = PUT_BACK_REASON.format(name=name)
            self.library.restore_graph(state["id"], state["version"], account, reason)
            return
        kind, record_id = state["kind"], state["id"]
        self.library.set_current_version(kind, record_id, state["version"], account)
        if kind == TRANSFORMS:
            self.library.set_trust(record_id, state["trust"], account)
            self.library.set_lifecycle(record_id, state["lifecycle"], account)
