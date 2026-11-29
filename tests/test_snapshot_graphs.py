"""Stored graphs in snapshots (G-V4.GRAPHSTORE.MIGRATION T-05, IF-203 v4): edges the acceptance checks do not reach.
Run with: python tests/test_snapshot_graphs.py"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                            # noqa: E402
import migration_stores as ms                                       # noqa: E402
from storage import Storage                                         # noqa: E402
from storage_files import FileBackend                               # noqa: E402
from workflow_library import WorkflowLibrary, WorkflowLibraryError  # noqa: E402

OWNER = "anna"


class GraphSnapshots(unittest.TestCase):
    def setUp(self):
        root = tempfile.mkdtemp(prefix="snapshot-graphs-")
        self.addCleanup(shutil.rmtree, root, True)
        self.backend = FileBackend(root)
        self.storage = Storage(self.backend)
        self.lib = WorkflowLibrary(self.storage, is_owner=lambda account: account == OWNER)

    @mark.req("REQ-WFM-225")
    def test_an_unmapped_old_item_is_refused_before_anything_is_written(self):
        """Example: a snapshot naming {workflows, gone, 1} -> not_found with the item; no `before restore of` snapshot is written."""
        # Given a snapshot whose only item is an old record that is gone and that no migrate entry names
        self.storage.put("snapshots", "s", {"name": "s", "time": 1.0, "author": OWNER, "items": [{"kind": "workflows", "id": "gone", "version": 1}],
                                            "pins": {}, "format": 1}, OWNER)
        # When the owner restores it
        with self.assertRaises(WorkflowLibraryError) as refused:
            self.lib.restore_snapshot("s", OWNER)
        # Then not_found naming the item, and no snapshot was kept
        self.assertEqual((refused.exception.code, refused.exception.detail), ("not_found", {"kind": "workflows", "id": "gone", "version": 1}))
        self.assertEqual(self.backend.ids("snapshots"), ["s"])

    @mark.req("REQ-WFM-225")
    def test_an_old_item_whose_record_still_exists_moves_its_pointer(self):
        """Example: workflows/w in two versions, snapshot of version 1 restored -> the pointer names 1 (IF-203 v2), no stored graph is made."""
        # Given an old workflow in two versions, a snapshot taken at version 1
        doc = {"nodes": [{"id": "a", "kind": "data"}], "edges": []}
        self.lib.save("workflows", "w", doc, OWNER)
        self.lib.snapshot("s", OWNER)
        self.lib.save("workflows", "w", dict(doc, title="second"), OWNER)
        # When the snapshot is restored
        self.lib.restore_snapshot("s", OWNER)
        # Then the current version is 1 again and no graph was stored
        self.assertEqual((self.lib.read("workflows", "w")["version"], self.backend.ids("graphs")), (1, []))

    @mark.req("REQ-WFM-223")
    def test_a_graph_already_equal_gets_no_version(self):
        """Example: review at version 1, snapshot, restore -> still one version, no graph_changes record."""
        # Given a stored graph and a snapshot of its newest version
        ms.stored(self.backend, ms.simple_graph("review", "one"))
        self.lib.snapshot("s", OWNER)
        # When the snapshot is restored
        self.lib.restore_snapshot("s", OWNER)
        # Then nothing was added
        self.assertEqual((len(self.backend.versions("graphs", "review")), self.backend.ids("graph_changes")), (1, []))

    @mark.req("REQ-WFM-223")
    def test_a_graph_item_of_a_graph_that_is_gone_is_not_found(self):
        """Example: restore_graph("missing", 1, ...) -> not_found with {kind: graphs, id: missing, version: 1}."""
        # Given an empty store
        # When a graph that does not exist is restored
        with self.assertRaises(WorkflowLibraryError) as refused:
            self.lib.restore_graph("missing", 1, OWNER, "restore of s")
        # Then not_found names the item
        self.assertEqual((refused.exception.code, refused.exception.detail), ("not_found", {"kind": "graphs", "id": "missing", "version": 1}))


if __name__ == "__main__":
    unittest.main()
