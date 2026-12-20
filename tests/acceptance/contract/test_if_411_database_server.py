"""IF-411 database server (external, shared by every agent): what the core relies on from PostgreSQL. No mock: the suite runs the real Storage backend on a throw-away
server and is skipped where MIA_TEST_DATABASE_URL is not set (stage 3, as the IF-102 suite on PostgreSQL; tools/contract_postgres.sh starts the server). Protected after the
Plan gate (A-321). Run with: MIA_TEST_DATABASE_URL=... python tests/acceptance/contract/test_if_411_database_server.py"""
import os
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

from markers import mark                             # noqa: E402

URL = os.environ.get("MIA_TEST_DATABASE_URL")


REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def _backend():
    if REPO not in sys.path:
        sys.path.insert(0, REPO)          # the real Storage layer imports its sibling modules by plain name
    from contract import _real_storage_module
    return _real_storage_module("storage_postgres").PostgresBackend(URL)


@unittest.skipUnless(URL, "MIA_TEST_DATABASE_URL is not set (stage 3: a throw-away postgres:16)")
class DatabaseServerContract(unittest.TestCase):
    @mark.req("IF-411", "REQ-KOK-010", "REQ-KOK-013")
    def test_two_instances_hear_each_others_notices(self):
        """TC-IF-411-01 golden 1: a notice published through one backend reaches the listener of another on the same server.
        Example: backend one publishes {"table": "t", "id": "x"}; backend two's callback gets it."""
        # Given: two backends on one server, the second listening
        one, two, heard = _backend(), _backend(), []
        try:
            two.listen(heard.append)
            # When: the first publishes a notice
            one.publish({"table": "t", "id": "x", "version": 1, "author": "a"})
            # Then: the second hears it (within 3 seconds)
            end = time.time() + 3
            while not heard and time.time() < end:
                time.sleep(0.02)
            self.assertEqual([h["id"] for h in heard], ["x"])
        finally:
            one.close()
            two.close()

    @mark.req("IF-411", "REQ-KOK-015")
    def test_the_second_writer_of_one_version_is_refused(self):
        """TC-IF-411-02 golden 2: two appends of version 1 of the same record: the second is a conflict and exactly one version exists.
        Example: append v1 twice gives StorageError conflict; versions() has length 1."""
        # Given: an empty store and a version 1 of record r
        backend = _backend()
        try:
            backend._query("TRUNCATE records")
            entry = {"version": 1, "author": "a", "time": "2026-12-13T00:00:00Z", "doc": {"x": 1}}
            backend.append("t", "r", entry)
            # When: a second writer appends version 1 again / Then: a conflict, exactly one version
            with self.assertRaises(Exception) as caught:
                backend.append("t", "r", dict(entry, author="b"))
            self.assertEqual(getattr(caught.exception, "code", None), "conflict")
            self.assertEqual(len(backend.versions("t", "r")), 1)
        finally:
            backend.close()

    @mark.req("IF-411", "REQ-KOK-008")
    def test_two_agents_with_a_table_of_the_same_name_keep_separate_records(self):
        """TC-IF-411-03 golden 3: two agents on one server, a table of the same name and the same record id: each reads its own.
        Example: anna's memory m1 and ben's memory m1 hold different documents."""
        # Given: an empty server and two Storage layers (agents anna and ben) on it, each with a table `memory`
        _backend().close()          # puts the repository on the path (the layer imports its siblings by plain name)
        from contract import _real_storage_module
        layer = _real_storage_module("storage")
        sets = {name: [layer.TableSet(name, {"memory": {"versioned": True, "deletable": True}})] for name in ("anna", "ben")}
        first, second = _backend(), _backend()
        try:
            first._query("TRUNCATE records")
            anna, ben = layer.Storage(first, tables=sets["anna"]), layer.Storage(second, tables=sets["ben"])
            # When: both write record m1 of `memory`, each through its own connection
            anna.put("memory", "m1", {"owner": "anna"}, "anna")
            ben.put("memory", "m1", {"owner": "ben"}, "ben")
            # Then: each reads its own document at version 1, each table lists one record, and a second Storage of anna sees anna's, not ben's
            self.assertEqual((anna.get("memory", "m1")["doc"], anna.get("memory", "m1")["version"]), ({"owner": "anna"}, 1))
            self.assertEqual((ben.get("memory", "m1")["doc"], ben.get("memory", "m1")["version"]), ({"owner": "ben"}, 1))
            self.assertEqual((anna.ids("memory"), ben.ids("memory")), (["m1"], ["m1"]))
            again = layer.Storage(_backend(), tables=sets["anna"])
            self.assertEqual(again.get("memory", "m1")["doc"], {"owner": "anna"})
            again.backend.close()
        finally:
            first.close()
            second.close()


if __name__ == "__main__":
    unittest.main()
