"""
Acceptance tests of the review comparison, part 3 (G-V4.CTXQUALITY slice S1, N-4.3): decision rule, owner's sample, report, job.
TC-CTQ-011 to TC-CTQ-015 (REQ-CTQ-019 to REQ-CTQ-032). Red until review_comparison.py is built. Expected values are written by hand (TR-CTQ-004).

Interface fixed by these tests (the implementer may add, not change), module review_comparison:
  sign_test_p(with_only, without_only) -> float            exact two-sided binomial p, 0.5
  decide(with_only, without_only, pair_a, pair_b) -> {"outcome", "p", "reason"}
      pair_a: verdict with the "with" output first ("first" prefers with); pair_b: "without" first ("second" prefers with)
  draw_sample(verdicts, seed, size=20) -> {"seed", "ids": [id]}      verdicts [{"id", "kind": "coverage"|"pair"}], proportional, rounded
  Agreement(rows)  rows [{"id", "kind": "coverage", "judge": "covered"|"not covered"}]
      .rate(id, owner, date)   owner "covered"|"not covered"; a second rate of the same id is a correction
      .report() -> {"stricter": n, "lenient": n, "disagreements": [{"id", "judge", "owner"}], "corrections": [{"id", "old", "new", "date"}], "trusted": bool}
      .shown({question: outcome}) -> {question: outcome | "judge not trusted" | "waiting for the owner's sample"}
  Comparison(...).run() as in part 1; record["questions"][q] = {"outcome", "reason", "pairs": [{"order", "verdict", "reason"}],
      "coverage": {finding: {"with": {"verdict", "quote"}, "without": {...}}}};  record["inputs"] = {"corpus_digest", "gold_digest",
      "graphs", "pipeline", "skills", "models", "seeds"}
  start_job(comparison, notify, progress=None) -> Job   Job.stop(), Job.join(), Job.state "ended"|"stopped"|"failed", Job.record, Job.report_link
      notify(kind, name, link) exactly once; progress(done, total) after each review run
Run with: python tests/acceptance/test_review_comparison_decide.py
"""
import os
import sys
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                                  # noqa: E402
import comparison_fixture as fx                                           # noqa: E402
import review_comparison as rc                                            # noqa: E402

CORPUS = {"digest": "d" * 64, "works": []}


def make(server, review=None, questions=None):
    return rc.Comparison("cmp", questions or dict(fx.QUESTIONS), CORPUS, fx.GOLD, fx.graphs(), review or fx.scripted_review(server), server)


class Decision(unittest.TestCase):
    @mark.req("REQ-CTQ-019", "REQ-CTQ-020", "REQ-CTQ-021", "REQ-CTQ-022")
    def test_the_decision_rule(self):
        """TC-CTQ-011; p for 6:0 is 2 x 0.5^6 = 0.03125, for 8:1 it is 2 x (1 + 9) / 2^9 = 0.0391"""
        rows = [(6, 0, 0.03125, "first", "second", "better", ""), (6, 0, 0.03125, "tie", "tie", "better", ""),
                (6, 0, 0.03125, "second", "second", "not decided", "pair"), (5, 0, 0.0625, "first", "second", "not decided", "p"),
                (7, 1, 0.0703, "first", "second", "not decided", "p"), (8, 1, 0.0391, "first", "second", "better", ""),
                (0, 6, 0.03125, "second", "first", "worse", ""), (0, 0, 1.0, "first", "first", "no difference", ""),
                (0, 0, 1.0, "tie", "tie", "no difference", ""), (0, 0, 1.0, "first", "second", "not decided", "coverage")]
        for w, wo, p, a, b, outcome, why in rows:
            got = rc.decide(w, wo, a, b)
            self.assertEqual(got["outcome"], outcome, (w, wo, a, b))
            self.assertAlmostEqual(got["p"], p, places=3)
            self.assertAlmostEqual(rc.sign_test_p(w, wo), p, places=3)
            if outcome == "not decided":
                self.assertIn(why, got["reason"])


class Sample(unittest.TestCase):
    @mark.req("REQ-CTQ-024")
    def test_draw_the_sample(self):
        """TC-CTQ-012: 20 of 98 in proportion: 18 coverage (20 x 90 / 98 = 18.4) and 2 pair (1.6); the same seed, the same sample"""
        verdicts = [{"id": "c%d" % i, "kind": "coverage"} for i in range(90)] + [{"id": "p%d" % i, "kind": "pair"} for i in range(8)]
        one, two = rc.draw_sample(verdicts, 5), rc.draw_sample(verdicts, 5)
        self.assertEqual(one, two)
        self.assertEqual(one["seed"], 5)
        self.assertEqual(len(one["ids"]), 20)
        self.assertEqual((sum(i.startswith("c") for i in one["ids"]), sum(i.startswith("p") for i in one["ids"])), (18, 2))
        small = rc.draw_sample(verdicts[:12], 5)
        self.assertEqual(sorted(small["ids"]), sorted(v["id"] for v in verdicts[:12]))

    @mark.req("REQ-CTQ-025", "REQ-CTQ-026", "REQ-CTQ-027")
    def test_ratings_corrections_trust(self):
        """TC-CTQ-013: 2 stricter and 1 lenient at first; two corrections make lenient 2, then 3 of 20 -> "judge not trusted"."""
        rows = [{"id": "r%d" % i, "kind": "coverage", "judge": "covered" if i % 2 else "not covered"} for i in range(20)]
        agreement = rc.Agreement(rows)
        outcomes = {"Q1": "better", "Q2": "worse"}
        self.assertEqual(agreement.shown(outcomes), {"Q1": "waiting for the owner's sample", "Q2": "waiting for the owner's sample"})
        for r in rows:
            owner = r["judge"]
            if r["id"] in ("r0", "r2"):
                owner = "covered"                       # judge said "not covered": the judge was stricter
            if r["id"] == "r1":
                owner = "not covered"                   # judge said "covered": more lenient
            agreement.rate(r["id"], owner, "2027-01-02")
        rep = agreement.report()
        self.assertEqual((rep["stricter"], rep["lenient"]), (2, 1))
        self.assertEqual(sorted(d["id"] for d in rep["disagreements"]), ["r0", "r1", "r2"])
        self.assertTrue(all(d["judge"] != d["owner"] for d in rep["disagreements"]))
        self.assertTrue(rep["trusted"])
        self.assertEqual(agreement.shown(outcomes), outcomes)
        agreement.rate("r3", "not covered", "2027-01-03")         # judge "covered" -> lenient: 2
        self.assertEqual(agreement.report()["lenient"], 2)
        self.assertEqual(agreement.shown(outcomes), outcomes)     # more than 2 is needed
        agreement.rate("r5", "not covered", "2027-01-04")         # lenient: 3 of 20
        rep = agreement.report()
        self.assertEqual(rep["lenient"], 3)
        self.assertFalse(rep["trusted"])
        self.assertEqual(agreement.shown(outcomes), {"Q1": "judge not trusted", "Q2": "judge not trusted"})
        corr = {c["id"]: c for c in rep["corrections"]}
        self.assertEqual(corr["r3"], {"id": "r3", "old": "covered", "new": "not covered", "date": "2027-01-03"})
        self.assertEqual(corr["r5"]["date"], "2027-01-04")


class ReportAndJob(unittest.TestCase):
    @mark.req("REQ-CTQ-028", "REQ-CTQ-029")
    def test_report_and_record(self):
        """TC-CTQ-014: 2 outcomes, 4 pair verdicts with reasons, 12 coverage cells; the record names every input, none empty"""
        def answer(call):
            if call["schema"]["title"] == "pair_verdict":
                return {"verdict": "first", "reason": "because"}
            return {"verdict": "not covered"}
        rec = make(fx.FakeServer(answer)).run()
        self.assertEqual(set(rec["questions"]), {"Q1", "Q2"})
        self.assertTrue(all(q["outcome"] for q in rec["questions"].values()))
        pairs = [p for q in rec["questions"].values() for p in q["pairs"]]
        self.assertEqual(len(pairs), 4)
        self.assertTrue(all(p["reason"] for p in pairs))
        cells = [c for q in rec["questions"].values() for f in q["coverage"].values() for c in f.values()]
        self.assertEqual(len(cells), 12)
        self.assertTrue(all("quote" in c and c["verdict"] for c in cells))
        inputs = rec["inputs"]
        for key in ("corpus_digest", "gold_digest", "graphs", "pipeline", "skills", "models", "seeds"):
            self.assertTrue(inputs.get(key), key)
        self.assertEqual(inputs["graphs"]["ctx.devops"], 1)
        self.assertEqual(inputs["models"]["judge"], fx.JUDGE["digest"])
        self.assertEqual(inputs["models"]["light"], fx.LIGHT["digest"])

    @mark.req("REQ-CTQ-031", "REQ-CTQ-032")
    def test_background_job_stop_and_notices(self):
        """TC-CTQ-015: A runs to the end, B is stopped after 3 of 4 review runs, C fails in the judge phase; one notice each, naming and linking"""
        notices, progress = [], []
        job = rc.start_job(make(fx.FakeServer()), lambda *a: notices.append(a), progress=lambda d, t: progress.append((d, t)))
        job.join()
        self.assertEqual((job.state, progress), ("ended", [(1, 4), (2, 4), (3, 4), (4, 4)]))
        self.assertEqual([(n[0], n[1]) for n in notices], [("ended", "cmp")])
        self.assertTrue(notices[0][2])
        notices.clear()
        holder, ready = {}, threading.Event()

        def on_progress(done, total):
            if done == 3:
                ready.wait(5)                           # the job object exists only after start_job returned
                holder["job"].stop()
        job = rc.start_job(make(fx.FakeServer()), lambda *a: notices.append(a), progress=on_progress)
        holder["job"] = job
        ready.set()
        job.join()
        self.assertEqual(job.state, "stopped")
        self.assertEqual(len(job.record["runs"]), 3)
        self.assertEqual([(n[0], n[1]) for n in notices], [("stopped", "cmp")])
        notices.clear()

        def boom(call):
            if call["model"] == fx.JUDGE["model"]:
                raise RuntimeError("scripted judge failure")
        job = rc.start_job(make(fx.FakeServer(boom)), lambda *a: notices.append(a))
        job.join()
        self.assertEqual(job.state, "failed")
        self.assertEqual([(n[0], n[1]) for n in notices], [("failed", "cmp")])
        self.assertTrue(notices[0][2])


if __name__ == "__main__":
    unittest.main()
