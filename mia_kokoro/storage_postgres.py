# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The PostgreSQL backend of the Storage layer.

REQ-SLY-001, REQ-SLY-002, REQ-SLY-003, REQ-SLY-006: the same entries as the file
backend, shared by several instances. Needs psycopg 3 (requirements-db.txt); it is
imported only when the storage is `postgres`, so a file-only installation needs no
database driver.

  - the schema is the numbered SQL files in deploy/db/, applied once each at start
    (table schema_version)
  - two instances writing the same version number: the primary key lets one win, the
    other gets a conflict and may read and retry
  - notices go through LISTEN/NOTIFY on the channel mia_changes; publish() sends,
    listen() receives on a connection of its own, so every instance hears every
    write, its own included
"""

import json
import logging
import os
import threading
from collections.abc import Callable, Iterator
from typing import Any, LiteralString, cast

import psycopg

from .json_types import Json
from .storage import StorageError
from .storage_postgres_constants import (
    CHANNEL,
    LISTENER_WAIT_S,
    NOTICE_POLL_S,
    RECONNECT_S,
    SCHEMA_DIR,
)

log = logging.getLogger("storage")

# the names of the constants stay reachable here
__all__ = ["CHANNEL", "RECONNECT_S", "SCHEMA_DIR", "PostgresBackend"]

Listener = Callable[[Json], None]


def _pending_files(schema_dir: str, done: set[Any]) -> Iterator[str]:
    """The SQL files of the schema not applied yet, in the order of their names."""
    for name in sorted(os.listdir(schema_dir)):
        number = int(name.split("_")[0]) if name.endswith(".sql") else None
        if number is not None and number not in done:
            yield name


class PostgresBackend:
    """The entries of the Storage layer in one table of a PostgreSQL database."""

    def __init__(self, url: str, schema_dir: str = SCHEMA_DIR) -> None:
        """Connect to `url`, apply the schema files of `schema_dir` not yet applied."""
        self.url = url
        self._conn: psycopg.Connection[Any] = psycopg.connect(url, autocommit=True)
        self._lock = threading.Lock()  # one connection, used by one thread at a time
        self._stop = threading.Event()
        self._listener: threading.Thread | None = None
        self._apply_schema(schema_dir)

    def _applied_versions(self) -> set[Any]:
        """The numbers of the schema files applied already. Called under self._lock."""
        row = self._conn.execute("SELECT to_regclass('schema_version')").fetchone()
        if not (row and row[0]):
            return set()
        cursor = self._conn.execute("SELECT version FROM schema_version")
        return {found[0] for found in cursor}

    def _apply_schema(self, schema_dir: str) -> None:
        with self._lock:
            done = self._applied_versions()
            for name in _pending_files(schema_dir, done):
                path = os.path.join(schema_dir, name)
                with open(path, encoding="utf-8") as handle:
                    # the schema files are the repository's own SQL, not input
                    self._conn.execute(cast(LiteralString, handle.read()))

    def _connection(self) -> psycopg.Connection[Any]:
        """The open connection.

        One the server dropped (a restart of the database) is opened again here, so
        the call after the failed one answers (V-3, REQ-API-050). The failed call
        itself is not repeated: a write is never sent twice. Called under self._lock.
        """
        if self._conn.closed:
            self._conn = psycopg.connect(self.url, autocommit=True)
        return self._conn

    def _query(self, sql: LiteralString, params: tuple[Any, ...] = ()) -> list[Any]:
        with self._lock:
            cursor = self._connection().execute(sql, params)
            return cursor.fetchall() if cursor.description else []

    def versions(self, table: str, record_id: str) -> list[Json]:
        """The entries of a record, oldest first."""
        rows = self._query(
            "SELECT version, author, time, doc FROM records"
            " WHERE tbl = %s AND id = %s ORDER BY version",
            (table, record_id),
        )
        return [
            {"id": record_id, "version": v, "author": a, "time": t, "doc": d}
            for v, a, t, d in rows
        ]

    def append(self, table: str, record_id: str, entry: Json) -> None:
        """Add an entry; a version number that is taken is a conflict."""
        try:
            with self._lock:
                self._connection().execute(
                    "INSERT INTO records (tbl, id, version, author, time, doc)"
                    " VALUES (%s, %s, %s, %s, %s, %s::jsonb)",
                    (
                        table,
                        record_id,
                        entry["version"],
                        entry["author"],
                        entry["time"],
                        json.dumps(entry["doc"], ensure_ascii=False),
                    ),
                )
        except psycopg.errors.UniqueViolation:
            current = len(self.versions(table, record_id))
            raise StorageError("conflict", detail={"current": current}) from None

    def ids(self, table: str) -> list[str]:
        """The ids of the records of a table."""
        rows = self._query("SELECT DISTINCT id FROM records WHERE tbl = %s", (table,))
        return [row[0] for row in rows]

    def remove(self, table: str, record_id: str) -> None:
        """Delete a record with all its versions."""
        self._query(
            "DELETE FROM records WHERE tbl = %s AND id = %s RETURNING 1",
            (table, record_id),
        )

    def cut(self, table: str, record_id: str, version: int) -> None:
        """Keep the versions 1 to `version` in one statement (REQ-SLY-038).

        Only the sync of a copy uses it, never through IF-102.
        """
        self._query(
            "DELETE FROM records WHERE tbl = %s AND id = %s AND version > %s"
            " RETURNING 1",
            (table, record_id, version),
        )

    def publish(self, event: Json) -> None:
        """Tell every instance, this one included."""
        self._query("SELECT pg_notify(%s, %s)", (CHANNEL, json.dumps(event)))

    def listen(self, callback: Listener) -> None:
        """Call callback(event) for every notice of any instance, on its own thread."""
        if self._listener:
            return
        ready = threading.Event()
        self._listener = threading.Thread(
            target=self._listen,
            args=(callback, ready),
            daemon=True,
            name="storage-listen",
        )
        self._listener.start()
        ready.wait(LISTENER_WAIT_S)

    def _listen(self, callback: Listener, ready: threading.Event) -> None:
        """Listen until close().

        A connection the server drops (a restart of the database) is opened again
        after a pause, so the instance keeps hearing the others (F2); the notices
        sent in that gap are lost.
        """
        while not self._stop.is_set():
            try:
                self._listen_once(callback, ready)
            except psycopg.OperationalError:
                self._stop.wait(RECONNECT_S)

    def _listen_once(self, callback: Listener, ready: threading.Event) -> None:
        with psycopg.connect(self.url, autocommit=True) as connection:
            connection.execute("LISTEN " + CHANNEL)
            ready.set()
            while not self._stop.is_set():
                for notice in connection.notifies(timeout=NOTICE_POLL_S):
                    self._hear(callback, notice.payload)

    @staticmethod
    def _hear(callback: Listener, payload: str) -> None:
        try:
            callback(json.loads(payload))
        except Exception:
            # anyone may notify on the channel: a bad notice must not end the listener
            log.exception("a notice on %s failed: %.200s", CHANNEL, payload)

    def close(self) -> None:
        """Stop the listener and close the connection."""
        self._stop.set()
        if self._listener:
            self._listener.join(LISTENER_WAIT_S)
        self._conn.close()
