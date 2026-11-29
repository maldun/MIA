"""The profile table of IF-104 v3 route 12 (G-V4.EDIT T-01): edge cases the acceptance checks do not spell out. Run with: python tests/test_graph_profiles.py"""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "helpers"))

import graph_profiles          # noqa: E402
import graph_rule_set          # noqa: E402
from markers import mark       # noqa: E402


class ProfilesUnit(unittest.TestCase):

    @mark.req("REQ-API-069")
    def test_the_answer_follows_the_registry_at_call_time(self):
        """A kind added to the registry after import shows up in the next answer (TC-API-073 patches the registry).

        Example: KINDS gets `late` -> kinds_answer() has `late`; KINDS back to normal -> no `late`.
        """
        # Given: the registry with an extra kind
        with mock.patch.dict(graph_rule_set.KINDS, {"late": {"rules": ["cycle"], "runs": True}}):
            # When: the answer is made
            answer = graph_profiles.kinds_answer()
        # Then: the extra kind is in it, with its rules and runs; afterwards it is gone again
        self.assertEqual((answer["kinds"]["late"]["rules"], answer["kinds"]["late"]["runs"]), (["cycle"], True))
        self.assertNotIn("late", graph_profiles.kinds_answer()["kinds"])

    @mark.req("REQ-API-070")
    def test_a_caller_cannot_change_the_profile_table(self):
        """Each answer is a fresh copy, so a caller changing it does not reach the next answer.

        Example: emptying the workflow node_types of one answer leaves three types in the next.
        """
        # Given: one answer, changed by its caller
        first = graph_profiles.kinds_answer()
        first["kinds"]["workflow"]["node_types"].clear()
        first["kinds"]["workflow"]["connection_fields"][0]["options"].append("x")
        # When: the next answer is made
        second = graph_profiles.kinds_answer()
        # Then: it still has the three types and the four role options
        self.assertEqual([t["type"] for t in second["kinds"]["workflow"]["node_types"]], ["data", "transform", "master"])
        self.assertEqual(second["kinds"]["workflow"]["connection_fields"][0]["options"], ["", "settings", "order", "code"])

    @mark.req("REQ-API-070")
    def test_the_two_tool_fields_differ_in_filter_and_message(self):
        """The tool field of a processing step and of a loop-controlling step have their own filter and message (D-663: the master message corrected).

        Example: transform -> controller false, "A processing step needs a tool."; master -> controller true, "A loop-controlling step needs a tool."
        """
        # Given: the workflow profile
        types = {t["type"]: t for t in graph_profiles.kinds_answer()["kinds"]["workflow"]["node_types"]}
        # When: the first field of transform and master is read
        transform, master = types["transform"]["fields"][0], types["master"]["fields"][0]
        # Then: filters and messages differ as stated
        self.assertEqual((transform["filter"], transform["message"]), ({"controller": False}, "A processing step needs a tool."))
        self.assertEqual((master["filter"], master["message"]), ({"controller": True}, "A loop-controlling step needs a tool."))


if __name__ == "__main__":
    unittest.main()
