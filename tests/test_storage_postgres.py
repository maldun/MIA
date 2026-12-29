"""The Storage layer on PostgreSQL (N-3.1 T-06): the behaviour tests of the file backend run unchanged on a throwaway postgres:16 container (data on tmpfs),
plus the shared-database cases: notices between two instances (TC-SLY-006) and the move between files and database (TC-SLY-007).
Skipped, never weakened, where podman, the image or psycopg is missing. Run with the python that has psycopg:  python tests/test_storage_postgres.py"""
import contextlib
import io
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))

from markers import mark                                  # noqa: E402
from mia_storage import Storage                 # noqa: E402
from storage import StorageError
from storage_files import FileBackend                     # noqa: E402
from test_storage import StorageBehaviour, LOOKUP         # noqa: E402
from test_storage_copy import tree                        # noqa: E402

try:
    import psycopg
    from storage_postgres import PostgresBackend
    SKIP = None
except ImportError:
    psycopg, SKIP = None, "psycopg 3 is not installed (requirements-db.txt)"

IMAGE = "docker.io/library/postgres:16"
NAME = "mia-test-postgres-%d" % os.getpid()


def podman(*args):
    return subprocess.run(["podman", *args], capture_output=True, text=True)


def start_database():
    """Returns the connection URL of a fresh database, or raises unittest.SkipTest."""
    if SKIP:
        raise unittest.SkipTest(SKIP)
    if shutil.which("podman") is None:
        raise unittest.SkipTest("podman is not available")
    if podman("image", "exists", IMAGE).returncode != 0 and podman("pull", "-q", IMAGE).returncode != 0:
        raise unittest.SkipTest("the image %s cannot be pulled" % IMAGE)
    run = podman("run", "-d", "--rm", "--name", NAME, "-e", "POSTGRES_PASSWORD=test", "--tmpfs", "/var/lib/postgresql/data", "-p", "127.0.0.1::5432", IMAGE)
    if run.returncode != 0:
        raise unittest.SkipTest("the database container does not start: " + run.stderr.strip()[:100])
    port = podman("port", NAME, "5432").stdout.strip().rsplit(":", 1)[-1]
    url = "postgresql://postgres:test@127.0.0.1:%s/postgres" % port
    for _ in range(60):
        try:
            psycopg.connect(url, connect_timeout=2).close()
            return url
        except psycopg.OperationalError:
            time.sleep(0.5)
    podman("rm", "-f", NAME)
    raise unittest.SkipTest("the database did not become ready in 30 s")


def stop_database():
    podman("rm", "-f", NAME)


class PostgresStorage(StorageBehaviour, unittest.TestCase):
    """TC-SLY-002, -003, -004 and the IF-102 errors on PostgreSQL: the same tests as the file backend."""

    @classmethod
    def setUpClass(cls):
        cls.url = start_database()
        cls.addClassCleanup(stop_database)

    def new_backend(self, label):
        previous = getattr(self, "_previous", None)
        if previous and label != "main":            # the seed test asks for 500 stores one after the other: one connection at a time
            previous.close()
        backend = PostgresBackend(self.url)
        backend._query("TRUNCATE records")
        self._previous = backend
        self.addCleanup(backend.close)
        return backend

    def reopen(self):
        backend = PostgresBackend(self.url)
        self.addCleanup(backend.close)
        return backend

    def test_a_node_with_an_extra_field_is_refused_and_not_stored(self):
        """F-13(b), REQ-GTB-022 on PostgreSQL: the record check runs before the write, whatever the backend.

        Example: {"type": "data", "foo": 1} -> invalid, schema_break, "foo"; the table stays empty.
        """
        # Given/When
        with self.assertRaises(StorageError) as caught:
            self.store.put("graph_nodes", "g/n1", {"id": "g/n1", "data": {"type": "data", "foo": 1}}, "anna")
        # Then
        self.assertEqual((caught.exception.code, caught.exception.rule, caught.exception.detail), ("invalid", "schema_break", "foo"))
        self.assertEqual(list(self.store.ids("graph_nodes")), [])

    @mark.req("REQ-SLY-038")
    def test_a_record_cut_back_to_version_2_lists_versions_1_and_2(self):
        """cut keeps the versions 1 to n unchanged, deletes the ones above, and touches no other record; cut to 0 leaves no record.

        Example: sample.code at versions 1..4, cut to 2 -> versions [1, 2]; other.code keeps 1..3; other.code cut to 0 -> ids [sample.code].
        """
        # Given: two records with four and three versions
        backend = self._previous
        for record_id, n in (("sample.code", 4), ("other.code", 3)):
            for version in range(1, n + 1):
                backend.append("graphs", record_id, {"id": record_id, "version": version, "author": "ann",
                                                     "time": "2026-11-23T10:00:0%dZ" % version, "doc": {"text": "v%d" % version}})
        before = backend.versions("graphs", "sample.code")
        # When: one is cut back to version 2
        backend.cut("graphs", "sample.code", 2)
        # Then: it lists versions 1 and 2 as they were; the other record is untouched
        self.assertEqual(backend.versions("graphs", "sample.code"), before[:2])
        self.assertEqual([e["version"] for e in backend.versions("graphs", "other.code")], [1, 2, 3])
        # When: the other is cut back to version 0
        backend.cut("graphs", "other.code", 0)
        # Then: it is gone
        self.assertEqual(backend.ids("graphs"), ["sample.code"])


class SharedDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.url = start_database()
        cls.addClassCleanup(stop_database)

    def setUp(self):
        self.first, self.second = PostgresBackend(self.url), PostgresBackend(self.url)
        self.first._query("TRUNCATE records")
        self.addCleanup(self.first.close)
        self.addCleanup(self.second.close)
        self.a, self.b = Storage(self.first), Storage(self.second)

    @mark.req("REQ-SLY-006")
    def test_a_write_on_one_connection_is_heard_on_the_other_within_2_s(self):
        """TC-SLY-006 (PostgreSQL): 20 writes on the first instance; the second hears each once with table, id, version and author; median and maximum at most 2 s."""
        heard, delays = [], []
        started = {}

        def on_event(event):
            heard.append(event)
            delays.append(time.perf_counter() - started[event["version"]])
        self.b.subscribe("tasks", on_event)
        for n in range(1, 21):
            started[n] = time.perf_counter()
            self.a.put("tasks", "t", {"text": str(n)}, "anna")
            deadline = time.time() + 2.5
            while len(heard) < n and time.time() < deadline:
                time.sleep(0.01)
        self.assertEqual([e["version"] for e in heard], list(range(1, 21)))
        self.assertEqual(heard[0], {"table": "tasks", "id": "t", "version": 1, "author": "anna"})
        self.assertLessEqual(statistics.median(delays), 2)
        self.assertLessEqual(max(delays), 2)

    @mark.req("REQ-SLY-006")
    def test_nothing_arrives_after_unsubscribe_and_other_tables_are_not_heard(self):
        heard = []
        stop = self.b.subscribe("tasks", heard.append)
        self.a.put("memos", "m", {"text": "other table"}, "anna")
        time.sleep(0.5)
        self.assertEqual(heard, [])
        stop()
        self.a.put("tasks", "t", {"text": "x"}, "anna")
        time.sleep(0.5)
        self.assertEqual(heard, [])

    @mark.req("REQ-SLY-006")
    def test_a_raising_subscriber_does_not_end_the_listener(self):
        """Finding F2: the listener thread of an instance survives a subscriber that raises.
        Example: on the second instance [raises, records]; three writes on the first; the recording subscriber hears versions 1, 2, 3."""
        # Given: a raising and a recording subscriber on the second instance
        heard = []
        self.b.subscribe("tasks", lambda event: 1 / 0)
        self.b.subscribe("tasks", heard.append)
        # When: three writes on the first instance
        with self.assertLogs("storage", "ERROR"):
            for n in range(3):
                self.a.put("tasks", "t", {"text": str(n)}, "anna")
            deadline = time.time() + 2
            while len(heard) < 3 and time.time() < deadline:
                time.sleep(0.01)
        # Then: every notice arrived
        self.assertEqual([e["version"] for e in heard], [1, 2, 3])

    @mark.req("REQ-SLY-006")
    def test_a_bad_notice_on_the_channel_does_not_end_the_listener(self):
        """Finding R1 of the re-verification: anyone who reaches the database may notify on mia_changes; the listener logs a bad notice and goes on.
        Example: pg_notify('mia_changes', 'not json') and pg_notify('mia_changes', '{}'), then a write on the first instance is still heard."""
        # Given: the second instance listens, and two bad notices arrive on its channel
        heard = []
        self.b.subscribe("tasks", heard.append)
        with self.assertLogs("storage", "ERROR") as logged:
            for payload in ("not json", "{}"):
                self.first._query("SELECT pg_notify('mia_changes', %s)", (payload,))
            # When: a write on the first instance
            self.a.put("tasks", "t", {"text": "after"}, "anna")
            deadline = time.time() + 2
            while not heard and time.time() < deadline:
                time.sleep(0.01)
        # Then: both bad notices were logged, and the write was heard
        self.assertEqual(len([line for line in logged.output if "a notice on mia_changes failed" in line]), 2)
        self.assertEqual([(e["id"], e["version"]) for e in heard], [("t", 1)])

    @mark.req("REQ-SLY-006")
    def test_the_listener_connects_again_when_the_server_drops_it(self):
        """Finding F2: a dropped listening connection (a database restart) is opened again.
        Example: the server ends the LISTEN connection of the second instance; a write on the first is still heard within 5 s."""
        # Given: the second instance listens, and the server ends its listening connection
        heard = []
        self.b.subscribe("tasks", heard.append)
        self.first._query("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE query LIKE 'LISTEN%%' AND pid <> pg_backend_pid()")
        # When: writes on the first instance until one is heard
        deadline = time.time() + 5
        while not heard and time.time() < deadline:
            self.a.put("tasks", "t", {"text": "x"}, "anna")
            time.sleep(0.3)
        # Then: the second instance hears again
        self.assertTrue(heard)

    @mark.req("REQ-API-050", "REQ-API-021")
    def test_a_dropped_connection_is_opened_again_on_the_next_call(self):
        """V-3 of G-V4.VIEW's verification: a restart of the database left every call failing until MIA restarted.
        Example: the server ends the second instance's connection; one call may fail, the next one reads the record the first wrote."""
        # Given: a record, and the server ends the second instance's own connection (as a database restart does)
        self.a.put("tasks", "t", {"text": "x"}, "anna")
        pid = self.second._query("SELECT pg_backend_pid()")[0][0]
        self.first._query("SELECT pg_terminate_backend(%s)", (pid,))
        # When: the second instance is asked twice
        try:
            self.second.ids("tasks")
        except psycopg.OperationalError:
            pass                                   # the call that meets the dropped connection may fail; it is not repeated
        # Then: the next call answers again
        self.assertEqual(self.second.ids("tasks"), ["t"])

    @mark.req("REQ-SLY-006")
    def test_a_delete_on_one_instance_is_heard_on_the_other(self):
        """Finding F7, D-158: the delete notice goes through the channel like a write.
        Example: the first instance deletes memo "m"; the second hears {"table": "memos", "id": "m", "version": None, "author": "ben"} once."""
        # Given: a memo, and the second instance listening
        self.a.put("memos", "m", {"text": "x"}, "anna")
        heard = []
        self.b.subscribe("memos", heard.append)
        # When: the first instance deletes it
        self.a.delete("memos", "m", "ben")
        deadline = time.time() + 2
        while not heard and time.time() < deadline:
            time.sleep(0.01)
        time.sleep(0.3)
        # Then: one notice of the delete
        self.assertEqual(heard, [{"table": "memos", "id": "m", "version": None, "author": "ben"}])

    @mark.req("REQ-SLY-003")
    def test_two_instances_writing_the_same_record_never_share_a_version(self):
        """The primary key lets one writer win; the other gets a conflict and no version is written twice."""
        results, errors = [], []

        def write(store, n):
            try:
                results.append(store.put("tasks", "t", {"text": str(n)}, "anna")["version"])
            except StorageError as err:
                errors.append(err.code)
        threads = [threading.Thread(target=write, args=(store, n)) for n, store in enumerate([self.a, self.b] * 5)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(len(results) + len(errors), 10)
        self.assertEqual(sorted(results), sorted(set(results)))
        self.assertEqual(set(errors) - {"conflict"}, set())
        self.assertEqual([h["version"] for h in self.a.history("tasks", "t")], list(range(1, len(results) + 1)))

    @mark.req("REQ-SLY-007")
    def test_files_to_the_database_and_back_give_identical_files(self):
        """TC-SLY-007: the data folder moved with `migrate files-to-db` and back with `db-to-files` is identical file by file."""
        import migrate
        base = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, base, True)
        data, back = os.path.join(base, "data"), os.path.join(base, "back")
        files = Storage(FileBackend(data))
        files.put("workflows", "lookup", LOOKUP, "anna")
        files.put("workflows", "lookup", dict(LOOKUP, note="v2"), "ben")
        files.put("memos", "a/b", {"text": "Zoë\n✓"}, "anna")
        files.put("accounts", "anna", {"name": "anna", "hash": "h", "salt": "s"}, "owner")
        for argv in (["files-to-db", "--data", data], ["db-to-files", "--data", back]):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(migrate.main(argv + ["--database-url", self.url]), 0)
        self.assertEqual(tree(back), tree(data))

    @mark.req("REQ-SLY-001")
    def test_the_schema_is_applied_once_and_a_second_start_keeps_the_data(self):
        self.a.put("tasks", "t", {"text": "kept"}, "anna")
        again = PostgresBackend(self.url)
        self.addCleanup(again.close)
        self.assertEqual(Storage(again).get("tasks", "t")["doc"], {"text": "kept"})
        self.assertEqual(self.first._query("SELECT version FROM schema_version"), [(1,)])


if __name__ == "__main__":
    unittest.main()
