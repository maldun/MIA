"""Acceptance checks of stop, continue and pauses (G-V4.CTXQUALITY A-415): TC-CTQ-032 (REQ-CTQ-064, REQ-CTQ-065). Protected like the tests.
Interfaces: see test_persona_comparison.py (PersonaComparison). The checkpoint is a file below checkpoint_dir that the comparison writes after each finished
answer run; a new PersonaComparison on the same checkpoint_dir and the same inputs continues. `should_stop()` is asked before each answer run; when it
returns True the run ends with {"outcome": "stopped", "done": <finished answer runs>}. A changed case, entry, voice text, pin or option makes the new
PersonaComparison's run raise review_comparison.Refused, naming what changed. Pauses: after every model call (answer or judge) the comparison calls
sleep(pause); after every `every`-th call it calls sleep(long_pause) instead."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                                  # noqa: E402
import persona_fixture as fx                                              # noqa: E402
import review_comparison as rc                                            # noqa: E402
import persona_comparison as pc                                           # noqa: E402

CASES = fx.cases(5)
SHOWS = {(c["id"], "graph"): [c["expected"][0]] for c in CASES}


def make(d, cases=None, server=None, **kw):
    server = server or fx.PersonaServer(shows=SHOWS)
    return pc.PersonaComparison(server, cases or CASES, fx.ENTRIES, fx.VOICE, fx.lookup, d, **kw), server


class Resume(unittest.TestCase):
    @mark.req("REQ-CTQ-064")
    def test_a_stopped_run_continues_without_repeating_and_gives_the_same_result(self):
        with fx.Temp() as whole:
            straight, _ = make(whole)
            expected = straight.run()
        with fx.Temp() as d:
            first, server1 = make(d)
            state = {"asked": 0}

            def stop():
                state["asked"] += 1
                return state["asked"] > 3
            res = first.run(should_stop=stop)
            self.assertEqual((res["outcome"], res["done"]), ("stopped", 3))
            self.assertEqual(len(server1.light_calls()), 3)
            second, server2 = make(d)                      # a new object, as a new process would have
            final = second.run()
            self.assertEqual(len(server2.light_calls()), 7, "ten answer runs, three done: seven are left")
            self.assertEqual({k: final[k] for k in ("outcome", "p", "cases")}, {k: expected[k] for k in ("outcome", "p", "cases")})

    @mark.req("REQ-CTQ-064")
    def test_a_finished_run_is_not_repeated(self):
        with fx.Temp() as d:
            make(d)[0].run()
            again, server = make(d)
            again.run()
            self.assertEqual(server.light_calls(), [])

    @mark.req("REQ-CTQ-064")
    def test_a_changed_input_refuses_to_continue_and_says_what_changed(self):
        with fx.Temp() as d:
            first, _ = make(d)
            asked = []
            first.run(should_stop=lambda: asked.append(1) or len(asked) > 2)      # two runs done, a checkpoint exists
            changed = [dict(c) for c in CASES]
            changed[1]["turns"] = ["Q-c2 what about topic b, really?"]
            second, server = make(d, cases=changed)
            with self.assertRaises(rc.Refused) as ctx:
                second.run()
            self.assertIn("c2", str(ctx.exception))
            self.assertEqual(server.calls, [])


class Pauses(unittest.TestCase):
    @mark.req("REQ-CTQ-065")
    def test_a_pause_after_each_call_and_a_long_one_after_every_nth(self):
        with fx.Temp() as d:
            clock = fx.FakeClock()
            comp, server = make(d, cases=fx.cases(10), pause=5, long_pause=60, every=20, sleep=clock.sleep)
            comp.run()
            self.assertEqual(len(clock.sleeps), len(server.calls))
            self.assertEqual(clock.sleeps[:20], [5] * 19 + [60])
            self.assertEqual(clock.sleeps[20:40], [5] * 19 + [60])

    @mark.req("REQ-CTQ-065")
    def test_no_pause_is_the_default(self):
        with fx.Temp() as d:
            comp, server = make(d)
            import time
            start = time.time()
            comp.run()
            self.assertLess(time.time() - start, 5)


if __name__ == "__main__":
    unittest.main()
