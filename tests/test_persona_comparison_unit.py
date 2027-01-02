"""Unit tests of persona_comparison (G-V4.CTXQUALITY A-415, T-P-04, T-P-05): REQ-CTQ-060 to 065."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

import persona_fixture as fx      # noqa: E402
import persona_comparison as pc   # noqa: E402
import review_comparison as rc    # noqa: E402


def make(d, cases, server=None, shows=None, **kw):
    server = server or fx.PersonaServer(shows=shows)
    return pc.PersonaComparison(server, cases, fx.ENTRIES, fx.VOICE, fx.lookup, d, **kw), server


class Turns(unittest.TestCase):
    def test_one_light_call_per_turn_and_later_prompts_hold_earlier_answers(self):
        c = fx.case(1, turns=["Q-c1 first topic a?", "second, topic a again?"])
        with fx.Temp() as d:
            comp, server = make(d, [c], shows={("c1", "graph"): ["fact.a"]})
            comp.run()
        graph = [x["prompt"] for x in server.light_calls() if fx.FAR["text"] not in x["prompt"]]
        self.assertEqual(len(server.light_calls()), 4)
        self.assertNotIn("Answer. [[fact.a]]", graph[0])
        self.assertIn("Answer. [[fact.a]]", graph[1])

    def test_two_expected_entries_need_both_shown(self):
        c = dict(fx.case(1), expected=["fact.a", "fact.b"])
        with fx.Temp() as d:
            res, _ = make(d, [c], shows={("c1", "graph"): ["fact.a"], ("c1", "sheet"): ["fact.a", "fact.b"]})[0].run(), None
        self.assertEqual(res["cases"][0]["graph"]["shown"], ["fact.a"])
        self.assertEqual(res["cases"][0]["sheet"]["shown"], ["fact.a", "fact.b"])
        self.assertEqual(res["p"], 1.0)        # only the sheet counts: one case, without_only = 1

    def test_a_case_without_expected_entries_is_skipped_in_the_counts(self):
        c = dict(fx.case(1), expected=[])
        with fx.Temp() as d:
            res = make(d, [c])[0].run()
        self.assertEqual(res["outcome"], "no difference")


class Crash(unittest.TestCase):
    def test_a_crash_keeps_the_finished_runs_and_a_resume_finishes(self):
        cases = fx.cases(3)
        with fx.Temp() as d:
            class Crashing(fx.PersonaServer):
                def chat(self, model, digest, options, schema, prompt):
                    if len(self.calls) == 2:
                        raise RuntimeError("boom")
                    return super().chat(model, digest, options, schema, prompt)
            comp, _ = make(d, cases, server=Crashing())
            with self.assertRaises(RuntimeError):
                comp.run()
            with open(os.path.join(d, "checkpoint.json"), encoding="utf-8") as fh:
                self.assertEqual(len(json.load(fh)["runs"]), 2)
            comp2, server2 = make(d, cases)
            self.assertEqual(comp2.run()["outcome"], "no difference")
            self.assertEqual(len(server2.light_calls()), 4)
            self.assertEqual(os.listdir(d), ["checkpoint.json"])


class Pauses(unittest.TestCase):
    def test_pause_only(self):
        with fx.Temp() as d:
            clock = fx.FakeClock()
            comp, server = make(d, fx.cases(1), pause=2, sleep=clock.sleep)
            comp.run()
        self.assertEqual(clock.sleeps, [2] * len(server.calls))

    def test_progress_is_reported_after_each_answer_run(self):
        seen = []
        with fx.Temp() as d:
            make(d, fx.cases(2))[0].run(progress=lambda done, total: seen.append((done, total)))
        self.assertEqual(seen, [(1, 4), (2, 4), (3, 4), (4, 4)])


class Inputs(unittest.TestCase):
    def test_a_changed_entry_or_voice_refuses(self):
        cases = fx.cases(2)
        with fx.Temp() as d:
            make(d, cases)[0].run()
            other = pc.PersonaComparison(fx.PersonaServer(), cases, fx.ENTRIES, "other voice", fx.lookup, d)
            with self.assertRaises(rc.Refused) as ctx:
                other.run()
            self.assertIn("voice", str(ctx.exception))

    def test_a_proposed_entry_changing_does_not_matter(self):
        cases = fx.cases(1)
        with fx.Temp() as d:
            make(d, cases)[0].run()
            entries = [dict(e, text="new") if e["state"] == "proposed" else e for e in fx.ENTRIES]
            pc.PersonaComparison(fx.PersonaServer(), cases, entries, fx.VOICE, fx.lookup, d).run()


if __name__ == "__main__":
    unittest.main()
