"""RunLog.next_run_fields (G-V4.GRAPHSTORE.MIGRATION T-04, REQ-RUN-061 to 063): fields a caller hands to the record of the next run started in
its thread, such as `graph_unused` for a run of the old runner, whose code does not know the field. Run with: python tests/test_run_log_fields.py"""
import os
import shutil
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from run_log import RunLog      # noqa: E402


class NextRunFields(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp(prefix="run-log-fields-")
        self.addCleanup(shutil.rmtree, folder, True)
        self.log = RunLog(folder)

    def test_only_the_first_run_started_inside_gets_the_fields(self):
        """Example: inside next_run_fields(graph_unused={...}): first start has graph_unused, a nested second start has not; after the block neither."""
        # Given: a run log
        # When: two runs start inside the block (the second a sub-run of the first) and one after it
        with self.log.next_run_fields(graph_unused={"reason": "none_stored"}):
            outer = self.log.start("chat")
            inner = self.log.start("memory_write")
        later = self.log.start("chat")
        # Then: only the first record has the field
        self.assertEqual(outer.record.get("graph_unused"), {"reason": "none_stored"})
        self.assertNotIn("graph_unused", inner.record)
        self.assertNotIn("graph_unused", later.record)

    def test_fields_left_unused_by_a_failed_call_do_not_reach_the_next_run(self):
        """Example: the block raises before any start -> the next start has no graph_unused."""
        # Given: a run log
        # When: the block ends with an error before a run started, and a run starts afterwards
        with self.assertRaises(ValueError):
            with self.log.next_run_fields(graph_unused={"reason": "variant"}):
                raise ValueError("the skill was refused before its run")
        later = self.log.start("chat")
        # Then: the later run has no field
        self.assertNotIn("graph_unused", later.record)

    def test_another_thread_does_not_see_the_fields(self):
        """Example: a run started in another thread while the block is open -> no graph_unused."""
        # Given: a run log and an open block in this thread
        seen = []
        with self.log.next_run_fields(graph_unused={"reason": "none_stored"}):
            # When: another thread starts a run
            worker = threading.Thread(target=lambda: seen.append(self.log.start("chat").record))
            worker.start()
            worker.join()
        # Then: its record has no field
        self.assertNotIn("graph_unused", seen[0])


if __name__ == "__main__":
    unittest.main()
