"""
Acceptance tests of the move, the trial, the removal, the snapshots and the review seed when the library and the stored graphs are kept in two
stores (amendment A-243, D-575): TC-WFM-218 and TC-WFM-219 (REQ-WFM-229 to 233).

An installation with "store": "database" keeps the library (the old rows `workflows` and `context_graphs`, the snapshots) on the files store
`data/db` and the stored graphs in PostgreSQL (web_app: `_votes_store` and `_live_store`). Here the library store is a new files store and the
graph store a throw-away PostgreSQL 16 (TR-MIGRATION-005; skipped visibly where podman, the image or psycopg 3 is missing). Every store lies in a
new temporary folder or a throw-away database (TR-MIGRATION-011).
Red until graph_migration.py, workflow_library.py and review_entry.py take the graph store.

Run with: python tests/acceptance/test_migration_two_stores.py
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                     # noqa: E402
import graph_migration                                       # noqa: E402
from core_stores import fixture_graph, fresh_backend, stop_database   # noqa: E402
from transfer_stores import entries                          # noqa: E402
import migration_stores as ms                                # noqa: E402
import review_entry                                          # noqa: E402
from graph_model import GraphModel                           # noqa: E402
from storage import Storage                                  # noqa: E402
from storage_files import FileBackend                        # noqa: E402
from workflow_library import WorkflowLibrary                 # noqa: E402

OWNER = "anna"
GRAPH_GROUP = ("graphs", "graph_nodes", "graph_edges", "context_nodes", "context_edges", "graph_changes")


def tearDownModule():
    stop_database()


def temporary(test, prefix):
    path = tempfile.mkdtemp(prefix=prefix)
    test.addCleanup(shutil.rmtree, path, True)
    ms.assert_throw_away(test, path)
    return path


class TwoStores(unittest.TestCase):
    def setUp(self):
        # Given (every check): the library store, a new files store; the graph store, a throw-away PostgreSQL 16
        self.library = fresh_backend("files", self)
        self.graphs = fresh_backend("postgres", self)
        ms.assert_throw_away(self, self.library, self.graphs)

    def versions(self, backend, graph_id):
        return [v["version"] for v in GraphModel(Storage(backend)).graph_versions(graph_id)]


class MoveAcrossStores(TwoStores):
    @mark.req("REQ-WFM-229", "REQ-WFM-230", "REQ-WFM-231")
    def test_the_move_reads_the_library_store_and_saves_into_the_graph_store(self):
        """TC-WFM-218: old review and ctx and the derived document of verify_claim in the library store, verify.single@1 in the graph store: the
        trial leaves both stores as they were; the real move saves review and ctx with their migrate records into the graph store only, with the
        fingerprint of the library store's old rows; the removal then removes the old rows of the library store and leaves the graph store as it was.

        Example: graphs of the graph store [ctx, review, verify.single@1]; graphs of the library store []; removed [[context_graphs, ctx], [workflows, review], [workflows, verify_claim]].
        """
        # Given: the old rows in the library store, the imported verify.single@1 in the graph store
        ms.review_store(self.library)
        ms.write_old(self.library, "context_graphs", "ctx", ms.CTX_DOC, "owner", ms.STAMPS[1])
        ms.write_old(self.library, "workflows", "verify_claim", ms.derived_document("verify_claim", "verify.single@1"), "sync", ms.STAMPS[1])
        ms.stored(self.graphs, fixture_graph("verify.single@1"), "import")
        rows = ms.old_rows(self.library)
        fingerprint = ms.sha256(ms.canonical(rows))
        before = (entries(self.library), entries(self.graphs))
        # When: the trial runs on both stores
        trial, copy = graph_migration.trial(self.library, graph_backend=self.graphs)
        self.addCleanup(shutil.rmtree, copy, True)
        ms.assert_throw_away(self, copy)
        # Then: both stores are as before; the throw-away store holds the moved review and the imported graph
        self.assertEqual((entries(self.library), entries(self.graphs)), before)
        self.assertEqual((trial["kind"], trial["fingerprint"], sorted(FileBackend(copy).ids("graphs"))), ("trial", fingerprint, ["ctx", "review", "verify.single@1"]))
        # When: the real move runs
        real = graph_migration.real_move(Storage(self.library), graphs=Storage(self.graphs))
        # Then: review and ctx are stored graphs of the graph store with their migrate records; the library store holds no graph record
        self.assertEqual((real["moved"], real["fingerprint"]), (True, fingerprint))
        self.assertEqual(sorted(self.graphs.ids("graphs")), ["ctx", "review", "verify.single@1"])
        self.assertEqual(sorted(self.graphs.ids("graph_changes")), ["ctx/1", "review/1"])
        self.assertEqual({t: self.library.ids(t) for t in GRAPH_GROUP}, {t: [] for t in GRAPH_GROUP})
        self.assertEqual(real["derived"], [{"document": "verify_claim", "skill": "verify_claim", "graph": "verify.single@1"}])
        # And: the old rows of the library store are unchanged
        self.assertEqual(ms.old_rows(self.library), rows)
        # When: the owner removes the old rows with the real report
        stored = entries(self.graphs)
        report_path, _ = graph_migration.write_report(real, temporary(self, "reports-"))
        answer = graph_migration.remove_old_rows(Storage(self.library), report_path, temporary(self, "archive-"))
        # Then: the old rows of the library store are gone and the graph store is as it was
        self.assertEqual(sorted(answer["removed"]), [["context_graphs", "ctx"], ["workflows", "review"], ["workflows", "verify_claim"]])
        self.assertEqual((self.library.ids("workflows"), self.library.ids("context_graphs")), ([], []))
        self.assertEqual(entries(self.graphs), stored)


class LibraryAcrossStores(TwoStores):
    @mark.req("REQ-WFM-232", "REQ-WFM-233")
    def test_snapshots_and_the_review_seed_use_the_graph_store(self):
        """TC-WFM-219: with the library on the files store and the stored graphs in the database, a snapshot names g1 of the graph store, a restore
        saves the named content as a new version there; the review seed saves stored review into the graph store, and none when the library store
        holds the old row.

        Example: snapshot items [{graphs, g1, 2}]; g1 versions [1, 2, 3, 4] in the graph store, record g1/4 kind restore; seed True, then a store with old review: False.
        """
        # Given: g1 in two versions in the graph store; the library on the files store, naming the graph store
        for text in ("one", "two"):
            ms.stored(self.graphs, ms.simple_graph("g1", text))
        lib = WorkflowLibrary(Storage(self.library), is_owner=lambda account: account == OWNER, graphs=Storage(self.graphs))
        # When: the owner takes s, g1 gets version 3, and s is restored
        lib.snapshot("s", OWNER)
        items = lib.read_snapshot("s")["items"]
        ms.stored(self.graphs, ms.simple_graph("g1", "three"))
        lib.restore_snapshot("s", OWNER)
        # Then: s names g1 with version 2; g1 version 4 in the graph store has the content of version 2 and a restore record; no graph in the library store
        self.assertEqual([i for i in items if i["kind"] == "graphs"], [{"kind": "graphs", "id": "g1", "version": 2}])
        self.assertEqual(self.versions(self.graphs, "g1"), [1, 2, 3, 4])
        model = GraphModel(Storage(self.graphs))
        self.assertEqual(ms.content(model.read_graph("g1", 4)), ms.content(model.read_graph("g1", 2)))
        self.assertEqual(Storage(self.graphs).get("graph_changes", "g1/4")["doc"]["kind"], "restore")
        self.assertEqual({t: self.library.ids(t) for t in GRAPH_GROUP}, {t: [] for t in GRAPH_GROUP})
        # When: the review seed runs on these stores, and on a library store that holds the old review
        seeded = review_entry.ensure_review_graph(Storage(self.library), graphs=Storage(self.graphs))
        old = ms.review_store(fresh_backend("files", self))
        other = fresh_backend("postgres", self)
        kept = review_entry.ensure_review_graph(Storage(old), graphs=Storage(other))
        # Then: review version 1 is in the graph store and not in the library store; with the old row nothing is seeded
        self.assertEqual((seeded, self.versions(self.graphs, "review"), self.library.ids("graphs")), (True, [1], []))
        self.assertEqual((kept, other.ids("graphs")), (False, []))


if __name__ == "__main__":
    unittest.main()
