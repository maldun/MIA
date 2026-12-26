"""MIA's web_app with `store: database` while the database does not answer (V-3 of G-V4.VIEW's verification, handed to TRANSFER; REQ-API-021,
REQ-API-050): the start goes on, the store answer says the store does not answer, the graph routes answer 503 `store_unreachable`.
Runs MIA's real web_app from a copy of the checkout in a separate process (tests/helpers/web_app_probe.py).
WritesWithACopy (G-V4.EDITPLUS T-02; REQ-API-102 to 104): the v2 provider graph_api_v2.create_app with a files copy and a files live store,
the move into the copy replaced where a case needs it.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_web_app_live_store.py"""
import os
import socket
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))
from markers import mark                                           # noqa: E402
from web_app_probe import WebAppProbe, checkout_with, last_json    # noqa: E402
import core_stores                                                 # noqa: E402
import editplus_stores as es                                       # noqa: E402

ORIGIN = "http://localhost"
MULTI = "/api/v2/graphs/cp2.multi"

ASK = """
accounts.create(wa._account_store, "anna", "pw-anna-1", "tests")
web = wa.app.test_client()
out = {"login": web.post("/api/login", json={"user": "anna", "password": "pw-anna-1"}).status_code}
for path in ("/api/v2/store", "/api/v2/graphs"):
    answer = web.get(path)
    out[path] = [answer.status_code, answer.get_json(silent=True)]
print(json.dumps(out))
"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class DatabaseDownAtStart(unittest.TestCase):

    @mark.req("REQ-API-021", "REQ-API-050")
    def test_mia_starts_and_answers_store_unreachable(self):
        """Example: store database at 127.0.0.1:<free port>, no copy -> the import works; /store says reachable false; /graphs 503."""
        try:
            import psycopg  # noqa: F401
        except ImportError:
            self.skipTest("psycopg 3 is missing (requirements-db.txt)")
        # Given: MIA configured for a database nobody answers, no copy
        folder = checkout_with({"accounts_enabled": True, "store": "database"}, drop=("store", "copy", "autosync"))
        url = "postgresql://mia@127.0.0.1:%d/mia?connect_timeout=3" % free_port()
        # When: web_app is imported and the store and the list are asked
        done = WebAppProbe.run(folder, ASK, env={"MIA_DATABASE_URL": url})
        # Then: it started, and both answers say the store does not answer
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        out = last_json(done)
        self.assertEqual(out["login"], 200)
        self.assertEqual(out["/api/v2/store"], [200, {"store": "database", "reachable": False, "shown": "live", "live_reachable": False,
                                                      "lag": {"graphs": 0, "since": None}}])
        self.assertEqual(out["/api/v2/graphs"][0], 503)
        self.assertEqual(out["/api/v2/graphs"][1]["error"], "store_unreachable")


class WritesWithACopy(unittest.TestCase):
    """create_app on a files copy whose writes go to a files live store (AC-006 with plan.b: live cp2.multi at 6, copy at 4)"""

    def provider(self, live_folder=None, log=None):
        import accounts
        import graph_api_v2
        from mia_storage import Storage
        from storage_files import FileBackend
        live, copy_folder = es.copy_store(self)
        accounts_store = Storage(core_stores.fresh_backend("files", self))
        accounts.create(accounts_store, "owner", "pw-owner", "tests")
        folder = live if live_folder is None else live_folder
        extra = {} if log is None else {"log": log}
        app = graph_api_v2.create_app(FileBackend(copy_folder), accounts_store, "files", (ORIGIN,), live=lambda: FileBackend(folder), **extra)
        client = app.test_client()
        client.post("/api/login", json={"user": "owner", "password": "pw-owner"}, headers={"Origin": ORIGIN})
        return client, live, copy_folder

    def send(self, client, method, path, body=None):
        answer = client.open(path, method=method, json=body, headers={"Origin": ORIGIN})
        return answer.status_code, answer.get_json(silent=True)

    @mark.req("REQ-API-102")
    def test_a_refused_write_moves_nothing(self):
        """Example: a save on version 5 while the live store is at 6 -> 409 conflict, no move called, no copy key."""
        # Given: a copy set, the move replaced by a stand-in that records its calls
        client, _, _ = self.provider()
        with mock.patch("graph_store_transfer.move_graph") as move:
            # When: the owner saves on an old version
            status, answer = self.send(client, "PUT", MULTI, {"graph": {"nodes": [], "edges": []}, "expected_version": 5})
        # Then: the refusal is answered as before, and nothing was moved
        self.assertEqual((status, answer.get("error")), (409, "conflict"), answer)
        self.assertNotIn("copy", answer)
        move.assert_not_called()

    @mark.req("REQ-API-103")
    def test_a_move_refused_by_the_copy_is_behind_and_logged(self):
        """Example: the move raises StorageError conflict -> 200 with copy "behind"; one log line names cp2.multi and the conflict."""
        from storage import StorageError
        # Given: a copy set, the move refused as for a copy with versions of its own
        lines = []
        client, _, _ = self.provider(log=lines.append)
        with mock.patch("graph_store_transfer.move_graph", side_effect=StorageError("conflict", detail={"graph": "cp2.multi"})):
            # When: the owner saves an arrangement
            status, answer = self.send(client, "PUT", MULTI + "/arrangement", {"positions": {"var.in": {"x": 1, "y": 2}}})
        # Then: the write is answered with copy "behind", and the log says which graph and why
        self.assertEqual((status, answer.get("copy")), (200, "behind"), answer)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("cp2.multi", lines[0])
        self.assertIn("own versions", lines[0])

    @mark.req("REQ-API-104")
    def test_a_missing_live_folder_is_not_reachable(self):
        """Example: the live store's folder does not exist -> route 2 live_reachable false; a save 503 store_unreachable, the folder not made."""
        # Given: a copy set, the live store a folder that does not exist
        missing = os.path.join(es.new_folder(self, "editplus-none-"), "gone")
        client, _, _ = self.provider(live_folder=missing)
        # When: the store is asked and an arrangement saved
        store = self.send(client, "GET", "/api/v2/store")[1]
        status, answer = self.send(client, "PUT", MULTI + "/arrangement", {"positions": {"var.in": {"x": 1, "y": 2}}})
        # Then: the live store counts as not answering, and nothing is written
        self.assertFalse(store["live_reachable"], store)
        self.assertEqual((status, answer.get("error")), (503, "store_unreachable"), answer)
        self.assertFalse(os.path.exists(missing))


STORES = """
lib = wa._workflow_library
print(json.dumps({"graphs_in_live_store": lib.graph_storage.backend is wa._live_store, "library_on_files": lib.storage is wa._votes_store}))
"""


class LibraryAndGraphStores(unittest.TestCase):

    @mark.req("REQ-WFM-232", "REQ-WFM-233")
    def test_with_a_database_the_library_names_the_live_store_for_its_graphs(self):
        """A-243: store database (nobody answers) -> the library stays on the files store, its graph store is the live store; nothing is opened at start.

        Example: {"graphs_in_live_store": true, "library_on_files": true}
        """
        try:
            import psycopg  # noqa: F401
        except ImportError:
            self.skipTest("psycopg 3 is missing (requirements-db.txt)")
        # Given: MIA configured for a database nobody answers
        folder = checkout_with({"accounts_enabled": True, "store": "database"}, drop=("store", "copy", "autosync"))
        url = "postgresql://mia@127.0.0.1:%d/mia?connect_timeout=3" % free_port()
        # When: web_app is imported and the library's stores are asked
        done = WebAppProbe.run(folder, STORES, env={"MIA_DATABASE_URL": url})
        # Then: the library is on files and names the live store for the stored graphs
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        self.assertEqual(last_json(done), {"graphs_in_live_store": True, "library_on_files": True})

    def test_on_files_the_library_keeps_one_store(self):
        """A-243: without a store setting the graph store is the library's own Storage. Example: graph_storage is storage -> true"""
        # Given: MIA without a store setting
        folder = checkout_with({"accounts_enabled": True}, drop=("store", "copy", "autosync"))
        # When: web_app is imported
        done = WebAppProbe.run(folder, "print(json.dumps({'one': wa._workflow_library.graph_storage is wa._workflow_library.storage}))")
        # Then: one Storage for both
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        self.assertEqual(last_json(done), {"one": True})


if __name__ == "__main__":
    unittest.main()
