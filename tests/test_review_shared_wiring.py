"""TC-CTQ-023, TC-WFM-018 (REQ-CTQ-042, REQ-WFM-018): the review runs the shared steps (search with the core term, snowball, order) and the shared reader; the library lists them once.
Scripted model replies, the real HTTP layer over tests/helpers/fake_openalex.py, no network, no key. Run: python tests/test_review_shared_wiring.py"""
import datetime
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                  # noqa: E402
from fake_openalex import FakeOpenAlex, work                              # noqa: E402
from core import Core                                                     # noqa: E402
from library import Library                                               # noqa: E402
import mia_registrations                                                  # noqa: E402
import paper_reader                                                       # noqa: E402
import review_steps_core                                                  # noqa: E402
import scholar                                                            # noqa: E402
from web_tools import WebLog                                              # noqa: E402
from extensions.review import review_chat as rc                           # noqa: E402
from extensions.review.fulltext import FullTextSource                     # noqa: E402

TODAY = datetime.date(2026, 10, 28)
WORKS = [work("W1", "Graph colouring in practice", refs=("W2",), doi="10.1/w1"), work("W2", "Colouring theory", doi="10.1/w2"), work("W3", "Timetabling", doi="10.1/w3")]
RESULTS = {'"graph colouring"': ["W1"], '"timetabling" Graph': ["W3"]}


def skills(calls):
    def run_skill(name, inputs):
        calls.append(name)
        if name == "review_keywords":
            return {"core_term": "Graph", "concepts": [{"name": "m", "keywords": ["graph colouring", "timetabling"]}], "criteria": []}
        if name == "review_core_term":
            return {"core_term": "Graph"}
        if name == "review_abstract":
            return {"grade": 3, "decision": "include", "reason": "", "quote": "", "statement": ""}
        if name == "review_summary":
            return {"found": [], "coverage": "thin", "gaps": []}
        raise AssertionError("unexpected skill " + name)
    return run_skill


def review(session, folder, replies=("yes", "no")):
    http = scholar.ApiHttp(session=session, log=WebLog(os.path.join(folder, "log")), cache=scholar.ResponseCache(os.path.join(folder, "cache")), sleep=lambda s: None, max_wait=0)
    searcher = scholar.Scholar([scholar.OpenAlexClient(http), scholar.CrossrefClient(http)])
    answers = list(replies)
    calls = []
    out = rc.run_review("How to colour? until 2026-01-01", skills(calls), searcher, lambda w: None, lambda text: answers.pop(0) if answers else None, today=TODAY)
    return out, calls


class ReviewUsesTheSharedSteps(unittest.TestCase):
    @mark.req("REQ-WFM-018", "REQ-CTQ-042")
    def test_the_search_stage_searches_snowballs_and_orders(self):
        """TC-WFM-018: the search stage asks OpenAlex with the core term, follows the references of the works that name it, and screens all of them.

        Example: core term "Graph": "timetabling" is asked as '"timetabling" Graph'; W2 comes in only as a reference of W1 (title with "Graph").
        """
        # Given: three works, W1 names the core term and cites W2; two keywords
        session = FakeOpenAlex(WORKS, RESULTS)
        with tempfile.TemporaryDirectory() as folder:
            # When: the review runs, the user agrees to the keywords and refuses the full texts
            out, calls = review(session, folder)
        # Then: the queries are those of the search step
        asked = {q for q, _, _ in session.queries()}
        self.assertEqual(asked, {'"graph colouring"', '"timetabling" Graph'})
        # And: W2 was fetched as a reference, so three works were found and screened
        self.assertEqual(calls.count("review_abstract"), 3)
        self.assertNotIn("OpenAlex's daily budget", out)

    @mark.req("REQ-CTQ-053")
    def test_a_used_up_budget_is_named_in_the_result(self):
        """TC-CTQ-018: the result names the used-up OpenAlex budget and its reset time.

        Example: 429 from the second request on -> "OpenAlex's daily budget was used up ... 16:03 UTC".
        """
        # Given: OpenAlex refuses from its second request
        session = FakeOpenAlex(WORKS, RESULTS, budget_after=1)
        with tempfile.TemporaryDirectory() as folder:
            # When: the review runs
            out, _ = review(session, folder)
        # Then: the result tells it
        self.assertIn("OpenAlex's daily budget was used up", out)
        self.assertIn("16:03 UTC", out)


class RegistryAndLibrary(unittest.TestCase):
    @mark.req("REQ-CTQ-042")
    def test_the_steps_are_registered_once(self):
        """TC-CTQ-023: MIA hands the four step functions to the core in her registry, the objects of the two step modules, and a Core built with it knows them.

        Example: registry().functions()["review_order"] is review_steps_core.review_order.
        """
        # Given: a Core with MIA's registry
        registry = mia_registrations.registry()
        with tempfile.TemporaryDirectory() as folder:
            core = Core(os.path.join(os.path.dirname(HERE), "skills"), Library(os.path.join(os.path.dirname(HERE), "library")), folder, model=None, registry=registry)
        # When / Then
        for name, module in (("review_search", review_steps_core), ("review_snowball", review_steps_core), ("review_order", review_steps_core), ("read_paper", paper_reader)):
            self.assertIs(registry.functions()[name], getattr(module, name))
            self.assertIs(core.runner.functions[name], getattr(module, name))

    @mark.req("REQ-CTQ-042")
    def test_the_order_node_takes_the_results_of_the_two_steps_before_it(self):
        """TC-CTQ-023: review_order merges the search and snowball results into candidates and orders them.

        Example: A found by two queries, B only linked to a seed twice, both without the core term: A scores 4, B scores 2.
        """
        # Given: the results of the two steps
        found = {"works": {"A": {"id": "A", "title": "a"}}, "query_hits": {"A": 2}}
        snowed = {"collected": {"B": {"id": "B", "title": "b"}}, "links": {"B": 2}, "seeds": []}
        # When
        result = review_steps_core.review_order(found, snowed, "Core", limit=1)
        # Then
        self.assertEqual(result["passed"], ["A"])
        self.assertEqual(result["left_out"], 1)
        self.assertEqual(sorted(result["works"]), ["A", "B"])


class FullTextReadsPdfsWithTheSharedReader(unittest.TestCase):
    @mark.req("REQ-CTQ-043", "REQ-CTQ-044")
    def test_a_pdf_is_read_by_the_shared_reader_and_its_sections_are_used(self):
        """TC-CTQ-023: without a converter handed in, the PDF goes to paper_reader.read_pdf and the sections of its cut are the sections of the full text.

        Example: sections Introduction and Conclusion, fallback "Docling not available" -> sections of those names, the conclusion text.
        """
        # Given: a reader that says what it read, a PDF page
        read = {"sections": [("Introduction", "Why."), ("Conclusion", "Done well.")], "conclusion": "Conclusion", "text": "Introduction\nWhy.\nConclusion\nDone well.", "fallback": "Docling not available: x"}
        seen = []

        configs = []

        def reader(path, timeout=None, config=None):
            configs.append(config)
            with open(path, "rb") as fp:
                seen.append(fp.read())
            return read
        page = {"content_type": "application/pdf", "body": b"%PDF-1.4 x", "text": "", "url": "https://oa.example/p.pdf", "truncated": False}
        source = FullTextSource(lambda url, accept=None, max_bytes=None: page, extract_text=lambda t: {"text": t}, injection_signals=lambda t: [])
        # When
        with mock.patch.object(paper_reader, "read_pdf", reader):
            out = source({"doi": "10.1/a", "title": "A", "oa_url": "https://oa.example/p.pdf"})
        # Then
        self.assertEqual(seen, [b"%PDF-1.4 x"])
        # REQ-CTQ-055: the review's own path reads through the app's setup_cfg.json, so the option reaches it
        self.assertEqual([os.path.basename(c) for c in configs], ["setup_cfg.json"] if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(paper_reader.__file__)), "setup_cfg.json")) else ["setup_cfg.example.json"])
        self.assertEqual([s["name"] for s in out["sections"]], ["Introduction", "Conclusion"])
        self.assertEqual(out["conclusion"], "Done well.")
        self.assertEqual(out["fallback"], "Docling not available: x")

    @mark.req("REQ-CTQ-044")
    def test_a_work_without_an_open_access_link_is_not_read(self):
        """TC-CTQ-023: the open-access-only rule stays: no link, no fetch, no reader.

        Example: a work without oa_url -> None and the note "no open access link".
        """
        # Given / When
        source = FullTextSource(lambda *a, **k: self.fail("fetched"))
        with mock.patch.object(paper_reader, "read_pdf", lambda p: self.fail("read")):
            out = source({"doi": "10.1/a", "title": "A"})
        # Then
        self.assertIsNone(out)
        self.assertEqual(source.notes["10.1/a"], "no open access link")


if __name__ == "__main__":
    unittest.main()
