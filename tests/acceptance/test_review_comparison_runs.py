"""
Acceptance tests of the review comparison, part 1 (G-V4.CTXQUALITY slice S1, N-4.3): corpus, gold review, review runs.
TC-CTQ-001 to TC-CTQ-006 (REQ-CTQ-001 to REQ-CTQ-010). Red until review_comparison.py (repo root) is built.

Interface fixed by these tests (the implementer may add, not change), module review_comparison:
  Refused(ValueError)                                 every refusal, with the reason in its text
  record_corpus(search, gold, dest, state_root=None) -> {"path", "digest", "left_out": [{"name", "doi"}]}
      search() -> [{"name", "doi", "bytes", "text"}]; gold = {"doi", "sha256", "findings"}; dest below state_root (default
      ~/.local/state/mia-live) or Refused; the stored file is JSON, digest = SHA-256 of that file
  load_corpus(path) -> {"digest", "works": [{"name", "doi", "sha256", "text"}]}
  read_gold(path) -> [finding]                        one per non-empty line; an empty file is Refused
  Comparison(name, questions, corpus, gold, graphs, review_run, server, with_graph="ctx.devops", seed=7)
      questions {id: text}; review_run(question_text, graph_or_None, corpus) -> {"output", "ended_by", "events", "versions"};
      server.chat(model, digest, options, schema, prompt) -> JSON text; refuses in .run() (before any review run) or in the constructor
  Comparison.run(progress=None, should_stop=None) -> record  {"runs": [{"question", "condition": "with"|"without", "events", "versions",
      "ended_by"}], "questions": {id: {"outcome", "reason", ...}}, "inputs": {...}}
Run with: python tests/acceptance/test_review_comparison_runs.py
"""
import hashlib
import json
import os
import sys
import tempfile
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


def comparison(server, graphs=None, corpus=None, questions=None, review=None, **kw):
    corpus = corpus or {"digest": "d" * 64, "works": [{"name": "w%d.pdf" % i, "doi": "10.0000/ctq.%d" % i, "sha256": "1" * 64, "text": "t"} for i in range(1, 6)]}
    return rc.Comparison("cmp", questions or {"Q1": fx.QUESTIONS["Q1"], "Q2": fx.QUESTIONS["Q2"]}, corpus, fx.GOLD, graphs or fx.graphs(),
                         review or fx.scripted_review(server), server, **kw)


class Corpus(unittest.TestCase):
    @mark.req("REQ-CTQ-001", "REQ-CTQ-002", "REQ-CTQ-003")
    def test_record_corpus(self):
        """TC-CTQ-001: W1 to W5 stored with texts, G left out by DOI or by bytes; digest of the file; nothing outside the state folder."""
        with fx.Temp() as state:
            dest = os.path.join(state, "q1", "corpus.json")
            out = rc.record_corpus(lambda: fx.works(with_gold=True), fx.GOLD, dest, state_root=state)
            corpus = rc.load_corpus(dest)
            self.assertEqual([w["name"] for w in corpus["works"]], ["w1.pdf", "w2.pdf", "w3.pdf", "w4.pdf", "w5.pdf"])
            self.assertTrue(all(w["text"] for w in corpus["works"]))
            with open(dest, "rb") as fh:
                self.assertEqual(out["digest"], hashlib.sha256(fh.read()).hexdigest())
            self.assertEqual([x["doi"] for x in out["left_out"]], [fx.GOLD_DOI])
            dest2 = os.path.join(state, "q1b", "corpus.json")                      # the same bytes, no DOI: left out by the file's digest
            out2 = rc.record_corpus(lambda: fx.works(with_gold=True, gold_without_doi=True), fx.GOLD, dest2, state_root=state)
            self.assertEqual(len(rc.load_corpus(dest2)["works"]), 5)
            self.assertEqual(len(out2["left_out"]), 1)

    @mark.req("REQ-CTQ-002")
    def test_record_only_below_the_state_folder(self):
        with fx.Temp() as state:
            for dest in (os.path.join(REPO, "ctq-test-corpus.json"), os.path.join(tempfile.gettempdir(), "ctq-elsewhere-%d" % os.getpid(), "c.json")):
                with self.assertRaises(rc.Refused) as ctx:
                    rc.record_corpus(lambda: fx.works(), fx.GOLD, dest, state_root=state)
                self.assertTrue(str(ctx.exception))
                self.assertFalse(os.path.exists(dest))

    @mark.req("REQ-CTQ-004", "REQ-CTQ-005")
    def test_refuse_gold_in_graph_or_corpus(self):
        """TC-CTQ-002: variant A the graph's build record lists G; B a corpus holds G as w6.pdf with DOI; C the same file without DOI."""
        server = fx.FakeServer()
        calls = []
        review = fx.scripted_review(server, calls=calls)
        with self.assertRaises(rc.Refused) as a:
            comparison(server, graphs=fx.graphs(gold_in_devops=True), review=review).run()
        self.assertIn("ctx.devops", str(a.exception))
        self.assertIn("1", str(a.exception))
        for doi in (fx.GOLD_DOI, None):
            corpus = {"digest": "d" * 64, "works": [{"name": "w6.pdf", "doi": doi, "sha256": fx.GOLD_SHA, "text": "t"}]}
            with self.assertRaises(rc.Refused) as b:
                comparison(server, corpus=corpus, review=review).run()
            self.assertIn("w6.pdf", str(b.exception))
        self.assertEqual(calls, [])
        self.assertEqual(server.calls, [])

    @mark.req("REQ-CTQ-006")
    def test_gold_list(self):
        """TC-CTQ-003"""
        with fx.Temp() as state:
            path, empty = os.path.join(state, "gold.txt"), os.path.join(state, "empty.txt")
            with open(path, "w") as fh:
                fh.write("\n".join(fx.FINDINGS) + "\n")
            open(empty, "w").close()
            self.assertEqual(rc.read_gold(path), fx.FINDINGS)
            with self.assertRaises(rc.Refused):
                rc.read_gold(empty)


class Runs(unittest.TestCase):
    @mark.req("REQ-CTQ-007", "REQ-CTQ-008")
    def test_one_run_per_question_and_condition(self):
        """TC-CTQ-004: 4 runs, the same versions; without = 0 items and 0 tokens; with = the items of ctx.devops, ctx.review never read."""
        server, calls = fx.FakeServer(), []
        rec = comparison(server, review=fx.scripted_review(server, calls=calls)).run()
        self.assertEqual(sorted((r["question"], r["condition"]) for r in rec["runs"]),
                         sorted([("Q1", "with"), ("Q1", "without"), ("Q2", "with"), ("Q2", "without")]))
        self.assertEqual(len({json.dumps(r["versions"], sort_keys=True) for r in rec["runs"]}), 1)
        for r in rec["runs"]:
            items = sum(e["items"] for e in r["events"])
            tokens = sum(e["tokens"] for e in r["events"])
            if r["condition"] == "without":
                self.assertEqual((items, tokens), (0, 0))
            else:
                self.assertEqual(items, 2)
        self.assertEqual({g for _, g in calls}, {None, "ctx.devops"})

    @mark.req("REQ-CTQ-009")
    def test_all_review_runs_before_the_first_judge_call(self):
        """TC-CTQ-005"""
        server = fx.FakeServer()
        comparison(server).run()
        models = server.models()
        self.assertIn(fx.JUDGE["model"], models)
        self.assertLess(max(i for i, m in enumerate(models) if m == fx.LIGHT["model"]), models.index(fx.JUDGE["model"]))

    @mark.req("REQ-CTQ-010")
    def test_a_run_that_ends_at_its_budget(self):
        """TC-CTQ-006: Q1 "not decided" naming the budget, no retry, exactly one change from MP-light to MP-judge; Q2 decided as usual."""
        server, calls = fx.FakeServer(), []
        key = (fx.QUESTIONS["Q1"], "ctx.devops")
        corpus = {"digest": "d" * 64, "works": [{"name": "x%d.pdf" % i, "doi": "10.0000/x.%d" % i, "sha256": "%064d" % i, "text": "t"} for i in range(2000)]}
        review = fx.scripted_review(server, ended={key: "budget:api_requests"}, calls=calls)
        rec = comparison(server, corpus=corpus, review=review).run()
        self.assertEqual(rec["questions"]["Q1"]["outcome"], "not decided")
        self.assertIn("budget", rec["questions"]["Q1"]["reason"])
        self.assertEqual(rec["questions"]["Q2"]["outcome"], "no difference")
        self.assertEqual(calls.count(key), 1)
        models = server.models()
        self.assertEqual(sum(1 for a, b in zip(models, models[1:]) if a != b), 1)


if __name__ == "__main__":
    unittest.main()
