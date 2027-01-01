"""Edge cases of the owner's sample and the agreement (REQ-CTQ-024 to 027)."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                  # noqa: E402
import review_comparison as rc                                            # noqa: E402


class SampleEdges(unittest.TestCase):
    @mark.req("REQ-CTQ-024")
    def test_seeds_differ_and_global_state_is_untouched(self):
        import random
        verdicts = [{"id": "c%d" % i, "kind": "coverage"} for i in range(200)]
        random.seed(1)
        before = random.getstate()
        a, b = rc.draw_sample(verdicts, 1), rc.draw_sample(verdicts, 2)
        self.assertEqual(random.getstate(), before)
        self.assertNotEqual(a["ids"], b["ids"])
        self.assertEqual(len(set(a["ids"])), 20)

    @mark.req("REQ-CTQ-024")
    def test_only_pair_verdicts(self):
        verdicts = [{"id": "p%d" % i, "kind": "pair"} for i in range(30)]
        self.assertEqual(len(rc.draw_sample(verdicts, 3)["ids"]), 20)

    @mark.req("REQ-CTQ-024")
    def test_total_is_always_size(self):
        for n_c, n_p in ((33, 33), (50, 1), (1, 50), (7, 14)):
            verdicts = [{"id": "c%d" % i, "kind": "coverage"} for i in range(n_c)] + [{"id": "p%d" % i, "kind": "pair"} for i in range(n_p)]
            self.assertEqual(len(set(rc.draw_sample(verdicts, 9)["ids"])), 20)


class AgreementEdges(unittest.TestCase):
    @mark.req("REQ-CTQ-026")
    def test_correction_back_to_agreement(self):
        agreement = rc.Agreement([{"id": "a", "kind": "coverage", "judge": "covered"}])
        agreement.rate("a", "not covered", "2027-01-01")
        self.assertEqual(agreement.report()["lenient"], 1)
        agreement.rate("a", "covered", "2027-01-02")
        rep = agreement.report()
        self.assertEqual((rep["lenient"], rep["disagreements"]), (0, []))
        self.assertEqual(rep["corrections"], [{"id": "a", "old": "not covered", "new": "covered", "date": "2027-01-02"}])

    @mark.req("REQ-CTQ-025")
    def test_pair_row_is_neither_stricter_nor_lenient(self):
        agreement = rc.Agreement([{"id": "p", "kind": "pair", "judge": "first"}])
        agreement.rate("p", "second", "2027-01-01")
        rep = agreement.report()
        self.assertEqual((rep["stricter"], rep["lenient"], len(rep["disagreements"])), (0, 0, 1))

    @mark.req("REQ-CTQ-027")
    def test_exactly_two_lenient_is_trusted(self):
        rows = [{"id": str(i), "kind": "coverage", "judge": "covered"} for i in range(3)]
        agreement = rc.Agreement(rows)
        for i in range(2):
            agreement.rate(str(i), "not covered", "d")
        self.assertTrue(agreement.report()["trusted"])
        agreement.rate("2", "not covered", "d")
        self.assertFalse(agreement.report()["trusted"])


if __name__ == "__main__":
    unittest.main()
