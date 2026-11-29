"""TC-WFM-018 (REQ-WFM-018, REQ-WFM-226): the review's graph: seeded once as a stored graph (since G-V4.GRAPHSTORE.MIGRATION; the draft row of the document form
and its promotion gate are gone), a valid graph (data and process alternate), every stage names what runs it. Run with: python tests/test_review_entry.py"""
import os
import sys
import tempfile
import types
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from extensions.review import entry as entry_
from extensions.review import review_entry as re_
from storage import Storage
from storage_files import FileBackend


class ReviewEntry(unittest.TestCase):
    def setUp(self):
        self.storage = Storage(FileBackend(tempfile.mkdtemp()))

    def test_it_is_seeded_once_as_a_stored_graph(self):
        self.assertTrue(re_.ensure_review_graph(self.storage))
        self.assertFalse(re_.ensure_review_graph(self.storage))
        self.assertEqual((len(self.storage.history("graphs", "review")), self.storage.ids("workflows")), (1, []))

    def test_a_review_run_seeds_the_graph_before_it_starts(self):
        """REQ-WFM-226, 233, D-576: the review task seeds the stored graph into the library's graph store when its run starts (the run itself is
        replaced here); the library store gets no graph."""
        seen = []
        graphs = Storage(FileBackend(tempfile.mkdtemp()))
        services = types.SimpleNamespace(library=types.SimpleNamespace(storage=self.storage, graph_storage=graphs), web_get=None, core=None,
                                         scholar=None, cfg={}, pipeline_event=None, speaker=lambda task: None)
        original = entry_.review_chat.run_review
        entry_.review_chat.run_review = lambda *args, **kwargs: seen.append(graphs.ids("graphs")) or "report"
        try:
            answer = entry_.make(services)("question", None, None, lambda: False)
        finally:
            entry_.review_chat.run_review = original
        self.assertEqual((answer, seen, self.storage.ids("graphs")), ("report", [["review"]], []))

    def test_data_and_process_nodes_alternate_and_the_chain_has_no_cycle(self):
        doc = re_.review_workflow()
        kinds = [n["kind"] for n in doc["nodes"]]
        self.assertTrue(all(a != b for a, b in zip(kinds, kinds[1:])))
        self.assertEqual(kinds[0], "data")
        self.assertEqual(kinds[-1], "data")
        self.assertEqual(len(doc["edges"]), len(doc["nodes"]) - 1)

    def test_every_process_names_what_runs_it(self):
        for node in re_.review_workflow()["nodes"]:
            if node["kind"] == "process":
                self.assertTrue(any(w in node["note"] for w in ("skill ", "review_stages.", "scholar.", "fulltext.", "review_chat.")), node["id"])


if __name__ == "__main__":
    unittest.main()
