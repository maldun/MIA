"""
Acceptance tests of stored graphs in snapshots and of the review seed (groups SN and DW of G-V4.GRAPHSTORE.MIGRATION): TC-WFM-212 to TC-WFM-215
(REQ-WFM-222 to 226; OC-2), on the real WorkflowLibrary (IF-203 v4) over a new files store (TR-MIGRATION-011). Amendment A-244 (D-578, Verify
finding V-6): an old item whose table and ID no `migrate` entry names (a derived document) is skipped with a note in the answer, and a version the
move did not keep restores the stored version of the version before it (TC-WFM-214 (b)). Amendment A-245 (D-580, re-verify finding R-1): that
version is the one made from the greatest moved old version up to the item's, not the smallest (TC-WFM-214 (c); green on the code it was drafted
against, shown able to fail by its planted defect in fix-round/defects-a245.json, TR-MIGRATION-009).

A version that breaks a rule of today is written below the save path, through the backend itself (TR-MIGRATION-006); a snapshot record with a
chosen item order is written with Storage.put, as the library writes one. The old `review` is the extension's document (TR-MIGRATION-002).
Red until the snapshot task and graph_migration.py are built.

Run with: python tests/acceptance/test_migration_snapshots.py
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
from core_stores import fresh_backend                        # noqa: E402
from transfer_stores import entries                          # noqa: E402
import migration_stores as ms                                # noqa: E402
import review_entry                                          # noqa: E402
from graph_model import GraphModel                           # noqa: E402
from mia_agent import Storage                                  # noqa: E402
from workflow_library import WorkflowLibrary, WorkflowLibraryError   # noqa: E402

OWNER = "anna"
GRAPH_TABLES = ("graphs", "graph_nodes", "graph_edges", "graph_changes", "workflows", "context_graphs")


def temporary(test, prefix):
    path = tempfile.mkdtemp(prefix=prefix)
    test.addCleanup(shutil.rmtree, path, True)
    ms.assert_throw_away(test, path)
    return path


class SnapshotCase(unittest.TestCase):
    def setUp(self):
        self.backend = fresh_backend("files", self)
        ms.assert_throw_away(self, self.backend)
        self.storage = Storage(self.backend)
        self.lib = WorkflowLibrary(self.storage, is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})
        self.model = GraphModel(self.storage, OWNER)

    def versions(self, graph_id):
        return [v["version"] for v in self.model.graph_versions(graph_id)]

    def content(self, graph_id, version=None):
        return ms.content(self.model.read_graph(graph_id, version))

    def put_snapshot(self, name, items):
        """a snapshot record with exactly these items, as the library writes one (IF-302 v14)"""
        self.storage.put("snapshots", name, {"name": name, "time": 1.0, "author": OWNER, "items": items, "pins": {}, "format": 1}, OWNER)


class GraphItems(SnapshotCase):
    @mark.req("REQ-WFM-222", "REQ-WFM-223")
    def test_a_snapshot_names_the_stored_graphs_and_restores_them_as_new_versions(self):
        """TC-WFM-212: with review (3 versions) and verify.single@1 (1), snapshot s holds a graph item for each beside the library items; after two
        more saves of review the restore makes version 6 with the content of version 3 and one restore entry; verify.single@1 gets no version.

        Example: items {graphs, review, 3}, {graphs, verify.single@1, 1}; graph_changes review/6 = {kind: restore, from_version: 5, entries: [{op: restore, target: 3, ...}]}.
        """
        # Given: stored review in 3 versions, verify.single@1 in 1, and one skill record in the library
        for n in (1, 2, 3):
            ms.stored(self.backend, ms.simple_graph("review", "version %d" % n))
        ms.stored(self.backend, ms.fixture_at_commit("verify.single@1"), "import")
        self.lib.save("skills", "s", {"id": "s", "data": {"command": "s", "workflow_graph_id": "review", "context_graph_id": ""}}, OWNER)
        # When: the owner takes s, review is saved twice more, and the owner restores s
        self.lib.snapshot("s", OWNER)
        shot = self.lib.read_snapshot("s")
        for n in (4, 5):
            ms.stored(self.backend, ms.simple_graph("review", "version %d" % n))
        self.lib.restore_snapshot("s", OWNER)
        # Then: s holds the two graph items with their newest versions beside the library item
        graphs = sorted((i for i in shot["items"] if i["kind"] == "graphs"), key=lambda i: i["id"])
        self.assertEqual(graphs, [{"kind": "graphs", "id": "review", "version": 3}, {"kind": "graphs", "id": "verify.single@1", "version": 1}])
        self.assertEqual([i for i in shot["items"] if i["kind"] != "graphs"], [{"kind": "skills", "id": "s", "version": 1}])
        # And: review version 6 has the content of version 3 with one restore entry targeting 3; verify.single@1 has no new version
        self.assertEqual(self.versions("review"), [1, 2, 3, 4, 5, 6])
        self.assertEqual(self.content("review", 6), self.content("review", 3))
        self.assertEqual(self.storage.get("graph_changes", "review/6")["doc"],
                         {"graph": "review", "version": 6, "from_version": 5, "kind": "restore",
                          "entries": [{"n": 1, "op": "restore", "target": 3, "before": None, "after": None, "reason": "restore of s"}]})
        self.assertEqual(self.versions("verify.single@1"), [1])

    @mark.req("REQ-WFM-224")
    def test_a_restore_that_cannot_save_a_graph_changes_nothing(self):
        """TC-WFM-213: the snapshot's first graph item restores, its second names a version that breaks `cycle` today: the restore is refused naming
        that graph and the rule, the first graph's newest content is as before, `before restore of s` exists and no version is deleted.

        Example: WorkflowLibraryError("invalid", rule="cycle", detail={"graph": "second", "version": 2}).
        """
        # Given: `first` in two versions; `second` sound in version 1 and with a cycle in version 2 (below the save path); the snapshot s naming first@1, second@2
        for text in ("X", "Y"):
            ms.stored(self.backend, ms.simple_graph("first", text))
        ms.stored(self.backend, ms.simple_graph("second", "sound"))
        self.assertEqual(ms.plant_cycle_version(self.backend, "second"), 2)
        self.put_snapshot("s", [{"kind": "graphs", "id": "first", "version": 1}, {"kind": "graphs", "id": "second", "version": 2}])
        newest, before = self.content("first"), {g: self.versions(g) for g in ("first", "second")}
        # When: the owner restores s
        with self.assertRaises(WorkflowLibraryError) as refused:
            self.lib.restore_snapshot("s", OWNER)
        # Then: refused naming the graph, its version and the rule
        error = refused.exception
        self.assertEqual((error.code, error.rule, error.detail), ("invalid", "cycle", {"graph": "second", "version": 2}))
        # And: first's newest content is its content before the call; the automatic snapshot exists; no version was deleted
        self.assertEqual(self.content("first"), newest)
        self.assertIn("before restore of s", [s["name"] for s in self.lib.list_snapshots(OWNER)])
        for graph_id, found in before.items():
            self.assertEqual(self.versions(graph_id)[:len(found)], found)

    @mark.req("REQ-WFM-225")
    def test_snapshots_from_before_and_after_the_move_both_restore(self):
        """TC-WFM-214 (OC-2): a snapshot taken before the move ({workflows, review, 1}) and one after it both restore after the old rows are removed;
        an old item whose table and ID no migrate entry names is skipped with a note and changes nothing (A-244).

        Example: restore `before` -> review version 3 = stored version 1; restore `after` -> version 4 = version 2; {workflows, gone, 1} -> skipped.
        """
        # Given: old review in the library; snapshot `before`; the real move; stored review version 2; snapshot `after`; the old rows removed
        self.lib.save("workflows", "review", ms.review_document(), "library")
        self.lib.snapshot("before", OWNER)
        self.assertIn({"kind": "workflows", "id": "review", "version": 1}, self.lib.read_snapshot("before")["items"])
        report = graph_migration.real_move(self.storage)
        first = self.model.read_graph("review")
        self.assertEqual(ms.stored(self.backend, dict(first, description=first["description"] + "\nedited by the owner")), 2)
        self.lib.snapshot("after", OWNER)
        report_path, _ = graph_migration.write_report(report, temporary(self, "reports-"))
        graph_migration.remove_old_rows(self.storage, report_path, temporary(self, "archive-"))
        self.assertEqual(self.backend.ids("workflows"), [])
        # When: the owner restores `before`, then `after`
        self.lib.restore_snapshot("before", OWNER)
        after_before = self.versions("review")
        self.lib.restore_snapshot("after", OWNER)
        # Then: `before` gave version 3 equal to stored version 1, `after` version 4 equal to version 2
        self.assertEqual((after_before, self.versions("review")), ([1, 2, 3], [1, 2, 3, 4]))
        self.assertEqual((self.content("review", 3), self.content("review", 4)), (self.content("review", 1), self.content("review", 2)))
        # And: an item {workflows, gone, 1} whose table and ID no migrate entry names is skipped, named in the answer, and changes no graph
        self.put_snapshot("with-gone", [{"kind": "workflows", "id": "gone", "version": 1}])
        unchanged = entries(self.backend, GRAPH_TABLES)
        answer = self.lib.restore_snapshot("with-gone", OWNER)
        self.assertEqual(answer, {"kept_as": "before restore of with-gone", "skipped": [{"kind": "workflows", "id": "gone", "version": 1}]})
        self.assertEqual(entries(self.backend, GRAPH_TABLES), unchanged)

    @mark.req("REQ-WFM-225")
    def test_a_version_not_kept_and_a_derived_document_in_a_snapshot_still_restore(self):
        """TC-WFM-214 (b) (A-244, V-6): a snapshot names old review version 2, which had the content of version 1 and was not kept by the move, and
        the derived document verify_claim; after the move, an edit and the removal, the restore gives review the content of stored version 1 and
        skips verify_claim with a note.

        Example: review versions [1, 2, 3], content of 3 == content of 1; answer {"kept_as": "before restore of mid", "skipped": [{workflows, verify_claim, 1}]}.
        """
        # Given: old review in two equal versions and the derived document of verify_claim; the snapshot `mid` naming both
        for time in ms.STAMPS[:2]:
            ms.write_old(self.backend, "workflows", "review", ms.review_document(), "library", time)
        ms.write_old(self.backend, "workflows", "verify_claim", ms.derived_document("verify_claim", "verify.single@1"), "sync", ms.STAMPS[1])
        items = [{"kind": "workflows", "id": "review", "version": 2}, {"kind": "workflows", "id": "verify_claim", "version": 1}]
        self.put_snapshot("mid", items)
        # And: the real move (review version 2 not kept), an edit of the stored review, the removal of the old rows
        report = graph_migration.real_move(self.storage)
        self.assertEqual(self.versions("review"), [1])
        first = self.model.read_graph("review")
        self.assertEqual(ms.stored(self.backend, dict(first, description=first["description"] + "\nedited by the owner")), 2)
        report_path, _ = graph_migration.write_report(report, temporary(self, "reports-"))
        graph_migration.remove_old_rows(self.storage, report_path, temporary(self, "archive-"))
        self.assertEqual(self.backend.ids("workflows"), [])
        # When: the owner restores `mid`
        answer = self.lib.restore_snapshot("mid", OWNER)
        # Then: review gets version 3 with the content of stored version 1, the version old version 1 became
        self.assertEqual(self.versions("review"), [1, 2, 3])
        self.assertEqual(self.content("review", 3), self.content("review", 1))
        # And: verify_claim is skipped and named in the answer
        self.assertEqual(answer, {"kept_as": "before restore of mid", "skipped": [items[1]]})

    @mark.req("REQ-WFM-225")
    def test_a_version_not_kept_restores_the_greatest_earlier_moved_version(self):
        """TC-WFM-214 (c) (A-245, R-1): old g in versions A, B, B; the move keeps old 1 and 2 (migrate entries for both) and not old 3; a snapshot
        naming old g version 3 restores, after an edit and the removal, the content of the stored version made from old 2 (B), not from old 1 (A).

        Example: g versions [1, 2, 3, 4]; content of 4 == content of 2 (B) != content of 1 (A).
        """
        # Given: old g in versions A, B, B; the snapshot `late` naming old version 3
        a, b = ms.plain_document("g", "A"), ms.plain_document("g", "B")
        for doc, time in zip((a, b, b), ms.STAMPS):
            ms.write_old(self.backend, "workflows", "g", doc, "owner", time)
        self.put_snapshot("late", [{"kind": "workflows", "id": "g", "version": 3}])
        # And: the real move (old 3 not kept: entries for old 1 and 2 only), an edit of the stored g, the removal of the old rows
        report = graph_migration.real_move(self.storage)
        self.assertEqual(self.versions("g"), [1, 2])
        self.assertEqual(sorted(r["entries"][0]["source_version"] for r in (self.storage.get("graph_changes", i)["doc"]
                                                                            for i in self.backend.ids("graph_changes"))), [1, 2])
        newest = self.model.read_graph("g")
        self.assertEqual(ms.stored(self.backend, dict(newest, description=newest["description"] + "\nedited by the owner")), 3)
        report_path, _ = graph_migration.write_report(report, temporary(self, "reports-"))
        graph_migration.remove_old_rows(self.storage, report_path, temporary(self, "archive-"))
        self.assertEqual(self.backend.ids("workflows"), [])
        # When: the owner restores `late`
        answer = self.lib.restore_snapshot("late", OWNER)
        # Then: g gets version 4 with the content of stored version 2 (made from old 2, the greatest moved old version up to 3)
        self.assertEqual(self.versions("g"), [1, 2, 3, 4])
        self.assertEqual(self.content("g", 4), self.content("g", 2))
        self.assertNotEqual(self.content("g", 4), self.content("g", 1))
        # And: nothing was skipped
        self.assertEqual(answer, {"kept_as": "before restore of late"})


class ReviewSeed(unittest.TestCase):
    def store(self):
        backend = fresh_backend("files", self)
        ms.assert_throw_away(self, backend)
        return backend

    @mark.req("REQ-WFM-226")
    def test_review_is_seeded_in_the_stored_form_once(self):
        """TC-WFM-215: on an empty store the review extension saves stored review version 1, equal to the move's result for its document, and no
        workflows row; on a store with old review or with stored review it saves nothing.

        Example: (a) True, review versions [1], workflows []; (b) False, no stored graph; (c) False, versions [1].
        """
        # Given: (a) an empty store, (b) one with old review, (c) one with stored review; the move's result for the extension's document on a twin store
        empty, old, new = self.store(), ms.review_store(self.store()), self.store()
        ms.stored(new, ms.simple_graph("review", "the owner's"))
        twin = ms.review_store(self.store())
        graph_migration.move_documents(Storage(twin))
        moved = GraphModel(Storage(twin)).read_graph("review")
        # When: the review extension starts on each
        seeded = [review_entry.ensure_review_graph(Storage(b)) for b in (empty, old, new)]
        # Then: only the empty store got a version: stored review version 1 equal to the move's result, no workflows row
        self.assertEqual(seeded, [True, False, False])
        model = GraphModel(Storage(empty))
        self.assertEqual(([v["version"] for v in model.graph_versions("review")], model.read_graph("review"), empty.ids("workflows")), ([1], moved, []))
        # And: (b) has no stored graph and its old row unchanged; (c) no new version
        self.assertEqual((old.ids("graphs"), len(old.versions("workflows", "review"))), ([], 1))
        self.assertEqual(len(new.versions("graphs", "review")), 1)


if __name__ == "__main__":
    unittest.main()
