"""The report writer and the job of the review comparison (REQ-CTQ-028, 029, 031, 032)."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                  # noqa: E402
import comparison_fixture as fx                                           # noqa: E402
import review_comparison as rc                                            # noqa: E402

CORPUS = {"digest": "d" * 64, "works": []}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def make(server):
    return rc.Comparison("cmp", dict(fx.QUESTIONS), CORPUS, fx.GOLD, fx.graphs(), fx.scripted_review(server), server)


def scripted(call):
    if call["schema"]["title"] == "pair_verdict":
        return {"verdict": "first", "reason": "pair reason text"}
    return {"verdict": "covered", "quote": "Review of"}


class Report(unittest.TestCase):
    @mark.req("REQ-CTQ-028", "REQ-CTQ-029")
    def test_report_text(self):
        record = make(fx.FakeServer(scripted)).run()
        with fx.Temp() as root:
            path = rc.write_report(record, os.path.join(root, "out"), "cmp", state_root=root)
            self.assertTrue(path.endswith("cmp.md"))
            self.assertTrue(os.path.exists(os.path.join(root, "out", "cmp.json")))
            text = read(path)
        for finding in fx.FINDINGS:
            self.assertIn(finding, text)
        self.assertEqual(text.count("pair reason text"), 4)
        self.assertEqual(text.count('quote: "Review of"'), 12)
        self.assertIn("d" * 64, text)
        self.assertIn(fx.JUDGE["digest"], text)
        self.assertIn("review.chain@1", text)
        self.assertIn("waiting for the owner's sample", text)

    @mark.req("REQ-CTQ-028")
    def test_sample_and_agreement_shown(self):
        record = make(fx.FakeServer(scripted)).run()
        rows = rc.sample_rows(record)
        self.assertEqual(len(rows), 16)                                   # 12 coverage cells and 4 pair verdicts
        sample = rc.draw_sample(rows, 5)
        cov = [i for i in sample["ids"] if "|cov|" in i]
        ratings = [{"id": i, "owner": "not covered", "date": "2027-01-02"} for i in cov[:3]]
        agreement = rc.agreement_for(record, sample, ratings)
        with fx.Temp() as root:
            path = rc.write_report(record, os.path.join(root, "o"), "cmp", agreement=agreement, sample=sample, state_root=root)
            text = read(path)
        self.assertIn("seed: 5", text)
        self.assertIn("judge more lenient than the owner: 3", text)
        self.assertIn("judge not trusted", text)

    @mark.req("REQ-CTQ-028")
    def test_outside_the_state_folder_is_refused(self):
        record = make(fx.FakeServer(scripted)).run()
        with fx.Temp() as root, fx.Temp() as other:
            with self.assertRaises(rc.Refused):
                rc.write_report(record, other, "cmp", state_root=root)
            with self.assertRaises(rc.Refused):
                rc.write_report(record, os.path.join(root, "..", "x"), "cmp", state_root=root)
            self.assertEqual(os.listdir(other), [])


class JobReport(unittest.TestCase):
    @mark.req("REQ-CTQ-031", "REQ-CTQ-032")
    def test_failed_job_writes_report_and_one_notice(self):
        def boom(call):
            if call["model"] == fx.JUDGE["model"]:
                raise RuntimeError("scripted judge failure")
        notices = []
        with fx.Temp() as root:
            job = rc.start_job(make(fx.FakeServer(boom)), lambda *a: notices.append(a), folder=os.path.join(root, "o"), state_root=root)
            job.join()
            self.assertTrue(os.path.exists(job.report_link))
            text = read(job.report_link)
        self.assertEqual([(n[0], n[1], n[2]) for n in notices], [("failed", "cmp", job.report_link)])
        self.assertEqual(job.state, "failed")
        self.assertIn("scripted judge failure", job.error)
        self.assertIn("scripted judge failure", text)
        self.assertEqual(len(job.record["runs"]), 4)                      # the finished runs are kept

    @mark.req("REQ-CTQ-031", "REQ-CTQ-032")
    def test_stopped_job_report_and_refused_folder(self):
        notices = []
        box = {}

        def on_progress(done, total):
            if done == 2:
                box["job"].stop()
        with fx.Temp() as root:
            comparison = make(fx.FakeServer(scripted))
            job = box["job"] = rc.Job(comparison, lambda *a: notices.append(a), on_progress, os.path.join(root, "o"), root)
            job._thread.start()
            job.join()
            self.assertEqual((job.state, len(job.record["runs"])), ("stopped", 2))
            self.assertTrue(os.path.exists(job.report_link))
            notices.clear()
            bad = rc.start_job(make(fx.FakeServer(scripted)), lambda *a: notices.append(a), folder="/nonexistent-elsewhere", state_root=root)
            bad.join()
        self.assertEqual([n[0] for n in notices], ["ended"])             # a refused report does not lose the notice
        self.assertIn("report not written", bad.error)


if __name__ == "__main__":
    unittest.main()
