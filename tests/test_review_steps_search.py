"""Own checks of the search step (G-V4.CTXQUALITY S1a, T-S1a-02): query building and the work records."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from fake_openalex import FakeOpenAlex, work                              # noqa: E402
import scholar                                                            # noqa: E402
from web_tools import WebLog                                              # noqa: E402
from extensions.review import review_stages, review_steps                 # noqa: E402


def stack(session, folder):
    return scholar.ApiHttp(session=session, log=WebLog(os.path.join(folder, "log")), cache=scholar.ResponseCache(os.path.join(folder, "cache")),
                           sleep=lambda s: None, max_wait=0)


class SearchQueries(unittest.TestCase):
    def test_queries_are_unique_and_keep_the_order(self):
        """REQ-CTQ-034: a keyword in two concepts is searched once; the case of the core term is ignored.

        Example: "DEVOPS culture" holds the core term; "risk" in two concepts gives one query.
        """
        # Given: two concepts sharing a keyword
        plan = {"core_term": "DevOps", "concepts": {"a": ["DEVOPS culture", "risk"], "b": ["risk"]}}
        # When / Then: unique, in order, the core term only where missing
        self.assertEqual(review_steps.search_queries(plan), ['"DEVOPS culture"', '"risk" DevOps'])

    def test_combined_query_leaves_empty_concepts_out(self):
        """REQ-CTQ-036: an empty concept adds no "()" group.

        Example: {"a": ["x"], "b": []} -> '("x")'.
        """
        # When
        queries = review_stages.build_queries({"a": ["x"], "b": []})
        # Then
        self.assertEqual(queries["combined"], '("x")')

    def test_works_and_query_hits(self):
        """REQ-CTQ-035: works are keyed by short OpenAlex id; hits count distinct (mode, query) pairs.

        Example: W1 is found by both modes of one query -> 2 hits, references as short ids.
        """
        # Given: one query that finds W1 in both modes
        records = [work("W1", "DevOps study", refs=("W9",), doi="10.1/x")]
        session = FakeOpenAlex(works=records, results={'"alpha" DevOps': ["W1"]})
        plan = {"core_term": "DevOps", "concepts": {"c": ["alpha"]}}
        with tempfile.TemporaryDirectory() as folder:
            # When
            result = review_steps.SearchStep(stack(session, folder), "2022-11-30").run(plan)
        # Then
        # the record is the full scholar.py record (abstract, link, ...) plus id and refs: the review screens from it
        self.assertEqual({k: result["works"]["W1"][k] for k in ("id", "doi", "title", "date", "refs")},
                         {"id": "W1", "doi": "10.1/x", "title": "DevOps study", "date": "2020-01-01", "refs": ["W9"]})
        self.assertIn("abstract", result["works"]["W1"])
        self.assertEqual(result["query_hits"], {"W1": 2})


if __name__ == "__main__":
    unittest.main()
