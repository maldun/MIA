"""T-S1b-01: the named numbers live in review_constants and the steps use the same objects (structure only, no change of behaviour)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import review_constants as rc
import review_steps_core as core
import paper_reader


class ReviewConstantsTest(unittest.TestCase):
    def test_values(self):
        self.assertEqual(rc.MODES, (("default", 50), ("title_and_abstract", 200)))
        self.assertEqual((rc.BATCH, rc.CITING_PAGE, rc.VENUE_CAP), (100, 200, 10))
        self.assertEqual((rc.QUERY_WEIGHT, rc.TITLE_WEIGHT, rc.LINK_WEIGHT), (2, 5, 1))
        self.assertEqual((rc.DOCLING_HEALTH_TIMEOUT, rc.CHARS_PER_TOKEN, rc.PART_SHARE_DIVISOR), (2, 3, 4))

    def test_steps_import_the_same_names(self):
        for name in ("MODES", "BATCH", "CITING_PAGE", "VENUE_CAP", "QUERY_WEIGHT", "TITLE_WEIGHT", "LINK_WEIGHT"):
            self.assertIs(getattr(core, name), getattr(rc, name), name)
        for name in ("DOCLING_HEALTH_TIMEOUT", "CHARS_PER_TOKEN", "PART_SHARE_DIVISOR"):
            self.assertIs(getattr(paper_reader, name), getattr(rc, name), name)

    def test_defaults_follow_the_constants(self):
        self.assertEqual(paper_reader.docling_available.__defaults__[1], 2)
        self.assertEqual(paper_reader.count_tokens("x" * 9), 3)
        self.assertEqual(core._score({"links": 1, "queries": 2, "title": "a core b"}, "core"), 1 + 4 + 5)


if __name__ == "__main__":
    unittest.main()
