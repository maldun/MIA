"""
Acceptance tests of the shared review search steps of G-V4.CTXQUALITY slice S1a (A-342, D-1017): TC-CTQ-017 to TC-CTQ-023
(REQ-CTQ-034 to REQ-CTQ-042, REQ-CTQ-050 to REQ-CTQ-053).

The steps run on the real HTTP layer (scholar.ApiHttp with its response cache and web log in a temporary folder) over a scripted OpenAlex
(TR-CTQ-013); keys are made up and the owner's keyring is never read (TR-CTQ-014); expected seeds, links and orders are computed by hand in
the comments (TR-CTQ-015). No check reaches the network. Red until extensions/review/review_steps.py and openalex_access.py are built.

Interface fixed by these tests (the implementer may add, not change):
  review_steps.search_queries(plan) -> [query]                       plan = {"core_term": str, "concepts": {name: [keyword]}}
  review_steps.SearchStep(http, until, key=None, others=()).run(plan) -> {"works": {id: work}, "query_hits": {id: n}, "record": {...}}
  review_steps.SnowballStep(http, until, key=None).run(works, core_term) -> {"seeds": [id], "collected": {id: work}, "links": {id: n}}
  review_steps.order(candidates, core_term, limit) -> {"passed": [id], "left_out": n}   candidates = {id: {"title", "links", "queries"}}
  openalex_access.read_key(secret_tool=..., secret_file=...) -> (key or None, message or None)

Run with: python tests/acceptance/test_review_search_steps.py
"""
import glob
import json
import os
import stat
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                                  # noqa: E402
from fake_openalex import FakeOpenAlex, work                              # noqa: E402
import scholar                                                            # noqa: E402
from web_tools import WebLog                                              # noqa: E402
from extensions.review import review_stages                               # noqa: E402
from extensions.review import review_steps                                # noqa: E402
import openalex_access                                                    # noqa: E402

UNTIL = "2022-11-30"


def stack(session, folder):
    """the real HTTP layer on the scripted session, cache and web log in `folder`, no politeness waits"""
    return scholar.ApiHttp(session=session, log=WebLog(os.path.join(folder, "log")), cache=scholar.ResponseCache(os.path.join(folder, "cache")),
                           sleep=lambda s: None, max_wait=0)


class SearchQueries(unittest.TestCase):
    @mark.req("REQ-CTQ-034", "REQ-CTQ-035", "REQ-CTQ-036")
    def test_queries_of_the_search_step(self):
        """TC-CTQ-017: a keyword without the core term is sent as a phrase plus the core term, twice per query, never with "()".

        Example: core term "DevOps": "risk management" -> '"risk management" DevOps' (default 50 and title-and-abstract 200).
        """
        # Given: core term "DevOps", one keyword holding it, one without, one empty concept
        plan = {"core_term": "DevOps", "concepts": {"DevOps capabilities": ["DevOps practices"], "Processes": ["risk management"], "Categories": []}}
        session = FakeOpenAlex()
        with tempfile.TemporaryDirectory() as folder:
            # When: the search step searches for the plan
            self.assertEqual(review_steps.search_queries(plan), ['"DevOps practices"', '"risk management" DevOps'])
            review_steps.SearchStep(stack(session, folder), UNTIL).run(plan)
        # Then: exactly four requests, each query once with each search mode and size
        self.assertEqual(sorted(session.queries()), sorted([
            ('"DevOps practices"', "default", 50), ('"DevOps practices"', "title_and_abstract", 200),
            ('"risk management" DevOps', "default", 50), ('"risk management" DevOps', "title_and_abstract", 200)]))
        # And: every request is limited to the cut-off
        for _, params, _ in session.openalex():
            self.assertIn("to_publication_date:" + UNTIL, params.get("filter", ""))
        # And: no query holds "()", the combined query included
        self.assertNotIn("()", review_stages.build_queries(plan["concepts"])["combined"])
        for query, _, _ in session.queries():
            self.assertNotIn("()", query)


class BudgetUsedUp(unittest.TestCase):
    @mark.req("REQ-CTQ-053")
    def test_no_openalex_request_after_the_budget_is_used_up(self):
        """TC-CTQ-018: after OpenAlex says its daily budget is used up, the run sends it nothing more; the record names the reset time.

        Example: 429 on the 5th request (query 3, default search) -> queries 4 to 10 send no OpenAlex request; record "16:03 UTC".
        """
        # Given: ten keywords; each query makes two requests, so requests 1 to 4 are queries 1 and 2, request 5 is query 3's first
        plan = {"core_term": "DevOps", "concepts": {"c": ["k%d" % i for i in range(1, 11)]}}
        session = FakeOpenAlex(budget_after=4)
        crossref = scholar.CrossrefClient
        with tempfile.TemporaryDirectory() as folder:
            http = stack(session, folder)
            # When: the search step runs the ten queries, Crossref beside OpenAlex
            result = review_steps.SearchStep(http, UNTIL, others=(crossref(http),)).run(plan)
        # Then: OpenAlex was asked for queries 1 to 3 only (a retry of the refused request is allowed, a request for query 4 or later is not)
        asked = {q for q, _, _ in session.queries()}
        self.assertTrue({'"k1" DevOps', '"k2" DevOps', '"k3" DevOps'} >= asked >= {'"k1" DevOps', '"k2" DevOps', '"k3" DevOps'} - {'"k3" DevOps'})
        self.assertFalse({'"k%d" DevOps' % i for i in range(4, 11)} & asked)
        # And: the other source is still asked for all ten queries
        self.assertEqual(len([r for r in session.requests if "crossref" in r[0]]), 10)
        # And: the record names the used-up budget and its reset time
        budget = result["record"]["openalex_budget"]
        self.assertTrue(budget["used_up"])
        self.assertIn("16:03 UTC", budget["reset"])


class KeyInTheHeaderOnly(unittest.TestCase):
    @mark.req("REQ-CTQ-050", "REQ-CTQ-051")
    def test_the_key_goes_only_into_openalex_headers(self):
        """TC-CTQ-019: the key is sent as "Authorization: Bearer <key>" to OpenAlex only, and never stored in URLs, the cache or the web log.

        Example: key "k1-test", two OpenAlex queries and Crossref -> 4 OpenAlex requests with the header, Crossref without it.
        """
        # Given: a made-up key, two keywords, Crossref in the same run
        plan = {"core_term": "DevOps", "concepts": {"c": ["alpha", "beta"]}}
        session = FakeOpenAlex()
        with tempfile.TemporaryDirectory() as folder:
            http = stack(session, folder)
            # When: the search step runs with the key
            review_steps.SearchStep(http, UNTIL, key="k1-test", others=(scholar.CrossrefClient(http),)).run(plan)
            # Then: every OpenAlex request carries the key in the header, no Crossref request does
            self.assertEqual(len(session.openalex()), 4)
            for _, _, headers in session.openalex():
                self.assertEqual(headers.get("Authorization"), "Bearer k1-test")
            for url, _, headers in session.requests:
                if "crossref" in url:
                    self.assertNotIn("Authorization", headers)
            # And: the key is in no request URL or parameter, no cache file and no web-log line
            for url, params, _ in session.requests:
                self.assertNotIn("k1-test", url + json.dumps(params))
            for path in glob.glob(os.path.join(folder, "**", "*"), recursive=True):
                self.assertNotIn("k1-test", path)
                if os.path.isfile(path):
                    with open(path, encoding="utf-8", errors="replace") as fp:
                        self.assertNotIn("k1-test", fp.read(), path)
        # And: without a key, no Authorization header at all
        bare = FakeOpenAlex()
        with tempfile.TemporaryDirectory() as folder:
            review_steps.SearchStep(stack(bare, folder), UNTIL).run(plan)
        self.assertTrue(all("Authorization" not in h for _, _, h in bare.openalex()))


class WhereTheKeyIsRead(unittest.TestCase):
    @mark.req("REQ-CTQ-052")
    def test_key_from_the_keyring_or_a_private_secret_file(self):
        """TC-CTQ-020: the key comes from the keyring entry (service openalex, user mia), else from a secret file only its owner can read.

        Example: fake keyring -> "k1-test"; file at 0600 -> "k2-test"; file at 0644 -> no key and a message naming the file and mode.
        """
        with tempfile.TemporaryDirectory() as folder:
            # Given: a fake secret-tool that answers only for service openalex, user mia, and a secret file
            tool = os.path.join(folder, "secret-tool")
            with open(tool, "w") as fp:
                fp.write('#!/bin/sh\n[ "$1 $2 $3 $4 $5" = "lookup service openalex user mia" ] && printf k1-test\n')
            os.chmod(tool, 0o755)
            secret = os.path.join(folder, "openalex_key")
            with open(secret, "w") as fp:
                fp.write("k2-test\n")
            missing = os.path.join(folder, "no-such-tool")
            # When / Then: (a) the keyring answers
            self.assertEqual(openalex_access.read_key(secret_tool=tool, secret_file=secret)[0], "k1-test")
            # (b) no keyring, file at 0600
            os.chmod(secret, stat.S_IRUSR | stat.S_IWUSR)
            self.assertEqual(openalex_access.read_key(secret_tool=missing, secret_file=secret)[0], "k2-test")
            # And: (c) no keyring, file at 0644: no key, and the message names the file and its mode but not the key
            os.chmod(secret, 0o644)
            key, message = openalex_access.read_key(secret_tool=missing, secret_file=secret)
            self.assertIsNone(key)
            self.assertIn(secret, message)
            self.assertIn("644", message)
            self.assertNotIn("k2-test", message)


class SeedsAndSnowball(unittest.TestCase):
    @mark.req("REQ-CTQ-037", "REQ-CTQ-038", "REQ-CTQ-039")
    def test_seeds_snowball_and_links(self):
        """TC-CTQ-021: seeds have the core term in the title; references and citing works are collected by the cut-off; links are counted.

        Example: S1 and S2 are seeds; W1 (cited by S1 and S2) and W3 (cites S1 and S2) are kept with 2 links each; W2 2023 and W4 2024 are not.
        """
        # Given: the found works and the citation links of the scenario (core term "DevOps")
        records = [work("S1", "DevOps adoption", refs=("W1", "W2")), work("S2", "devops in banks", refs=("W1",)), work("A", "Agile teams"),
                   work("W1", "Release cycles", "2020-03-01"), work("W2", "Platform teams", "2023-02-01"),
                   work("W3", "Pipelines in practice", "2021-05-01", refs=("S1", "S2")), work("W4", "Late study", "2024-01-01", refs=("S1",))]
        session = FakeOpenAlex(works=records)
        found = {w["id"].rsplit("/", 1)[-1]: {"id": w["id"].rsplit("/", 1)[-1], "title": w["title"]} for w in records[:3]}
        with tempfile.TemporaryDirectory() as folder:
            # When: the snowball step runs on the found works
            result = review_steps.SnowballStep(stack(session, folder), UNTIL).run(found, "DevOps")
        # Then: the seeds are S1 and S2 (case ignored), not "Agile teams"
        self.assertEqual(sorted(result["seeds"]), ["S1", "S2"])
        # And: W1 and W3 are collected; W2 (2023) and W4 (2024) are past the cut-off
        self.assertEqual(sorted(result["collected"]), ["W1", "W3"])
        # And: W1 is cited by S1 and S2 -> 2; W3 cites S1 and S2 -> 2
        self.assertEqual(result["links"]["W1"], 2)
        self.assertEqual(result["links"]["W3"], 2)


class OrderAndLimit(unittest.TestCase):
    @mark.req("REQ-CTQ-040", "REQ-CTQ-041")
    def test_order_by_score_and_screening_limit(self):
        """TC-CTQ-022: the order is links + 2 x queries + 5 x core term in the title, ties by work id; the first `limit` go to screening.

        Example: A 3+2=5, B 0+2+5=7, C 2+2=4, D 0+4=4 -> B, A, C, D; limit 3 -> B, A, C pass and 1 is left out.
        """
        # Given: the four works of the scenario, scores computed by hand in the comments
        candidates = {"A": {"title": "Cloud release work", "links": 3, "queries": 1},      # 3 + 2 x 1 = 5
                      "B": {"title": "DevOps for banks", "links": 0, "queries": 1},        # 0 + 2 x 1 + 5 = 7
                      "C": {"title": "Pipelines", "links": 2, "queries": 1},               # 2 + 2 x 1 = 4
                      "D": {"title": "Release trains", "links": 0, "queries": 2}}          # 0 + 2 x 2 = 4, after C by id
        # When: the order step runs with an abstract limit of 3
        result = review_steps.order(candidates, "DevOps", limit=3)
        # Then: B, A, C go to the screening
        self.assertEqual(result["passed"], ["B", "A", "C"])
        # And: the record counts one left out
        self.assertEqual(result["left_out"], 1)


class OneVersionPerStep(unittest.TestCase):
    STEPS = ("code.review_search", "code.review_snowball", "code.review_order", "code.read_paper")

    @mark.req("REQ-CTQ-042")
    def test_each_shared_step_once_with_one_version(self):
        """TC-CTQ-023: each shared step is one library entry, and every workflow that uses it names the same version.

        Example: review.search@N and ctxquality's recording both use "code.review_search@1".
        """
        # Given: the library as checked in
        uses = {}
        for path in glob.glob(os.path.join(REPO, "library", "pipelines", "*", "*.json")):
            with open(path, encoding="utf-8") as fp:
                entry = json.load(fp)
            for node in entry.get("nodes") or []:
                name, _, version = (node.get("use") or "").partition("@")
                if name in self.STEPS:
                    uses.setdefault(name, set()).add((entry["id"], version))
        # When / Then: each step is one entry in the node library and is used by at least two workflows with one version
        for step in self.STEPS:
            self.assertTrue(os.path.isdir(os.path.join(REPO, "library", "nodes", step)), step)
            pipelines = {p for p, _ in uses.get(step, set())}
            versions = {v for _, v in uses.get(step, set())}
            self.assertGreaterEqual(len(pipelines), 2, "%s used by %s" % (step, sorted(pipelines)))
            self.assertEqual(len(versions), 1, "%s in versions %s" % (step, sorted(versions)))


if __name__ == "__main__":
    unittest.main()
