"""Extra unit test of review_comparison.record_corpus: no escape from the state folder by symlink or `..`."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                  # noqa: E402
import comparison_fixture as fx                                           # noqa: E402
import review_comparison as rc                                            # noqa: E402


class Escape(unittest.TestCase):
    @mark.req("REQ-CTQ-002")
    def test_symlink_and_dotdot_do_not_escape(self):
        with fx.Temp() as state, tempfile.TemporaryDirectory(prefix="ctq-out-") as outside:
            link = os.path.join(state, "link")
            os.symlink(outside, link)
            for dest in (os.path.join(link, "c.json"), os.path.join(state, "..", os.path.basename(outside), "c.json")):
                with self.assertRaises(rc.Refused):
                    rc.record_corpus(lambda: fx.works(), fx.GOLD, dest, state_root=state)
            self.assertEqual(os.listdir(outside), [])




class GoldFile(unittest.TestCase):
    @mark.req("REQ-CTQ-002")
    def test_comments_and_question_headings_are_not_findings(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "gold.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# comment\n\n## Q1 - a question\nFirst finding.\n  \nSecond finding.\n## Q2 - b\nThird.\n")
            self.assertEqual(rc.read_gold(path), ["First finding.", "Second finding.", "Third."])
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# only comments\n## Q1\n")
            with self.assertRaises(rc.Refused):
                rc.read_gold(path)


if __name__ == "__main__":
    unittest.main()
