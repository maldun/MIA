"""Own checks of the snowball, order and collect steps (G-V4.CTXQUALITY S1a, T-S1a-03)."""
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from fake_openalex import FakeOpenAlex, Response, work                              # noqa: E402
import scholar                                                            # noqa: E402
from web_tools import WebLog                                              # noqa: E402
from extensions.review import review_steps                                # noqa: E402

UNTIL = "2022-11-30"


def stack(session, folder):
    return scholar.ApiHttp(session=session, log=WebLog(os.path.join(folder, "log")), cache=scholar.ResponseCache(os.path.join(folder, "cache")),
                           sleep=lambda s: None, max_wait=0)


class StrictOpenAlex(FakeOpenAlex):
    """as the live API: an id in openalex_id: or cites: that is no OpenAlex id makes the whole request a 400"""

    def get(self, url, params=None, headers=None, **kwargs):
        for part in ((params or {}).get("filter") or "").split(","):
            name, _, value = part.partition(":")
            if name in ("openalex_id", "cites") and not all(re.fullmatch(r"W\d+", i) for i in value.split("|")):
                self.requests.append((url, dict(params), dict(headers or {})))
                return Response(400, {"error": "Invalid query parameters error."})
        return super().get(url, params=params, headers=headers, **kwargs)


class OtherSource:
    name = "crossref"

    def search(self, query, limit=10, until=None, since=None):
        return [{"doi": "10.1000/x1", "title": "DevOps elsewhere", "date": "2020-01-01"}]


class OtherSources(unittest.TestCase):
    def test_a_work_of_another_source_is_never_asked_from_openalex_by_its_doi(self):
        """REQ-CTQ-038, REQ-CTQ-040 (verification finding F-01): a DOI in an id filter lost the whole request.

        Example: Crossref's "DevOps elsewhere" (id 10.1000/x1) beside W1, which W2 cites: no filter holds the DOI, W2 is collected.
        """
        # Given: one OpenAlex hit cited by W2, one hit of another source whose title makes it a seed too
        records = [work("W1", "DevOps one"), work("W2", "Other", refs=("W1",))]
        session = StrictOpenAlex(works=records, results={'"DevOps"': ["W1"]})
        with tempfile.TemporaryDirectory() as folder:
            # When
            result = review_steps.collect({"core_term": "DevOps", "concepts": {"c": ["DevOps"]}}, stack(session, folder), UNTIL, 10, others=(OtherSource(),))
        # Then: no request was refused, no filter names the DOI
        self.assertEqual(result["record"]["errors"], {})
        self.assertEqual([p["filter"] for _, p, _ in session.openalex() if "10.1000" in p.get("filter", "")], [])
        # And: W2 is collected and the other source's work is still a candidate
        self.assertEqual(sorted(w["id"] for w in result["passed"]), ["10.1000/x1", "W1", "W2"])


class Snowball(unittest.TestCase):
    def test_a_seed_is_not_collected_and_filters_carry_the_cut_off(self):
        """REQ-CTQ-038, REQ-CTQ-039: seeds citing each other are not collected; every request has the cut-off; refs come from found works.

        Example: S1 cites S2 (both seeds) and W1; the found S1 carries its refs, so only W1 is asked for and has 1 link.
        """
        # Given: S1 (with refs in the found record) cites seed S2 and W1
        records = [work("S1", "DevOps one", refs=("S2", "W1")), work("S2", "DevOps two"), work("W1", "Other", "2020-01-01")]
        found = {"S1": {"id": "S1", "title": "DevOps one", "refs": ["S2", "W1"]}, "S2": {"id": "S2", "title": "DevOps two", "refs": []}}
        session = FakeOpenAlex(works=records)
        with tempfile.TemporaryDirectory() as folder:
            # When
            result = review_steps.SnowballStep(stack(session, folder), UNTIL).run(found, "devops")
        # Then: only W1 is collected, with one link (S1); S1 cites S2 but S2 is a seed
        self.assertEqual(sorted(result["collected"]), ["W1"])
        self.assertEqual(result["links"], {"W1": 1})
        # And: every request carries the cut-off
        for _, params, _ in session.openalex():
            self.assertIn("to_publication_date:" + UNTIL, params["filter"])

    def test_references_are_fetched_in_batches_of_100(self):
        """REQ-CTQ-038: 150 referenced works need two openalex_id requests.

        Example: one seed citing W0..W149 -> 2 id requests (100 + 50) and 1 cites request.
        """
        # Given
        refs = ["W%d" % n for n in range(150)]
        records = [work("S1", "DevOps", refs=refs)] + [work(r, "t") for r in refs]
        session = FakeOpenAlex(works=records)
        with tempfile.TemporaryDirectory() as folder:
            # When
            result = review_steps.SnowballStep(stack(session, folder), UNTIL).run({"S1": {"id": "S1", "title": "DevOps", "refs": refs}}, "DevOps")
        # Then
        self.assertEqual(len(result["collected"]), 150)
        sizes = [len(p["filter"].split(",")[0].split(":", 1)[1].split("|")) for _, p, _ in session.openalex() if p["filter"].startswith("openalex_id")]
        self.assertEqual(sizes, [100, 50])

    def test_no_request_after_the_budget_is_used_up(self):
        """REQ-CTQ-053: the snowball stops asking OpenAlex once the budget is used up and records it.

        Example: the first request is answered with 429 -> exactly 1 request, budget used_up.
        """
        # Given
        session = FakeOpenAlex(works=[work("S1", "DevOps", refs=("W1",))], budget_after=0)
        step = review_steps.SnowballStep(None, UNTIL)
        with tempfile.TemporaryDirectory() as folder:
            step.http = stack(session, folder)
            # When
            result = step.run({"S1": {"id": "S1", "title": "DevOps", "refs": ["W1"]}}, "DevOps")
        # Then
        self.assertEqual(session.openalex_requests, 1)
        self.assertTrue(step.budget["used_up"])
        self.assertEqual(result["collected"], {})


class Order(unittest.TestCase):
    def test_ties_by_id_and_limit_larger_than_the_candidates(self):
        """REQ-CTQ-040, REQ-CTQ-041: equal scores sort by id; a limit above the count leaves nothing out.

        Example: B and A both score 2 (1 query each) -> A, B; limit 5 for 2 candidates -> 0 left out.
        """
        # Given: scores 2 and 2
        candidates = {"B": {"title": "x", "links": 0, "queries": 1}, "A": {"title": "y", "links": 0, "queries": 1}}
        # When
        result = review_steps.order(candidates, "DevOps", limit=5)
        # Then
        self.assertEqual(result, {"passed": ["A", "B"], "left_out": 0})


class Collect(unittest.TestCase):
    def test_search_snowball_and_order_together(self):
        """REQ-CTQ-037 to REQ-CTQ-041: the union is ordered by links, query hits and the core term; the record counts the stages.

        Example: S1 "DevOps" found by the one query in 2 modes (2 queries x 2 = 4, + 5 name = 9); W1 cited by S1 (1 link = 1); limit 1 -> S1, 1 left out.
        """
        # Given
        records = [work("S1", "DevOps start", refs=("W1",)), work("W1", "Release", "2020-01-01")]
        session = FakeOpenAlex(works=records, results={'"ci" DevOps': ["S1"]})
        plan = {"core_term": "DevOps", "concepts": {"a": ["ci"]}}
        with tempfile.TemporaryDirectory() as folder:
            # When
            result = review_steps.collect(plan, stack(session, folder), UNTIL, 1)
        # Then
        self.assertEqual([w["id"] for w in result["passed"]], ["S1"])
        record = result["record"]
        self.assertEqual((record["found"], record["seeds"], record["collected"], record["left_out"]), (1, 1, 1, 1))
        self.assertFalse(record["openalex_budget"]["used_up"])


if __name__ == "__main__":
    unittest.main()
