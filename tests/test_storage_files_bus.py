"""The notice bus of the files store (G-V4.KOKORO T-02, D-1020, REQ-KOK-014): Storage instances on the same folder in one process hear each other's writes; other folders
and the writer's own subscriber are not told twice. Run with: python tests/test_storage_files_bus.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))

from markers import mark                                             # noqa: E402
from graph_model import GraphModel                                    # noqa: E402
from storage import Storage, TableSet                                # noqa: E402
from storage_files import FileBackend                                # noqa: E402

MEMORY = {"memory": {"versioned": True, "deletable": True}}
GRAPH = {"id": "g", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "", "categories": [], "relations": [], "nodes": [], "edges": []}


def save(storage):
    """a graph saved through the model, as an agent does"""
    GraphModel(storage, "agent").save_graph(GRAPH)


class Bus(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def storage(self, folder, name):
        return Storage(FileBackend(os.path.join(self.tmp.name, folder)), [TableSet(name, MEMORY)])

    @mark.req("REQ-KOK-014")
    def test_a_second_storage_on_the_same_folder_hears_a_write(self):
        """Example: anna writes the core record "g"; ben, on a FileBackend of his own for the same folder, hears one notice for "g"."""
        anna, ben = self.storage("db", "anna"), self.storage("db", "ben")
        heard = []
        ben.subscribe("graphs", heard.append)
        save(anna)
        self.assertEqual([e["id"] for e in heard], ["g"])

    @mark.req("REQ-KOK-014")
    def test_the_writers_own_subscriber_hears_once_and_another_folder_nothing(self):
        """Example: ben writes his memory m1 and hears it once; a Storage on another folder hears nothing."""
        ben, other = self.storage("db", "ben"), self.storage("elsewhere", "ben")
        own, far = [], []
        ben.subscribe("memory", own.append)
        other.subscribe("memory", far.append)
        ben.put("memory", "m1", {"t": "b"}, "ben")
        self.assertEqual(([e["id"] for e in own], far), (["m1"], []))

    @mark.req("REQ-KOK-014")
    def test_the_same_path_spelled_two_ways_is_one_bus(self):
        """Example: db and db/../db name one folder."""
        anna, ben = self.storage("db", "anna"), self.storage(os.path.join("db", os.pardir, "db"), "ben")
        heard = []
        ben.subscribe("graphs", heard.append)
        save(anna)
        self.assertEqual(len(heard), 1)


if __name__ == "__main__":
    unittest.main()
