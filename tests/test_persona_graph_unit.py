"""Unit tests of persona_graph (REQ-CTQ-059, REQ-CTQ-060)."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

import persona_fixture as fx                                              # noqa: E402
import persona_graph as pg                                                # noqa: E402


def one(passage, eid="f.1"):
    return lambda sid, text: [{"id": eid, "kind": "fact", "topics": [], "text": "t", "always": False, "passage": passage}]


class Graph(unittest.TestCase):
    def test_passage_differing_only_in_whitespace_is_kept(self):
        got = pg.propose([{"id": "s", "text": "She  teases\n\nhim   daily."}], one("teases him daily."))
        self.assertEqual([e["id"] for e in got], ["f.1"])

    def test_other_passage_is_dropped(self):
        self.assertEqual(pg.propose([{"id": "s", "text": "She teases him."}], one("He teases her.")), [])

    def test_extra_keys_of_extract_are_not_passed_on(self):
        ex = lambda sid, text: [dict(one("x")(sid, text)[0], state="confirmed", mark="hack")]      # noqa: E731
        got = pg.propose([{"id": "s", "text": "x"}], ex)
        self.assertEqual((got[0]["state"], got[0]["mark"]), ("proposed", ""))

    def test_confirmed_only(self):
        entries = [fx.entry("a"), fx.entry("b", state="proposed"), fx.entry("c", state="rejected")]
        self.assertEqual([e["id"] for e in pg.confirmed_only(entries)], ["a"])


if __name__ == "__main__":
    unittest.main()
