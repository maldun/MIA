"""Unit tests of graph_migration.py (G-V4.GRAPHSTORE.MIGRATION T-01, T-02): edges the acceptance checks do not reach.
Run with: python tests/test_graph_migration.py"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                  # noqa: E402
import graph_migration as gm              # noqa: E402
from graph_model import GraphModel        # noqa: E402
from mia_storage import Storage               # noqa: E402
from storage_files import FileBackend     # noqa: E402

DOC = {"nodes": [{"id": "a", "kind": "data", "note": "in"}, {"id": "p", "kind": "process"}, {"id": "b", "kind": "data"}],
       "edges": [{"from": "a", "to": "p"}, {"from": "p", "to": "b"}], "implemented_by": "m.run", "title": "t"}


def backend_for(test):
    root = tempfile.mkdtemp(prefix="migration-unit-")
    test.addCleanup(shutil.rmtree, root, True)
    return FileBackend(root)


def write_old(backend, table, record_id, doc, author="owner", time="2026-11-01T00:00:00"):
    version = len(backend.versions(table, record_id)) + 1
    backend.append(table, record_id, {"id": record_id, "version": version, "author": author, "time": time, "doc": doc})


class ToStored(unittest.TestCase):
    @mark.req("REQ-WFM-201")
    def test_a_process_step_without_implemented_by_is_refused(self):
        """Example: a document with a process step and no implemented_by -> {"refused": {"rule": "schema_break", "detail": "toolbox_id"}}."""
        # Given a document without implemented_by
        doc = {k: v for k, v in DOC.items() if k != "implemented_by"}
        # When it is converted
        # Then the conversion is refused naming toolbox_id
        self.assertEqual(gm.to_stored("g", doc), {"refused": {"rule": "schema_break", "detail": "toolbox_id"}})

    @mark.req("REQ-WFM-200")
    def test_a_context_graph_keeps_its_kind(self):
        """Example: to_stored("c", doc, kind="context")["graph"]["kind"] == "context"; a workflow graph has no kind key."""
        # Given a document
        # When it is converted as a context graph and as a workflow
        # Then only the context graph names its kind
        self.assertEqual(gm.to_stored("c", DOC, kind="context")["graph"]["kind"], "context")
        self.assertNotIn("kind", gm.to_stored("w", DOC)["graph"])


class Move(unittest.TestCase):
    @mark.req("REQ-WFM-208")
    def test_one_id_in_both_old_tables_moves_nothing(self):
        """Example: workflows/x and context_graphs/x -> refused [{"graph": "x", "rule": "conflict", ...}] twice, no stored graph."""
        # Given the same ID in both old tables
        backend = backend_for(self)
        write_old(backend, "workflows", "x", DOC)
        write_old(backend, "context_graphs", "x", DOC)
        # When the move runs
        report = gm.move_documents(Storage(backend))
        # Then nothing moved and x is named as conflict
        self.assertEqual((report["moved"], [(r["graph"], r["rule"]) for r in report["refused"]], backend.ids("graphs")),
                         (False, [("x", "conflict"), ("x", "conflict")], []))

    @mark.req("REQ-WFM-211")
    def test_a_three_version_row_counts_versions_and_reads_the_newest(self):
        """Example: three versions, the third with a fourth step -> steps [4, 4], versions [3, 3], differences []."""
        # Given an old graph whose third version adds a step
        backend = backend_for(self)
        write_old(backend, "workflows", "g", DOC)
        write_old(backend, "workflows", "g", dict(DOC, title="t2"))
        write_old(backend, "workflows", "g", dict(DOC, nodes=DOC["nodes"] + [{"id": "c", "kind": "data"}], edges=DOC["edges"] + [{"from": "p", "to": "c"}]))
        # When the move runs
        report = gm.move_documents(Storage(backend))
        # Then the row has the newest counts and every version
        self.assertEqual(report["rows"], [{"graph": "g", "table": "workflows", "steps": [4, 4], "connections": [3, 3], "versions": [3, 3], "differences": []}])
        self.assertEqual(len(GraphModel(Storage(backend)).graph_versions("g")), 3)

    @mark.req("REQ-WFM-210")
    def test_the_text_lines_of_a_refused_report(self):
        """Example: a refused row reads "refused bad: node_identity spin"; the first line says nothing moved."""
        # Given a report that refused one graph
        report = {"kind": "trial", "time": "2026-11-29T10:00:00+00:00", "fingerprint": "f", "moved": False, "rows": [], "derived": [],
                  "refused": [{"graph": "bad", "rule": "node_identity", "detail": "spin"}]}
        # When its lines are made
        lines = gm.report_lines(report)
        # Then the header and the refused line read so
        self.assertEqual(lines, ["trial move, 2026-11-29T10:00:00+00:00, fingerprint f, nothing moved", "refused bad: node_identity spin"])


if __name__ == "__main__":
    unittest.main()
