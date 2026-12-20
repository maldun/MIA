"""
Unit tests of the OpenAlex access of G-V4.CTXQUALITY S1a (openalex_access.py and its use in scholar.py): the key goes out as a header only, never into
the cache or the web log, and a used-up daily budget stops the requests at once. Keys are made up, the owner's keyring is never read, no network.
Run with the MIA virtualenv: python tests/test_openalex_access.py
"""
import glob
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                  # noqa: E402
from fake_openalex import FakeOpenAlex, Response, work    # noqa: E402
import openalex_access                                    # noqa: E402
import scholar                                            # noqa: E402
from web_tools import WebLog                              # noqa: E402


def stack(session, folder):
    return scholar.ApiHttp(session=session, log=WebLog(os.path.join(folder, "log")), cache=scholar.ResponseCache(os.path.join(folder, "cache")),
                           sleep=lambda s: None, max_wait=0)


def everything_written(folder):
    text = ""
    for path in glob.glob(os.path.join(folder, "**", "*"), recursive=True):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fp:
                text += fp.read()
    return text


class KeyHeader(unittest.TestCase):
    @mark.req("REQ-CTQ-050", "REQ-CTQ-051")
    def test_header_only_with_a_key_and_never_in_cache_or_log(self):
        """TC-CTQ-019 (REQ-CTQ-050, REQ-CTQ-051): the key is sent as a bearer header, and appears in no URL, cache file or log line.

        Example: key "k1-test" -> header "Bearer k1-test"; no key -> no Authorization header.
        """
        with tempfile.TemporaryDirectory() as folder:
            # Given: a scripted OpenAlex with one work, one client with a key and one without
            session = FakeOpenAlex(works=[work("W1", "Release cycles")], results={"devops": ["W1"]})
            http = stack(session, folder)
            # When: both clients search
            scholar.OpenAlexClient(http, key="k1-test").search("devops")
            scholar.OpenAlexClient(http).search("devops again")
            # Then: the first request has the header, the second has none
            self.assertEqual(session.requests[0][2].get("Authorization"), "Bearer k1-test")
            self.assertNotIn("Authorization", session.requests[1][2])
            # And: the key is in no URL or parameter sent, no cache file and no log line
            self.assertNotIn("k1-test", repr([(u, p) for u, p, _ in session.requests]))
            self.assertNotIn("k1-test", everything_written(folder))

    def test_headers_helper(self):
        """REQ-CTQ-050: no key, no header.

        Example: headers("k") -> {"Authorization": "Bearer k"}; headers(None) and headers("") -> {}.
        """
        # When / Then
        self.assertEqual(openalex_access.headers("k"), {"Authorization": "Bearer k"})
        self.assertEqual(openalex_access.headers(None), {})
        self.assertEqual(openalex_access.headers(""), {})


class BudgetAnswer(unittest.TestCase):
    @mark.req("REQ-CTQ-053")
    def test_used_up_budget_is_not_retried(self):
        """TC-CTQ-018 (REQ-CTQ-053): a 429 saying the budget is used up raises BudgetUsedUp with the reset time and makes one request only.

        Example: the real body "... resets at 16:03 UTC ..." -> BudgetUsedUp.reset == "16:03 UTC", 1 request.
        """
        with tempfile.TemporaryDirectory() as folder:
            # Given: an OpenAlex whose budget is used up from the first request on
            session = FakeOpenAlex(budget_after=0)
            client = scholar.OpenAlexClient(stack(session, folder))
            # When: a search runs
            with self.assertRaises(scholar.BudgetUsedUp) as caught:
                client.search("devops")
            # Then: the reset time is named, the error is a ScholarError, and no retry was made
            self.assertEqual(caught.exception.reset, "16:03 UTC")
            self.assertIsInstance(caught.exception, scholar.ScholarError)
            self.assertEqual(session.openalex_requests, 1)

    @mark.req("REQ-CTQ-053")
    def test_ordinary_429_still_retries_once(self):
        """REQ-CTQ-053: any other 429 keeps the single retry and then the plain ScholarError.

        Example: a 429 with body "slow down" twice -> 2 requests, ScholarError that is not BudgetUsedUp.
        """
        class Slow(FakeOpenAlex):
            def get(self, url, params=None, headers=None, timeout=None, **_):
                self.requests.append((url, params, headers))
                return Response(429, {"message": "slow down"})

        with tempfile.TemporaryDirectory() as folder:
            # Given: an OpenAlex that always asks to slow down
            session = Slow()
            # When: a search runs
            with self.assertRaises(scholar.ScholarError) as caught:
                scholar.OpenAlexClient(stack(session, folder)).search("devops")
            # Then: two requests (one retry), and not the budget error
            self.assertNotIsInstance(caught.exception, scholar.BudgetUsedUp)
            self.assertEqual(len(session.requests), 2)


if __name__ == "__main__":
    unittest.main()
