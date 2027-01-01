"""tools/review_comparison.py: sample, rate, report on a temporary state folder; run without the live adapters."""
import contextlib
import importlib.util
import io
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                  # noqa: E402
import comparison_fixture as fx                                           # noqa: E402
import review_comparison as rc                                            # noqa: E402

spec = importlib.util.spec_from_file_location("review_comparison_cli", os.path.join(REPO, "tools", "review_comparison.py"))
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def call(root, *argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(["--state-root", root] + list(argv))
    return code, out.getvalue()


def stored_record(root):
    def answer(c):
        return {"verdict": "first", "reason": "r"} if c["schema"]["title"] == "pair_verdict" else {"verdict": "covered", "quote": "Review of"}
    server = fx.FakeServer(answer)
    record = rc.Comparison("cmp", dict(fx.QUESTIONS), {"digest": "d" * 64, "works": []}, fx.GOLD, fx.graphs(), fx.scripted_review(server), server).run()
    os.makedirs(os.path.join(root, "o"))
    path = os.path.join(root, "o", "cmp.json")
    with open(path, "w") as fh:
        json.dump(record, fh)
    return path


class Cli(unittest.TestCase):
    @mark.req("REQ-CTQ-024", "REQ-CTQ-026", "REQ-CTQ-028")
    def test_sample_rate_report_round_trip(self):
        with fx.Temp() as root:
            rec = stored_record(root)
            code, _ = call(root, "sample", "--record", rec, "--seed", "5")
            self.assertEqual(code, 0)
            sample = json.loads(read(os.path.join(root, "o", "cmp.sample.json")))
            self.assertEqual((sample["seed"], len(sample["ids"])), (5, 16))   # fewer than 20: all verdicts
            cov = next(i for i in sample["ids"] if "|cov|" in i)
            self.assertEqual(call(root, "rate", "--record", rec, "--id", cov, "--owner", "covered", "--date", "2027-01-02")[0], 0)
            self.assertEqual(call(root, "rate", "--record", rec, "--id", cov, "--owner", "not covered", "--date", "2027-01-03")[0], 0)
            code, out = call(root, "report", "--record", rec)
            text = read(out.strip())
            self.assertEqual(code, 0)
            self.assertIn("seed: 5", text)
            self.assertIn("correction %s: covered -> not covered on 2027-01-03" % cov, text)
            self.assertEqual(call(root, "rate", "--record", rec, "--id", "nope", "--owner", "covered")[0], 1)

    @mark.req("REQ-CTQ-024", "REQ-CTQ-025")
    def test_a_pair_verdict_is_rated_first_second_or_tie(self):
        """owner decision 2027-01-01: a pair rating is listed when it differs but counts as neither stricter nor lenient"""
        with fx.Temp() as root:
            rec = stored_record(root)
            call(root, "sample", "--record", rec, "--seed", "5")
            sample = json.loads(read(os.path.join(root, "o", "cmp.sample.json")))
            pair = next(i for i in sample["ids"] if "|pair|" in i)
            cov = next(i for i in sample["ids"] if "|cov|" in i)
            self.assertEqual(call(root, "rate", "--record", rec, "--id", pair, "--owner", "tie", "--date", "2027-01-02")[0], 0)
            self.assertEqual(call(root, "rate", "--record", rec, "--id", pair, "--owner", "covered")[0], 1)     # wrong kind of value
            self.assertEqual(call(root, "rate", "--record", rec, "--id", cov, "--owner", "tie")[0], 1)
            code, out = call(root, "report", "--record", rec)
            text = read(out.strip())
            self.assertEqual(code, 0)
            self.assertIn(pair, text)
            self.assertIn("judge more lenient than the owner: 0", text)
            self.assertIn("disagreement %s: judge first, owner tie" % pair, text)

    @mark.req("REQ-CTQ-028")
    def test_report_outside_the_state_folder_is_refused(self):
        with fx.Temp() as root, fx.Temp() as elsewhere:
            rec = stored_record(elsewhere)
            code, out = call(root, "report", "--record", rec)
            self.assertEqual(code, 1)
            self.assertIn("refused", out)

    @mark.req("REQ-CTQ-031")
    def test_run_without_live_adapters(self):
        code, out = call("/nonexistent", "run", "--corpus", "c", "--gold", "g", "--questions", "q", "--out", "o")
        self.assertEqual(code, 2)
        self.assertIn("live adapters missing (T-S1-08)", out)


if __name__ == "__main__":
    unittest.main()
