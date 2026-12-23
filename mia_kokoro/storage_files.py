# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The file backend of the Storage layer.

Stage 0 of deploy/REQUIREMENTS_DB.md: the default, no database, no new dependency.

One JSON file per record, <root>/<table>/<quoted id>.json, holding the list of its
versions. The id is quoted so that an id with a slash or a dot cannot leave its
folder. A file is replaced atomically and durably (REQ-SLY-023): written to a
temporary file that is flushed to disk, renamed, then the folder is flushed, so
after a power cut a record file is either the old one or the complete new one.

Beyond IF-102, for the sync of G-V4.GRAPHSTORE.TRANSFER only: cut (a record cut
back to a version, REQ-SLY-038) and put_file (a plain file below the root, e.g. the
aside file of REQ-SLY-026).

Notices (D-1020, REQ-KOK-014): the backends built on one folder in one process
share an in-process notice bus, so an agent's Storage hears a write another agent's
Storage makes there; `publish` and `listen` are the calls of the database backend's
channel (storage.Storage uses both). Another process is not reached.

A set of files carries its format in <root>/mia-store.json, {"format": 1}
(REQ-SLY-032): every write into a set without one writes it first, durably. A set
whose marker names a later format is not opened, so an older MIA never writes into
a set it cannot read completely (REQ-SLY-035). A set without a marker is read as
format 1 (REQ-SLY-033); graph_store_transfer refuses such a set when it holds old
unscoped IDs (REQ-SLY-034).
"""

import contextlib
import json
import logging
import os
import tempfile
import threading
import weakref
from collections.abc import Callable
from typing import cast
from urllib.parse import quote, unquote

from .json_types import Json
from .storage import StorageError
from .storage_files_constants import ENCODING, FORMAT, MARKER, RECORD_SUFFIX

log = logging.getLogger("storage_files")

# the names of the constants stay reachable here
__all__ = ["FORMAT", "MARKER", "FileBackend", "NoticeBus", "bus_of"]

Listener = Callable[[Json], None]


class NoticeBus:
    """The listeners of the backends on one folder.

    callback(event) is called on the thread of the writer; one failing listener does
    not stop the others.
    """

    def __init__(self) -> None:
        """Make a bus without listeners."""
        self._lock = threading.Lock()
        self._callbacks: list[Listener] = []

    def listen(self, callback: Listener) -> None:
        """Add a listener."""
        with self._lock:
            self._callbacks.append(callback)

    def publish(self, event: Json) -> None:
        """Hand a copy of the event to every listener."""
        with self._lock:
            callbacks = list(self._callbacks)
        for callback in callbacks:
            try:
                callback(dict(event))
            except Exception:
                log.exception("a listener of the notice bus failed")


# real folder -> its bus; it lives while a backend on the folder does, so a folder
# that is gone leaves nothing behind
_BUSES: weakref.WeakValueDictionary[str, NoticeBus] = weakref.WeakValueDictionary()
_BUSES_LOCK = threading.Lock()


def bus_of(root: str) -> NoticeBus:
    """The bus of a folder; the same one for every backend on it."""
    key = os.path.realpath(root)
    with _BUSES_LOCK:
        bus = _BUSES.get(key)
        if bus is None:
            bus = _BUSES[key] = NoticeBus()
        return bus


class FileBackend:
    """One JSON file per record below a root folder."""

    def __init__(self, root: str, marker: str = MARKER) -> None:
        """Open the set of files in `root`; a later format than ours is refused.

        `marker` is the name of the format marker file (the setting `store_name`).
        """
        self.root = root
        self.marker = marker
        self.bus = bus_of(root)
        found = self.format()
        if found is not None and found > FORMAT:
            raise StorageError("format", detail={"found": found, "known": FORMAT})

    def listen(self, callback: Listener) -> None:
        """Call callback(event) for every notice of any backend on this folder.

        The own notices come too (the Storage tells them apart by its origin).
        """
        self.bus.listen(callback)

    def publish(self, event: Json) -> None:
        """Tell the backends on this folder."""
        self.bus.publish(event)

    def format(self) -> int | None:
        """The format the set's marker names, None for a set without one."""
        try:
            with open(
                os.path.join(self.root, self.marker), encoding=ENCODING
            ) as handle:
                return json.load(handle).get("format")
        except FileNotFoundError:
            return None

    def _mark(self) -> None:
        """Write the marker into a set that has none (REQ-SLY-032).

        Called before the first write of a record or file.
        """
        marker = os.path.join(self.root, self.marker)
        if not os.path.exists(marker):
            self._replace(marker, json.dumps({"format": FORMAT}))

    def _folder(self, table: str) -> str:
        return os.path.join(self.root, table)

    def _path(self, table: str, record_id: str) -> str:
        name = quote(record_id, safe="") + RECORD_SUFFIX
        return os.path.join(self._folder(table), name)

    def versions(self, table: str, record_id: str) -> list[Json]:
        """The entries of a record, oldest first; none if the record is not there."""
        try:
            with open(self._path(table, record_id), encoding=ENCODING) as handle:
                return json.load(handle)
        except FileNotFoundError:
            return []

    def append(self, table: str, record_id: str, entry: Json) -> None:
        """Add an entry to a record."""
        self._mark()
        old = self.versions(table, record_id)
        # a hand-edited file may hold anything, whatever the type says
        if not isinstance(cast("object", old), list):
            raise TypeError(f"the record {table}/{record_id} does not hold a list")
        entries = [*old, entry]
        self._replace(
            self._path(table, record_id), json.dumps(entries, ensure_ascii=False)
        )

    def cut(self, table: str, record_id: str, version: int) -> None:
        """Keep the versions 1 to `version`.

        A record without versions above it is not written, one cut to 0 is gone.
        """
        entries = self.versions(table, record_id)
        if len(entries) <= version:
            return
        self._mark()
        if version == 0:
            self.remove(table, record_id)
            return
        self._replace(
            self._path(table, record_id),
            json.dumps(entries[:version], ensure_ascii=False),
        )

    def put_file(self, path: str, text: str) -> None:
        """Write text durably to `path`, relative to the root."""
        self._mark()
        self._replace(os.path.join(self.root, path), text)

    @staticmethod
    def _replace(path: str, text: str) -> None:
        folder = os.path.dirname(path)
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding=ENCODING) as handle:
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp, path)
        except BaseException:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise
        folder_fd = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(folder_fd)
        finally:
            os.close(folder_fd)

    def ids(self, table: str) -> list[str]:
        """The ids of the records of a table."""
        try:
            names = os.listdir(self._folder(table))
        except FileNotFoundError:
            return []
        suffix = len(RECORD_SUFFIX)
        return [unquote(n[:-suffix]) for n in names if n.endswith(RECORD_SUFFIX)]

    def remove(self, table: str, record_id: str) -> None:
        """Delete a record; one that is not there is no error."""
        with contextlib.suppress(FileNotFoundError):
            os.remove(self._path(table, record_id))

    def close(self) -> None:
        """Release nothing: every backend can be closed, so callers need not know."""
