"""Own unit tests of Comparison, decide and sign_test_p (G-V4.CTXQUALITY S1, T-S1-02/04): edge cases the acceptance tests do not show."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                  # noqa: E402
import comparison_fixture as fx                                           # noqa: E402
import review_comparison as rc                                            # noqa: E402

CORPUS = {"digest": "d" * 64, "works": []}


def make(server, questions=None):
    return rc.Comparison("cmp", questions or dict(fx.QUESTIONS), CORPUS, fx.GOLD, fx.graphs(), fx.scripted_review(server), server)


class Core(unittest.TestCase):
    @mark.req("REQ-CTQ-022")
    def test_invalid_pair_reply_is_not_decided(self):
        server = fx.FakeServer(lambda c: {"verdict": "both", "reason": "x"} if c["schema"]["title"] == "pair_verdict" else None)
        rec = make(server).run()
        for q in rec["questions"].values():
            self.assertEqual(q["outcome"], "not decided")
            self.assertIn("pair", q["reason"])

    @mark.req("REQ-CTQ-009")
    def test_stopped_run_keeps_runs_and_skips_judges(self):
        server = fx.FakeServer()
        comparison, seen = make(server), []
        rec = comparison.run(progress=lambda d, t: seen.append(d), should_stop=lambda: len(seen) >= 3)
        self.assertTrue(comparison.stopped)
        self.assertEqual(len(rec["runs"]), 3)
        self.assertNotIn(fx.JUDGE["model"], server.models())

    @mark.req("REQ-CTQ-019", "REQ-CTQ-022")
    def test_edge_p_values(self):
        self.assertEqual(rc.sign_test_p(0, 0), 1.0)
        self.assertEqual(rc.sign_test_p(3, 3), 1.0)
        self.assertAlmostEqual(rc.sign_test_p(0, 6), 0.03125)
        self.assertEqual(rc.decide(3, 3, "tie", "tie")["outcome"], "not decided")
        self.assertEqual(rc.decide(6, 0, "second", "first")["outcome"], "not decided")
        self.assertEqual(rc.decide(0, 0, "second", "first")["outcome"], "not decided")


if __name__ == "__main__":
    unittest.main()
