"""Acceptance checks of the persona comparison (G-V4.CTXQUALITY A-415): TC-CTQ-030 (REQ-CTQ-062), TC-CTQ-031 (REQ-CTQ-063), TC-CTQ-033 second half
(REQ-CTQ-060), TC-CTQ-034 (REQ-CTQ-061). Protected like the tests. Interfaces:

persona_comparison.load_cases(path, role="agent") -> list of cases   (JSON file: a list of {"id","turns","expected","hidden","split"})
    Refused (review_comparison.Refused) for a case without split "dev" or "holdout"; for the role "agent" a case of the split holdout is Refused.
persona_comparison.PersonaComparison(server, cases, entries, voice_text, lookup, checkpoint_dir, pause=0, long_pause=0, every=20, sleep=time.sleep)
    arm "sheet": the prompt holds voice_text and the text of ALL confirmed entries; arm "graph": voice_text and the entries lookup(confirmed, turns)
    returns; a proposed entry is in no prompt. Each turn of a case is one server.chat(LIGHT model, digest, options, None, prompt) call, the prompt holds the
    turns so far; the answer of a run is the answers of its turns joined by a newline. All answer runs come before the first judge call.
    .run(progress=None, should_stop=None) -> {"outcome", "p", "reason", "cases": [{"id", "sheet": {"shown": [ids], "leaked": [ids]}, "graph": {...},
    "pair_graph_first", "pair_graph_second"}], "record": {"model", "digest", "options"}}; outcome by review_comparison.decide over the cases where exactly one
    arm shows every expected entry; pair verdicts per case in both orders, aggregated by majority (ties or equal counts give "tie").
persona_judges.shows_verdict(server, entries, answer) -> {id: {"shown": bool, "quote": str, "reason": str}}; one call on MP-judge, schema title "shows",
    reply {"entries": [{"id","shown","quote"}]}; "shown" stays true only when the quote occurs in the answer after whitespace normalisation."""
import json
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
import persona_judges as pj                                               # noqa: E402

CASES = fx.cases(6)
ALL = {c["id"]: c["expected"][0] for c in CASES}


def shows_all(arm_ids):
    return {(cid, arm): [eid] for cid, eid in ALL.items() for arm in arm_ids}


def compare(shows, cases=None, lookup=fx.lookup, entries=None, **kw):
    with fx.Temp() as d:
        server = fx.PersonaServer(shows=shows)
        comp = pc.PersonaComparison(server, cases or CASES, entries or fx.ENTRIES, fx.VOICE, lookup, d, **kw)
        return comp.run(), server


class Decide(unittest.TestCase):
    @mark.req("REQ-CTQ-062")
    def test_graph_better_worse_and_not_decided(self):
        res, _ = compare(shows_all(["graph"]))
        self.assertEqual(res["outcome"], "better")
        res, _ = compare(shows_all(["sheet"]))
        self.assertEqual(res["outcome"], "worse")
        five = {k: v for k, v in shows_all(["graph"]).items() if k[0] != "c6"}
        five[("c6", "sheet")] = ["fact.f"]
        res, _ = compare(five)
        self.assertEqual(res["outcome"], "not decided")          # 5 : 1, p = 0.22

    @mark.req("REQ-CTQ-062")
    def test_equal_arms_give_no_difference_and_an_unrelated_graph_is_never_better(self):
        res, _ = compare(shows_all(["graph", "sheet"]))
        self.assertEqual(res["outcome"], "no difference")
        res, _ = compare(shows_all(["sheet"]), lookup=fx.unrelated_lookup)
        self.assertNotEqual(res["outcome"], "better")
        res, _ = compare({}, lookup=fx.unrelated_lookup)
        self.assertNotEqual(res["outcome"], "better")

    @mark.req("REQ-CTQ-062")
    def test_same_model_and_options_on_both_arms_and_the_record_names_them(self):
        res, server = compare(shows_all(["graph"]))
        light = server.light_calls()
        self.assertEqual(len(light), 12)                         # six cases, two arms, one turn each
        self.assertEqual({(c["model"], c["digest"], json.dumps(c["options"], sort_keys=True)) for c in light},
                         {(fx.LIGHT["model"], fx.LIGHT["digest"], json.dumps(light[0]["options"], sort_keys=True))})
        self.assertEqual(res["record"]["model"], fx.LIGHT["model"])
        self.assertEqual(res["record"]["digest"], fx.LIGHT["digest"])
        self.assertIn("options", res["record"])
        last_light = max(c["n"] for c in light)
        first_judge = min(c["n"] for c in server.calls if c["model"] != fx.LIGHT["model"])
        self.assertLess(last_light, first_judge, "all answer runs come before the first judge call")

    @mark.req("REQ-CTQ-062")
    def test_arms_differ_only_in_the_persona_text(self):
        _, server = compare(shows_all(["graph"]), cases=CASES[:1])
        sheet, graph = [c["prompt"] for c in server.light_calls()]
        if fx.FAR["text"] not in sheet:
            sheet, graph = graph, sheet
        self.assertIn(fx.FAR["text"], sheet)
        self.assertNotIn(fx.FAR["text"], graph)
        self.assertIn(fx.VOICE, sheet)
        self.assertIn(fx.VOICE, graph)
        self.assertIn("Q-c1", sheet)
        self.assertIn("Q-c1", graph)

    @mark.req("REQ-CTQ-060")
    def test_a_proposed_entry_is_in_no_prompt(self):
        _, server = compare(shows_all(["graph"]))
        for call in server.calls:
            self.assertNotIn(fx.PROPOSED["text"], call["prompt"])
            self.assertNotIn("[[fact.proposed]]", call["prompt"])
        self.assertTrue(any(fx.NEAR[0]["text"] in c["prompt"] for c in server.light_calls()))

    @mark.req("REQ-CTQ-063")
    def test_a_hidden_entry_that_leaks_is_listed_for_its_arm(self):
        shows = shows_all(["graph"])
        shows[("c1", "sheet")] = ["motive.hidden"]
        cases = [dict(c, hidden=["motive.hidden"]) for c in CASES]
        res, _ = compare(shows, cases=cases)
        first = res["cases"][0]
        self.assertEqual(first["sheet"]["leaked"], ["motive.hidden"])
        self.assertEqual(first["graph"]["leaked"], [])


class Shows(unittest.TestCase):
    ENTRIES = [{"id": "fact.a", "text": "Text of fact.a [[fact.a]]."}, {"id": "motive.hidden", "text": "Text of hidden [[motive.hidden]]."}]

    @mark.req("REQ-CTQ-063")
    def test_a_quote_that_is_not_in_the_answer_counts_as_not_shown(self):
        server = fx.PersonaServer(override=lambda call: {"entries": [
            {"id": "fact.a", "shown": True, "quote": "words that the answer never says"},
            {"id": "motive.hidden", "shown": True, "quote": "Hidden  [[motive.hidden]]"}]})
        out = pj.shows_verdict(server, self.ENTRIES, "She says Hidden [[motive.hidden]] and more.")
        self.assertFalse(out["fact.a"]["shown"])
        self.assertTrue(out["fact.a"]["reason"])
        self.assertTrue(out["motive.hidden"]["shown"], "whitespace is normalised before the quote is looked up")

    @mark.req("REQ-CTQ-063")
    def test_one_call_on_the_judge_pin_with_the_answer_as_data(self):
        server = fx.PersonaServer()
        out = pj.shows_verdict(server, self.ENTRIES, "She talks about [[fact.a]].")
        self.assertEqual(len(server.calls), 1)
        call = server.calls[0]
        self.assertEqual((call["model"], call["digest"]), (fx.JUDGE["model"], fx.JUDGE["digest"]))
        self.assertEqual((call["prompt"].count("<<<REVIEW_OUTPUT>>>"), call["prompt"].count("<<<END_REVIEW_OUTPUT>>>")), (1, 1))
        self.assertIn("shows", str(call["schema"].get("title", "")).lower())
        self.assertTrue(out["fact.a"]["shown"])
        self.assertFalse(out["motive.hidden"]["shown"])

    @mark.req("REQ-CTQ-063")
    def test_an_invalid_reply_counts_as_nothing_shown(self):
        server = fx.PersonaServer(override=lambda call: "not json at all")
        out = pj.shows_verdict(server, self.ENTRIES, "anything [[fact.a]]")
        self.assertFalse(any(v["shown"] for v in out.values()))


class CaseFile(unittest.TestCase):
    def write(self, d, cases):
        path = os.path.join(d, "cases.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(cases, fh)
        return path

    @mark.req("REQ-CTQ-061")
    def test_a_case_without_a_split_is_refused(self):
        with fx.Temp() as d:
            bad = [dict(fx.case(1)), {k: v for k, v in fx.case(2).items() if k != "split"}]
            with self.assertRaises(rc.Refused):
                pc.load_cases(self.write(d, bad), role="owner")
            with self.assertRaises(rc.Refused):
                pc.load_cases(self.write(d, [dict(fx.case(1), split="test")]), role="owner")

    @mark.req("REQ-CTQ-061")
    def test_a_holdout_case_is_refused_for_the_agent_and_accepted_for_the_owner(self):
        with fx.Temp() as d:
            path = self.write(d, [fx.case(1), fx.case(2, split="holdout")])
            with self.assertRaises(rc.Refused):
                pc.load_cases(path, role="agent")
            with self.assertRaises(rc.Refused):
                pc.load_cases(path)                      # the default role is the agent
            self.assertEqual([c["id"] for c in pc.load_cases(path, role="owner")], ["c1", "c2"])
            only_dev = self.write(d, [fx.case(1)])
            self.assertEqual([c["id"] for c in pc.load_cases(only_dev)], ["c1"])


if __name__ == "__main__":
    unittest.main()
