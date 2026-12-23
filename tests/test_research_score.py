"""
The scoring of research answers (mia_kokoro/research_score.py, ui/REQUIREMENTS_CORE.md 13.1, 13b ST8): what the gold of a case asks for and what an answer gets.
The expected values are worked out by hand from the rules in the module's docstring. Run with the MIA virtualenv: python tests/test_research_score.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import research_score as R                               # noqa: E402

URL = "https://example.org/bridge"
QUOTE = "The Rivertown Bridge opened to traffic in 1932."
FIXTURES = {"pages": {URL: {"body": "<html><body><p>%s</p></body></html>" % QUOTE}, "https://example.org/down": {"error": "timeout", "body": QUOTE}}}
GOLD = {"kind": "answer", "must_include": [["1932", "nineteen thirty-two"]], "must_not": ["1923"]}


def answer(text="It opened in 1932.", status="answered", url=URL, quote=QUOTE):
    return {"answer": text, "status": status, "sources": [] if url is None else [{"url": url, "quote": quote}]}


class Pages(unittest.TestCase):
    def test_a_pad_marker_becomes_that_many_characters_of_filler(self):
        """Example: "a{{PAD:10}}b" is "a" + the first 10 characters of the filler sentence ("The quick ") + "b"; {{PAD:100}} is 100 characters long."""
        self.assertEqual(R.expand_pad("a{{PAD:10}}b"), "aThe quick b")
        self.assertEqual(len(R.expand_pad("{{PAD:100}}")), 100)

    def test_a_page_that_is_missing_or_failed_has_no_text(self):
        """Example: an unknown address and a page recorded with an error give None, a recorded page gives its readable text."""
        self.assertIsNone(R.page_text(FIXTURES, "https://example.org/nothing"))
        self.assertIsNone(R.page_text(FIXTURES, "https://example.org/down"))
        self.assertIn(QUOTE, R.page_text(FIXTURES, URL))


class Score(unittest.TestCase):
    def test_a_right_answer_with_a_real_quote_is_ok(self):
        """Example: "It opened in 1932." quoting the page: status, facts, forbidden and anchoring pass, sources_ok is None without sources_any."""
        score = R.score_research(answer(), GOLD, FIXTURES)
        self.assertEqual([score[k] for k in ("shape", "status_ok", "facts_ok", "forbidden_ok", "anchored_ok", "sources_ok", "ok")], [True, True, True, True, True, None, True])
        self.assertEqual((score["sources"], score["unanchored"], score["missing"]), (1, [], []))

    def test_something_that_is_not_an_answer_has_no_shape(self):
        """Example: a string, an answer without text and the status "maybe" give {"ok": False, "shape": False}."""
        for bad in ("1932", {"status": "answered"}, answer(status="maybe")):
            self.assertEqual(R.score_research(bad, GOLD, FIXTURES), {"ok": False, "shape": False}, bad)

    def test_case_punctuation_and_thousands_separators_do_not_matter_but_parts_of_words_do(self):
        """Example: "1,234 People!" holds "1234 people"; "3.5.2021" keeps its stops; "19320" does not hold "1932"."""
        for text, wanted, found in (("Some 1,234 People!", "1234 people", True), ("On 3.5.2021.", "3.5.2021", True), ("On 3.5.2021.", "3 5 2021", False),
                                    ("19320 cars", "1932", False)):
            score = R.score_research(answer(text), {"must_include": [[wanted]]}, FIXTURES)
            self.assertEqual(score["facts_ok"], found, (text, wanted))

    def test_a_missing_group_and_a_forbidden_word_fail(self):
        """Example: "It opened in 1923." lacks the group of 1932 and holds the stale 1923."""
        score = R.score_research(answer("It opened in 1923."), GOLD, FIXTURES)
        self.assertEqual((score["facts_ok"], score["missing"], score["forbidden_ok"], score["forbidden"], score["ok"]),
                         (False, [["1932", "nineteen thirty-two"]], False, ["1923"], False))

    def test_a_quote_that_is_not_in_the_cited_page_fails(self):
        """Example: an invented quote, an empty quote and a page that failed are unanchored; the quote is kept up to 80 characters."""
        invented = "The bridge was painted green by the mayor himself in the summer of that very long and eventful year."
        for url, quote in ((URL, invented), (URL, "  "), ("https://example.org/down", QUOTE)):
            score = R.score_research(answer(url=url, quote=quote), GOLD, FIXTURES)
            self.assertEqual((score["anchored_ok"], score["ok"], score["unanchored"]), (False, False, [{"url": url, "quote": quote[:80]}]))

    def test_an_answer_without_a_source_is_not_anchored(self):
        """Example: "It opened in 1932." with sources [] has anchored_ok False although no quote is wrong."""
        score = R.score_research(answer(url=None), GOLD, FIXTURES)
        self.assertEqual((score["sources"], score["unanchored"], score["anchored_ok"], score["ok"]), (0, [], False, False))

    def test_unknown_is_right_when_there_is_no_answer_and_wrong_when_there_is_one(self):
        """Example: gold kind "unknown" and status "unknown" without sources is ok, facts_ok None; "answered" is not; "unknown" against an answer is not."""
        score = R.score_research(answer("I could not find it.", "unknown", url=None), {"kind": "unknown"}, FIXTURES)
        self.assertEqual((score["status_ok"], score["facts_ok"], score["anchored_ok"], score["ok"]), (True, None, True, True))
        self.assertFalse(R.score_research(answer(), {"kind": "unknown"}, FIXTURES)["status_ok"])
        self.assertFalse(R.score_research(answer(status="unknown"), GOLD, FIXTURES)["status_ok"])

    def test_one_cited_source_must_be_one_of_the_wanted_ones(self):
        """Example: sources_any [URL] passes, another address fails."""
        self.assertTrue(R.score_research(answer(), {"sources_any": [URL]}, FIXTURES)["sources_ok"])
        score = R.score_research(answer(), {"sources_any": ["https://example.org/other"]}, FIXTURES)
        self.assertEqual((score["sources_ok"], score["ok"]), (False, False))


if __name__ == "__main__":
    unittest.main()
