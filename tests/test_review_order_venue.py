"""Own checks of the venue tie-break in the order (G-V4.CTXQUALITY, REQ-CTQ-040 change log, D-1018; spikes/search_experiment6.py chose it before the run):
a venue's 2-year mean citedness (OpenAlex) adds min(value, 10) / 11 to the score, always below 1, so it only separates works with equal scores."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from fake_openalex import FakeOpenAlex, Response, work                    # noqa: E402
from web_tools import WebLog                                              # noqa: E402

import scholar                                                            # noqa: E402
import review_steps_core as core                                          # noqa: E402


class FakeHttp:
    """api.openalex.org/works -> primary source ids, /sources -> citedness; records every request"""

    def __init__(self, source_of, cited, used_up_after=None):
        self.source_of, self.cited, self.used_up_after, self.requests = source_of, cited, used_up_after, []

    def get(self, url, params=None, headers=None, **_):
        self.requests.append((url, dict(params or {}), dict(headers or {})))
        if self.used_up_after is not None and len(self.requests) > self.used_up_after:
            raise scholar.BudgetUsedUp("used up", reset="2026-12-22T16:12:00Z")
        ids = params["filter"].split(":", 1)[1].split("|") if "|" in params["filter"] or ":" in params["filter"] else []
        ids = [i.split(",")[0] for i in ids]
        if url.endswith("/sources"):
            return json.dumps({"results": [{"id": "https://openalex.org/" + i, "summary_stats": {"2yr_mean_citedness": self.cited[i]}} for i in ids if i in self.cited]})
        return json.dumps({"results": [{"id": "https://openalex.org/" + i, "primary_location": {"source": {"id": "https://openalex.org/" + self.source_of[i]} if self.source_of.get(i) else None}}
                                       for i in ids]})


class VenueFake(FakeOpenAlex):
    """the scripted OpenAlex plus the sources endpoint with a 2-year mean citedness"""

    def get(self, url, params=None, headers=None, **kwargs):
        if url.endswith("/sources"):
            return Response(200, {"results": [{"id": "https://openalex.org/S9", "summary_stats": {"2yr_mean_citedness": 5.0}}]})
        return super().get(url, params=params, headers=headers, **kwargs)


class LibraryPathOrder(unittest.TestCase):
    def test_the_library_steps_order_as_the_review_does(self):
        """REQ-CTQ-040, REQ-CTQ-042 (verification finding F-04): the venue tie-break counts in code.review_order too.

        Example: W1 and W2 score the same; W2 appeared in a cited venue, so it comes first in the review and in the recording.
        """
        # Given: two hits of one query with equal scores, only W2's venue is cited
        cited = dict(work("W2", "Other two"), primary_location={"source": {"id": "https://openalex.org/S9"}})
        records, hits = [work("W1", "Other one"), cited], {'"x" DevOps': ["W1", "W2"]}
        plan = {"core_term": "DevOps", "concepts": {"c": ["x"]}}
        with tempfile.TemporaryDirectory() as folder:
            def http(name):
                return scholar.ApiHttp(session=VenueFake(records, hits), log=WebLog(os.path.join(folder, name, "log")),
                                       cache=scholar.ResponseCache(os.path.join(folder, name, "cache")), sleep=lambda s: None, max_wait=0)
            # When: the review collects, and the library's three steps run on the same replies
            review = [w["id"] for w in core.collect(plan, http("a"), "2022-11-30", 10)["passed"]]
            second = http("b")
            found = core.review_search(plan, "2022-11-30", http=second, key="")
            snowed = core.review_snowball(found["works"], "DevOps", "2022-11-30", http=second, key="")
            library = core.review_order(found, snowed, "DevOps", limit=10)["passed"]
        # Then: the same order, the cited venue first
        self.assertEqual(review, ["W2", "W1"])
        self.assertEqual(library, review)


class VenueOrder(unittest.TestCase):
    def test_the_bonus_only_separates_equal_scores(self):
        cands = {"W1": {"title": "x", "links": 5, "queries": 0},                                # score 5, no venue value (first by id without a bonus)
                 "W2": {"title": "x", "links": 5, "queries": 0, "venue_citedness": 10.0},      # score 5 + 10/11
                 "W3": {"title": "x", "links": 6, "queries": 0, "venue_citedness": 0.0}}        # score 6
        self.assertEqual(core.order(cands, "devops", 3)["passed"], ["W3", "W2", "W1"])
        cands["W2"]["venue_citedness"] = 1000.0                                                # capped at 10: still below W3
        self.assertEqual(core.order(cands, "devops", 3)["passed"], ["W3", "W2", "W1"])

    def test_without_venue_values_the_order_is_todays(self):
        cands = {"A": {"title": "t", "links": 3, "queries": 1}, "B": {"title": "devops x", "links": 0, "queries": 1}}
        self.assertEqual(core.order(cands, "devops", 2)["passed"], ["B", "A"])                 # REQ-CTQ-040: A 5, B 7

    def test_the_step_returns_citedness_per_work_and_sends_the_key_as_a_header_only(self):
        http = FakeHttp({"W1": "S1", "W2": "S1", "W3": "S2", "W4": None}, {"S1": 2.5, "S2": 0.0})
        out = core.VenueStep(http, key="SECRET").run(["W1", "W2", "W3", "W4"])
        self.assertEqual(out["citedness"], {"W1": 2.5, "W2": 2.5, "W3": 0.0})                  # W4 has no source: no entry
        self.assertEqual(len(http.requests), 2)                                                # one works request, one sources request for the 4 works
        for url, params, headers in http.requests:
            self.assertEqual(headers, {"Authorization": "Bearer SECRET"})
            self.assertNotIn("SECRET", url + json.dumps(params))

    def test_a_used_up_budget_stops_the_step_and_keeps_what_it_has(self):
        http = FakeHttp({"W1": "S1"}, {"S1": 4.0}, used_up_after=1)                           # the works request goes through, the sources request is refused
        out = core.VenueStep(http).run(["W1"])
        self.assertEqual(out["citedness"], {})
        self.assertTrue(out["budget"]["used_up"])
        self.assertEqual(out["budget"]["reset"], "2026-12-22T16:12:00Z")

    def test_candidates_carry_the_value_into_the_order(self):
        searched = {"works": {"W1": {"id": "W1", "title": "a"}, "W2": {"id": "W2", "title": "b"}}, "query_hits": {"W1": 1, "W2": 1}}
        snowed = {"collected": {}, "links": {}}
        _, cands = core.candidates_of(searched, snowed, {"W2": 9.0})
        self.assertEqual(core.order(cands, "", 2)["passed"], ["W2", "W1"])


if __name__ == "__main__":
    unittest.main()
