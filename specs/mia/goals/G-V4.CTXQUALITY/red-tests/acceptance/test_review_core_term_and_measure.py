"""
Acceptance tests of the core term and the search measure of G-V4.CTXQUALITY slice S1a (A-342): TC-CTQ-027 (REQ-CTQ-054) and TC-CTQ-028 (HR-030).

The deterministic part of TC-CTQ-027 (the schema refuses a reply without core_term, the plan carries it) runs always. Its real part runs only
with MIA_REAL_MODEL=1 on MP-light, started by the main session after telling the other sessions (TR-CTQ-017). TC-CTQ-028 runs only with
MIA_REAL_OPENALEX=1 against live OpenAlex with the owner's key, at most $0.50 (TR-CTQ-018). Red until the keyword step gives core_term and
review_steps.collect exists.

Interface fixed by these tests (the implementer may add, not change):
  review_models.plan_keyword_plan(run_skill, question) -> {"core_term": str, "concepts": {name: [keyword]}, "criteria": [...]}
  review_steps.collect(plan, http, until, limit, key=None) -> {"passed": [work], "record": {...}}     work has "doi" and "title"

Run with: python tests/acceptance/test_review_core_term_and_measure.py
"""
import glob
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))

from markers import mark                                       # noqa: E402
import schema_check                                            # noqa: E402
from extensions.review import review_models                    # noqa: E402

STATE = os.path.expanduser("~/.local/state/mia-live/ctxquality")
QUESTIONS = ("q1", "q2", "q3", "q4")


def keyword_node():
    """the newest version of the keyword step's library node"""
    paths = glob.glob(os.path.join(REPO, "library", "nodes", "view.review_keywords", "*.json"))
    with open(max(paths, key=lambda p: int(os.path.basename(p).split(".")[0])), encoding="utf-8") as fp:
        return json.load(fp)


class CoreTermInTheKeywordStep(unittest.TestCase):
    REPLY = {"concepts": [{"name": "DevOps capabilities", "keywords": ["DevOps practices"]}],
             "criteria": [{"code": "off_topic", "text": "The work is not about DevOps."}]}

    @mark.req("REQ-CTQ-054")
    def test_schema_refuses_a_reply_without_core_term(self):
        """TC-CTQ-027 (schema): the keyword step's schema requires core_term; the plan carries the term the step gave.

        Example: a reply without core_term has schema problems; with core_term "DevOps" the plan's core_term is "DevOps".
        """
        # Given: the keyword step's newest schema
        schema = keyword_node()["body"]["schema"]
        # When / Then: a reply without core_term is refused
        self.assertTrue(schema_check.check(self.REPLY, schema))
        # And: with core_term it passes, and the plan carries it
        reply = dict(self.REPLY, core_term="DevOps")
        self.assertEqual(schema_check.check(reply, schema), [])
        plan = review_models.plan_keyword_plan(lambda name, inputs: reply, "How do DevOps capabilities relate to …?")
        self.assertEqual(plan["core_term"], "DevOps")
        self.assertEqual(plan["concepts"], {"DevOps capabilities": ["DevOps practices"]})

    @unittest.skipUnless(os.environ.get("MIA_REAL_MODEL") == "1", "real model run: MIA_REAL_MODEL=1, main session only (TR-CTQ-017)")
    @mark.req("REQ-CTQ-054")
    def test_core_term_on_the_devops_questions(self):
        """TC-CTQ-027 (eval): on MP-light, 3 runs per DevOps question give the core term "DevOps" in 12 of 12 runs.

        Example: q1 "How do DevOps capabilities relate to the technical processes …" -> core_term "DevOps".
        """
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))
        from real_runs import keyword_runner                       # the product's Core on Ollama, MP-light pinned by digest
        # Given: the four questions of corpus-2022-11 and the pinned model
        with open(os.path.join(STATE, "corpus-2022-11", "keywords.json"), encoding="utf-8") as fp:
            questions = {q: v["question"] for q, v in json.load(fp)["questions"].items()}
        run_skill, pin = keyword_runner()
        # When: the keyword step runs 3 times per question
        terms = [review_models.plan_keyword_plan(run_skill, questions[q])["core_term"] for q in QUESTIONS for _ in range(3)]
        # Then: the core term is "DevOps" in 12 of 12 runs
        self.assertEqual(sum(t.strip().lower() == "devops" for t in terms), 12, "%s on %s" % (terms, pin))


class SearchMeasure(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("MIA_REAL_OPENALEX") == "1", "live OpenAlex: MIA_REAL_OPENALEX=1, main session only (TR-CTQ-018)")
    @mark.req("REQ-CTQ-034", "REQ-CTQ-035", "REQ-CTQ-037", "REQ-CTQ-038", "REQ-CTQ-039", "REQ-CTQ-040", "REQ-CTQ-041")
    def test_gold_studies_within_the_first_800(self):
        """TC-CTQ-028 (HR-030): the search steps bring at least 45 of amaro-2025's 102 included studies within the first 800 works.

        Example: today's search 8 of 102; the steps in the experiments 54 of 102.
        """
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))
        from real_runs import openalex_http                         # the real HTTP layer with the owner's key from the keyring
        # Given: the owner-checked keywords with core term "DevOps", the gold list and the cut-off
        with open(os.path.join(STATE, "corpus-2022-11", "keywords.json"), encoding="utf-8") as fp:
            questions = json.load(fp)["questions"]
        with open(os.path.join(STATE, "search", "gold-amaro-included.json"), encoding="utf-8") as fp:
            gold = json.load(fp)["works"]
        plan = {"core_term": "DevOps", "concepts": {}}
        for q in QUESTIONS:
            for name, words in questions[q]["concepts"].items():
                plan["concepts"].setdefault(name, [])
                plan["concepts"][name] += [w for w in words if w not in plan["concepts"][name]]
        http, key = openalex_http()
        # When: search, snowball and order run for Q1 to Q4 together with an abstract limit of 800
        result = review_steps_collect(plan, http, key)
        # Then: at least 45 of the 102 gold studies are among the first 800, matched by DOI or the start of the title
        found = matched(result["passed"], gold)
        self.assertGreaterEqual(len(found), 45, "%d of 102" % len(found))
        # And: the record shows OpenAlex's budget used by the run
        self.assertIn("openalex_budget", result["record"])


def review_steps_collect(plan, http, key):
    from extensions.review import review_steps
    return review_steps.collect(plan, http, "2022-11-30", 800, key=key)


def matched(works, gold):
    def norm(s):
        return " ".join(re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split())
    dois = {(w.get("doi") or "").lower().replace("https://doi.org/", "") for w in works}
    heads = [" ".join(norm(w.get("title")).split()[:8]) for w in works if len(norm(w.get("title")).split()) >= 5]
    return {g["ref"] for g in gold if (g["doi"] and g["doi"] in dois) or any(h and h in norm(g["entry"]) for h in heads)}


if __name__ == "__main__":
    unittest.main()
