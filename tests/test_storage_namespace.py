"""The name space of the Storage layer (G-V4.KOKORO.SEAMS T-01; REQ-KOK-007, 008, 010, 011, 013, 015): two agents on one backend keep a table of one name apart, MIA's
empty name space keeps her plain names, notices of an agent's own table reach that agent only, no default and no registry. Run with: python tests/test_storage_namespace.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))

from markers import mark                                             # noqa: E402
import storage                                                       # noqa: E402
from storage import Storage, StorageError, TableSet                  # noqa: E402
from storage_files import FileBackend                                # noqa: E402

MEMORY = {"memory": {"versioned": True, "deletable": True}}


class Namespace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.backend = FileBackend(self.tmp.name)

    @mark.req("REQ-KOK-008", "REQ-KOK-010")
    def test_two_agents_keep_a_table_of_one_name_apart_and_hear_their_own_notices(self):
        """Example: anna's memory m1 = a, ben's memory m1 = b; ben's listener hears his own write only."""
        anna, ben = Storage(self.backend, [TableSet("anna", MEMORY)]), Storage(self.backend, [TableSet("ben", MEMORY)])
        heard = []
        ben.subscribe("memory", heard.append)
        anna.put("memory", "m1", {"t": "a"}, "anna")
        ben.put("memory", "m1", {"t": "b"}, "ben")
        self.assertEqual((anna.get("memory", "m1")["doc"], ben.get("memory", "m1")["doc"]), ({"t": "a"}, {"t": "b"}))
        self.assertEqual([e["author"] for e in heard], ["ben"])
        self.assertEqual(sorted(self.backend.ids("anna.memory")) + sorted(self.backend.ids("ben.memory")), ["m1", "m1"])

    @mark.req("REQ-KOK-011")
    def test_the_empty_name_space_keeps_the_plain_table_name(self):
        """Example: MIA's set with namespace "" stores memory/m1 under `memory`; another agent's goes to `other.memory`."""
        Storage(self.backend, [TableSet("mia", MEMORY, namespace="")]).put("memory", "m1", {"t": "a"}, "mia")
        Storage(self.backend, [TableSet("other", MEMORY)]).put("memory", "m1", {"t": "b"}, "other")
        self.assertEqual(self.backend.ids("memory"), ["m1"])
        self.assertEqual(self.backend.ids("other.memory"), ["m1"])

    @mark.req("REQ-KOK-007")
    def test_a_table_of_another_set_or_of_the_core_is_refused(self):
        """Example: sets a and b both with `memory`, and a set with the core table `graphs`: ValueError each."""
        flag = {"versioned": True, "deletable": False}
        with self.assertRaises(ValueError):
            Storage(self.backend, [TableSet("a", MEMORY), TableSet("b", MEMORY)])
        with self.assertRaises(ValueError):
            Storage(self.backend, [TableSet("bad", {"graphs": flag})])

    def test_a_storage_without_sets_has_no_agent_table_and_the_layer_keeps_no_registry(self):
        """Example: Storage(backend).put("memory", ...) is an unknown table; the module has no register_tables and no default."""
        with self.assertRaises(StorageError) as caught:
            Storage(self.backend).put("memory", "m1", {"t": "a"}, "x")
        self.assertEqual(caught.exception.code, "unknown_table")
        self.assertFalse(hasattr(storage, "register_tables") or hasattr(storage, "DEFAULT_AGENT_TABLES"))

    @mark.req("REQ-KOK-006", "REQ-KOK-010")
    def test_a_table_set_of_another_class_is_read_by_its_attributes(self):
        """Example: an object with name, definitions, validate, categories and namespace (IF-407; the contract mock's TableSet has no `key`) stores under "<namespace>.<table>"."""
        class Plain:
            name, definitions, categories, namespace = "plain", MEMORY, (), "plain"
            validate = staticmethod(lambda table, doc: None)
        Storage(self.backend, [Plain()]).put("memory", "m1", {"t": "a"}, "plain")
        self.assertEqual(self.backend.ids("plain.memory"), ["m1"])


if __name__ == "__main__":
    unittest.main()
