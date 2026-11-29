"""
Edge inputs of the tiny profile (G-V4.TINY T-01, test-spec.md "Edge inputs"): `/tiny!` while already on tiny unloads nothing;
`llm_options_tiny` missing gives a profile with only `num_thread`; without `version_tiny` there is no profile.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_tiny_profile_edges.py
"""
import importlib
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import checkout_copy  # noqa: E402  (MIA from a temporary copy: nothing is written into the checkout, D-169)
checkout_copy.use()


class UnloadRecorder:
    def __init__(self):
        self.generated = []

    def generate(self, **kwargs):
        self.generated.append(kwargs)


class TinyProfileEdges(unittest.TestCase):
    def setUp(self):
        self.communicator = importlib.import_module("MIA.communicator")
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, **kwargs):
        return self.communicator.Communicator(history_file=os.path.join(self.tmp.name, "memories.json"),
                                              long_time_history_file=os.path.join(self.tmp.name, "long.json"),
                                              version="big:26b", version_light="small:12b", **kwargs)

    def test_tiny_while_on_tiny_unloads_nothing(self):
        """REQ-RUN-051: a second /tiny! keeps the model loaded.

        Example: set_profile("tiny") twice -> one unload (of big:26b), none of tiny:3b
        """
        # Given: a communicator on tiny
        comm = self.make(version_tiny="tiny:3b")
        comm.client = UnloadRecorder()
        comm.set_profile(comm.TINY_PROFILE)
        # When: tiny is chosen again
        self.assertTrue(comm.set_profile(comm.TINY_PROFILE))
        # Then: only the first switch unloaded a model
        self.assertEqual(comm.client.generated, [{"model": "big:26b", "keep_alive": 0}])

    def test_missing_tiny_options_give_only_num_thread(self):
        """REQ-RUN-050: without llm_options_tiny the profile has num_thread alone (and no options without cpu_threads).

        Example: version_tiny="tiny:3b", cpu_threads=4 -> ("tiny:3b", {"num_thread": 4})
        """
        # Given / When: tiny without options, with and without a thread limit
        limited = self.make(version_tiny="tiny:3b", cpu_threads=4)
        plain = self.make(version_tiny="tiny:3b")
        # Then
        self.assertEqual(limited._profiles["tiny"], ("tiny:3b", {"num_thread": 4}))
        self.assertEqual(plain._profiles["tiny"], ("tiny:3b", None))

    def test_without_version_tiny_there_is_no_profile(self):
        """REQ-RUN-053: version_tiny None (the example file's value) means no tiny profile.

        Example: version_tiny=None -> "tiny" not in _profiles; set_profile("tiny") is False
        """
        # Given: no tiny model
        comm = self.make(version_tiny=None, llm_options_tiny={"num_ctx": 8192})
        # When / Then
        self.assertNotIn("tiny", comm._profiles)
        self.assertFalse(comm.set_profile(comm.TINY_PROFILE))

    def test_tiny_can_be_the_default_profile(self):
        """default_profile "tiny" starts on the tiny model without an unload, like "light".

        Example: default_profile="tiny" -> version tiny:3b, profile tiny
        """
        # Given / When
        comm = self.make(version_tiny="tiny:3b", default_profile="tiny")
        # Then
        self.assertEqual((comm.version, comm.profile), ("tiny:3b", "tiny"))


if __name__ == "__main__":
    unittest.main()
