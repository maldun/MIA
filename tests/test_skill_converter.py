"""skill_converter.py (part skillConverter, FR-45): the choice between the old runner and the converted record, the acceptance records, the equivalence settings,
the criterion lookup and the decision call. Unit tests with fakes; the conversion runs themselves are in test_core_converted.py and test_converted_tools.py.
Written for T-12 of G-V4.KOKORO.FOLDER (the module itself stays at the root: it holds MIA's skill tables, the owner decides). Run with: python tests/test_skill_converter.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
import skill_converter as sc      # noqa: E402

PASS = {"verdict": "PASS", "accepted": True, "suite": "EV-x", "run": "runs/x.jsonl", "pins": {"MP": "d"}}


class Folder(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="skill-converter-")
        self.addCleanup(shutil.rmtree, self.folder, True)


class Chooser(Folder):
    def test_a_skill_starts_unconverted_and_runs_through_the_old_loader(self):
        """Example: state("a") is "unconverted"; run("a", inputs) loads with old_loader only and passes the inputs and keywords to the runner."""
        calls = []
        runner = SimpleNamespace(run=lambda skill, graph, inputs, **kw: calls.append((skill, graph, inputs, kw)) or "result")
        converter = sc.SkillConverter(lambda name: ("old-skill", "old-graph"), lambda name: self.fail("converted loader must not be called"), runner)
        self.assertEqual(converter.state("a"), "unconverted")
        self.assertEqual(converter.run("a", {"q": 1}, user="u"), "result")
        self.assertEqual(calls, [("old-skill", "old-graph", {"q": 1}, {"user": "u"})])

    def test_only_an_accepted_pass_marks_a_skill_converted(self):
        """Example: mark_converted with FAIL, or PASS not accepted -> ConversionError, state stays; accepted PASS -> converted, run uses the converted loader."""
        runner = SimpleNamespace(run=lambda skill, graph, inputs, **kw: (skill, graph))
        converter = sc.SkillConverter(lambda name: ("old", "g"), lambda name: ("new", "g"), runner)
        for check in ({"verdict": "FAIL", "accepted": False}, {"verdict": "PASS", "accepted": False}, {}):
            with self.assertRaises(sc.ConversionError):
                converter.mark_converted("a", check)
            self.assertEqual(converter.state("a"), "unconverted")
        converter.mark_converted("a", {"verdict": "PASS", "accepted": True})
        self.assertEqual((converter.state("a"), converter.run("a", {})), ("converted", ("new", "g")))

    def test_the_records_folder_decides_what_is_converted_at_start(self):
        """Example: a folder with a record file of skill "a" -> state("a") converted, "b" not."""
        sc.save_check(self.folder, "a", PASS)
        converter = sc.SkillConverter(None, None, None, records_dir=self.folder)
        self.assertEqual((converter.state("a"), converter.state("b")), ("converted", "unconverted"))


class Records(Folder):
    def test_a_pass_is_saved_and_loaded_and_nothing_else(self):
        """Example: save_check(PASS) then load_checks -> that record; FAIL is refused; a bad skill name is refused."""
        sc.save_check(os.path.join(self.folder, "new"), "a", PASS)
        self.assertEqual(sc.load_checks(os.path.join(self.folder, "new")), {"a": PASS})
        with self.assertRaises(sc.ConversionError):
            sc.save_check(self.folder, "b", {"verdict": "FAIL"})
        for bad in ("", None, "../x", "a b"):
            with self.assertRaises(sc.ConversionError):
                sc.save_check(self.folder, bad, PASS)

    def test_a_damaged_or_incomplete_record_counts_as_none(self):
        """Example: invalid JSON, a list, a FAIL, a PASS without pins, a missing folder -> no records."""
        for name, text in (("bad", "{oops"), ("lst", "[]"), ("fail", json.dumps({**PASS, "verdict": "FAIL"})), ("nopins", json.dumps({"verdict": "PASS", "suite": "s", "run": "r"}))):
            with open(os.path.join(self.folder, name + ".json"), "w", encoding="utf-8") as fp:
                fp.write(text)
        self.assertEqual(sc.load_checks(self.folder), {})
        self.assertEqual(sc.load_checks(os.path.join(self.folder, "nowhere")), {})

    def test_bound_checks_keep_only_records_that_still_describe_what_runs(self):
        """Example: a record of verify_claim at skill version 1 and pipeline verify.single@1 with an existing run file is bound; version 2, a other pipeline or a missing run file is not."""
        skills, library = os.path.join(REPO, "skills"), os.path.join(REPO, "library")
        run = os.path.join(self.folder, "run.jsonl")
        with open(run, "w", encoding="utf-8") as fp:
            fp.write("")
        good = {**PASS, "run": run, "skill_version": 1, "pipeline": "verify.single@1"}
        for name, record in (("verify_claim", good), ("plan_question", {**good, "skill_version": 99}), ("research", {**good, "pipeline": "other@1"}),
                             ("extract_claims", {**good, "run": os.path.join(self.folder, "missing.jsonl")}), ("unknown_skill", good)):
            sc.save_check(self.folder, name, record)
        self.assertEqual(list(sc.bound_checks(self.folder, skills, library)), ["verify_claim"])

    def test_the_conversion_records_name_the_form_of_every_skill(self):
        """Example: a skill with an equivalence requirement and no check -> old, not converted yet; with a PASS check -> converted; one without requirement -> its reason."""
        skills = os.path.join(self.folder, "skills")
        os.makedirs(skills)
        for name in ("verify_claim", "chat", "mystery"):
            with open(os.path.join(skills, name + ".md"), "w", encoding="utf-8") as fp:
                fp.write("x")
        with open(os.path.join(skills, "notes.txt"), "w", encoding="utf-8") as fp:
            fp.write("x")
        plain = sc.conversion_records(skills)
        self.assertEqual(sorted(plain), ["chat", "mystery", "verify_claim"])
        self.assertEqual(plain["verify_claim"]["form"], "old")
        self.assertIn("not converted yet", plain["verify_claim"]["reason"])
        self.assertEqual(plain["chat"], {"form": "old", "reason": sc.UI_REASON})
        self.assertEqual(plain["mystery"], {"form": "old"})
        decided = sc.conversion_records(skills, {"verify_claim": {"suite": "s", "run": "r", "pins": {"a": 1}, "verdict": "PASS"}})
        self.assertEqual(decided["verify_claim"], {"form": "converted", "suite": "s", "run": "r", "pins": {"a": 1}, "verdict": "PASS"})
        failed = sc.conversion_records(skills, {"verify_claim": {"suite": "s", "run": "r", "pins": {"a": 1}, "verdict": "FAIL"}})
        self.assertEqual(failed["verify_claim"]["form"], "old")

    def test_compare_outputs_lists_every_difference_sorted(self):
        """Example: old {a:1,b:2}, new {b:3,c:4} -> a (new missing), b (differs), c (old missing); equal outputs -> []."""
        self.assertEqual(sc.compare_outputs({"a": 1, "b": 2}, {"b": 3, "c": 4}),
                         [{"case": "a", "old": 1, "new": None}, {"case": "b", "old": 2, "new": 3}, {"case": "c", "old": None, "new": 4}])
        self.assertEqual(sc.compare_outputs({"a": 1}, {"a": 1}), [])


class Settings(Folder):
    def test_settings_are_versioned_and_never_overwritten(self):
        """Example: a new folder has version 1 with the defaults; update(margin=0.2) makes version 2, version 1 stays; an unknown key is refused."""
        settings = sc.EquivalenceSettings(os.path.join(self.folder, "eq"))
        self.assertEqual(settings.current(), {"version": 1, **sc.EquivalenceSettings.DEFAULTS})
        updated = settings.update(margin=0.2)
        self.assertEqual((updated["version"], updated["margin"], updated["repeats"]), (2, 0.2, 3))
        self.assertEqual([v["margin"] for v in settings.versions()], [0.1, 0.2])
        with self.assertRaises(ValueError):
            settings.update(colour="red")
        self.assertEqual(sc.EquivalenceSettings(os.path.join(self.folder, "eq")).current()["version"], 2)

    def test_results_name_the_settings_version_and_keep_their_order(self):
        """Example: record_result before and after an update -> settings_version 1 then 2, results() in that order; no results file -> []."""
        settings = sc.EquivalenceSettings(os.path.join(self.folder, "eq"))
        self.assertEqual(settings.results(), [])
        settings.record_result("a", "PASS")
        settings.update(repeats=5)
        settings.record_result("b", "FAIL")
        self.assertEqual(settings.results(), [{"skill": "a", "verdict": "PASS", "settings_version": 1}, {"skill": "b", "verdict": "FAIL", "settings_version": 2}])


class Criterion(Folder):
    def test_the_eval_criterion_line_of_a_requirement_is_found(self):
        """Example: the section of REQ-X-1 has an "- Eval criterion:" line -> its text; a missing requirement or line -> ConversionError."""
        path = os.path.join(self.folder, "requirements.md")
        with open(path, "w", encoding="utf-8") as fp:
            fp.write("### REQ-X-1 first\n- Eval criterion: pass rate >= 0.9 on suite S\n\n### REQ-X-2 second\n- no line here\n")
        self.assertEqual(sc.criterion_of("REQ-X-1", path), "pass rate >= 0.9 on suite S")
        for requirement in ("REQ-X-2", "REQ-X-3"):
            with self.assertRaises(sc.ConversionError):
                sc.criterion_of(requirement, path)


class Decision(unittest.TestCase):
    def decide(self, stdout, stderr="", rerun=None):
        with mock.patch.object(sc.subprocess, "run", return_value=SimpleNamespace(stdout=stdout, stderr=stderr)) as run:
            return sc.decide_acceptance("run.jsonl", "criterion", rerun), run.call_args[0][0]

    def test_only_a_pass_is_accepted_and_a_first_fail_says_it_needs_a_rerun(self):
        """Example: eval_decide says PASS -> accepted; FAIL without re-run -> not accepted, reason names the re-run; with --rerun the path is handed on."""
        out = json.dumps({"verdict": "PASS", "checks": [["a", "fine", True]]})
        result, command = self.decide(out)
        self.assertEqual(result, {"verdict": "PASS", "accepted": True, "reason": "a: fine"})
        self.assertEqual(command[-2:], ["criterion", "--json"])
        fail = json.dumps({"verdict": "FAIL", "checks": []})
        result, _ = self.decide(fail)
        self.assertEqual((result["verdict"], result["accepted"]), ("FAIL", False))
        self.assertTrue(result["reason"].startswith("all checks passed") and "re-run" in result["reason"])
        result, command = self.decide(fail, rerun="again.jsonl")
        self.assertNotIn("re-run", result["reason"])
        self.assertEqual(command[-2:], ["--rerun", "again.jsonl"])

    def test_a_decision_that_cannot_be_made_never_accepts(self):
        """Example: eval_decide prints nothing -> NOT DECIDED, not accepted, the end of its error text in the reason."""
        result, _ = self.decide("", stderr="boom")
        self.assertEqual((result["verdict"], result["accepted"]), ("NOT DECIDED", False))
        self.assertIn("boom", result["reason"])


class Answer(unittest.TestCase):
    def test_the_answer_step_of_a_shipped_skill_is_its_result_step(self):
        """Example: answer_step("verify_claim") -> "var.verdict", the data step of the result of pipeline verify.single; a skill file that is missing raises OSError."""
        skills, library = os.path.join(REPO, "skills"), os.path.join(REPO, "library")
        self.assertEqual(sc.answer_step("verify_claim", skills, library), "var.verdict")
        with self.assertRaises(OSError):
            sc.answer_step("no_such_skill", skills, library)

    def test_a_converted_run_takes_the_status_of_the_runner_or_the_budget_end(self):
        """Example: done -> no error; failed -> error names status; failed with a budget end -> status budget; events copied."""
        done = sc.ConvertedRun(SimpleNamespace(status="done", values={"a": 1}), "ans", [{"e": 1}])
        self.assertEqual((done.status, done.answer, done.error, done.events, done.values, done.named), ("done", "ans", None, [{"e": 1}], {"a": 1}, None))
        failed = sc.ConvertedRun(SimpleNamespace(status="failed", values={}, named=["n1"]), None)
        self.assertEqual((failed.status, failed.error), ("failed", "the graph run ended with failed ['n1']"))
        budget = sc.ConvertedRun(SimpleNamespace(status="failed", values={}), None, budget_end="steps")
        self.assertEqual((budget.status, budget.error), ("budget", "budget: steps"))


if __name__ == "__main__":
    unittest.main()
