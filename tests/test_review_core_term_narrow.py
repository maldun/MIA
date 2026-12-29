"""REQ-CTQ-054 (hardening, owner 2026-12-21): the core term is looked at a second time. A narrow step gets the question and the first answer and returns the term alone;
a code check accepts it only when it is a short phrase of the question (or of a known field name), otherwise the first word of the first answer is used.
Scripted model, no real model. Run: <venv python> tests/test_review_core_term_narrow.py"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

from extensions.review import review_models                           # noqa: E402
from test_review_skills import CRITERIA, Scripted, make_core, run_skill_with   # noqa: E402

QUESTION = "Which DevOps capabilities raise delivery performance?"
FIRST = {"core_term": "DevOps capabilities", "concepts": [{"name": "field", "keywords": ["DevOps"]}], "criteria": CRITERIA}


class Replies:
    """first call -> review_keywords, second call -> review_core_term"""
    def __init__(self, second):
        self.model = Scripted([FIRST, second])


class NarrowCoreTerm(unittest.TestCase):
    def plan(self, second):
        replies = Replies(second)
        return review_models.plan_keyword_plan(run_skill_with(replies.model), QUESTION), replies.model

    def test_the_second_look_cuts_the_aspect_off(self):
        plan, model = self.plan({"core_term": "DevOps"})
        self.assertEqual(plan["core_term"], "DevOps")
        self.assertEqual(len(model.prompts), 2)
        self.assertIn("DevOps capabilities", model.prompts[1])           # it sees the first answer
        self.assertIn(QUESTION, model.prompts[1])

    def test_a_term_that_is_not_in_the_question_falls_back_to_the_first_word_of_the_first_answer(self):
        plan, _ = self.plan({"core_term": "software delivery"})
        self.assertEqual(plan["core_term"], "DevOps")

    def test_a_long_phrase_falls_back(self):
        plan, _ = self.plan({"core_term": "DevOps capabilities raise delivery"})
        self.assertEqual(plan["core_term"], "DevOps")

    def test_concepts_and_criteria_are_untouched(self):
        plan, _ = self.plan({"core_term": "DevOps"})
        self.assertEqual(plan["concepts"], {"field": ["DevOps"]})
        self.assertEqual(plan["criteria"], CRITERIA)

    def test_the_skill_is_one_light_step_without_tools(self):
        skill = open(os.path.join(ROOT, "skills", "review_core_term.md"), encoding="utf-8").read()
        self.assertIn("profile: light", skill)
        self.assertIn("tools: []", skill)
        self.assertIn("pipeline: review.core_term@1", skill)

    def test_check_function(self):
        ok = review_models.checked_core_term
        self.assertEqual(ok("devops", QUESTION, "DevOps capabilities"), "devops")
        self.assertEqual(ok("", QUESTION, "DevOps capabilities"), "DevOps")
        self.assertEqual(ok("a b c", QUESTION, "x"), "x")
        self.assertEqual(ok("DevOps", QUESTION, ""), "DevOps")


if __name__ == "__main__":
    unittest.main()
