"""
Contract checks of the replay part (G-V4.REPLAY, level contract, stage 1): TC-GA-105, 106 and 107 of specs/mia/goals/G-V4.REPLAY/test-spec.md,
under TR-REPLAY-003 and 008 (F1 and F2 through REPLAY's own wrapper), 004 (the golden store), 005 (the seeded generator), 009 (the two sides) and
014. The Python side is `apply_change`, `derive` and `content` of the product's graph_api_v2.py and routes 4, 5 and 7 of the real backend on a
files store in a new temporary folder; the JavaScript side is the product's graph_app/playback.js and comparison.js under Node, fed the same
route answers (tests/helpers/replay_contract_runner.mjs). Each check prints what it compared and fails on zero. Exact; no statistical rule
(the generator is deterministic, D-699: seeds 1 to 20, one run decides).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_replay_contract.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

import replay_contract as rc       # noqa: E402  (puts the repository and the helpers on the path)
import replay_generator as gen     # noqa: E402
import replay_sequences            # noqa: E402
from markers import mark           # noqa: E402
from replay_faults import RecordFaults  # noqa: E402


def setUpModule():
    global KEEPER, GOLDEN, SEEDED, TOTALS, SEQ_B
    KEEPER = unittest.TestCase()          # holds the clean-ups of the stores built once for the module
    # the golden store of TR-REPLAY-004
    api, anna = rc.golden(KEEPER)
    GOLDEN = rc.graphs_of(api, anna)
    # the 20 seeded graphs of TR-REPLAY-005 on a store of their own
    api, anna = rc.real_routes(KEEPER, "files")
    TOTALS = {k: 0 for k in gen.MINIMUM}
    for seed in gen.SEEDS:
        for k, v in gen.generate(api, anna, seed).items():
            TOTALS[k] += v
    SEEDED = {gid: g for gid, g in rc.graphs_of(api, anna).items() if gid.startswith("seq.")}
    # sequence B on cp2.multi of a third store, for the faults F1 and F2 (TR-REPLAY-003)
    suite = rc.v3_suite()
    api, anna = rc.real_routes(KEEPER, "files")
    for n, author in ((1, "anna"), (2, "ben"), (3, "anna"), (4, "ben")):
        api.seed(suite.small("cp2.multi", "t%d" % n), author)
    replay_sequences.keep(rc.SequenceRoutes(api, anna, "cp2.multi"), "B")
    SEQ_B = (api, anna)


def tearDownModule():
    KEEPER.doCleanups()


def records_played(graphs):
    """every record with a start version (editor and derived) of `graphs` as (graph, record, the start version's content)"""
    for gid, g in sorted(graphs.items()):
        for record in g["records"]:
            if record["kind"] in ("editor", "derived"):
                yield gid, record, g["contents"][record["from_version"]]


class ReplayContract(unittest.TestCase):

    @mark.req("REQ-GA-128", "REQ-GA-108")
    def test_TC_GA_105_the_page_plays_back_as_the_backend_does(self):
        """TC-GA-105: every entry of every record of the golden store and of the 20 seeded graphs, played one at a time from the version it started
        on by apply_change and by the page's playback module, gives the same graph or the same refusal; F1's entry is refused by both, and F2's
        empty record differs from version 6 on both sides.
        Example: golden cp2.multi version 8 (editor, change_header description "steps of the first round" -> "the record's own description"):
        both sides give version 7 with the new description; F1's entry 2 of version 6 (var.in from a stale before) refused at index 1 by both."""
        # Given the golden store and the 20 seeded graphs on the real backend
        played = list(records_played(GOLDEN)) + list(records_played(SEEDED))
        # When every record is played entry by entry by apply_change and by the page's playback module
        answers = rc.run_js([{"op": "apply", "graph": base, "entries": r["entries"]} for _, r, base in played])
        differing, refused_once, entries = [], [], 0
        for (gid, record, base), js in zip(played, answers):
            states, refused = rc.python_apply(base, record["entries"])
            entries += len(record["entries"])
            # Then after every entry both give the same graph
            for i, (a, b) in enumerate(zip(states, js["states"])):
                if not rc.same_content(a, b):
                    differing.append("%s version %d entry %d" % (gid, record["version"], i + 1))
            # And an entry is refused by both or by neither
            if refused != js["refused"] or len(states) != len(js["states"]):
                refused_once.append("%s version %d: backend refuses %r, page %r" % (gid, record["version"], refused, js["refused"]))
        print("TC-GA-105: %d records, %d entries compared" % (len(played), entries), file=sys.stderr)
        self.assertGreater(entries, 0, "nothing compared (TR-REPLAY-009)")
        self.assertEqual(differing, [])
        self.assertEqual(refused_once, [])
        # And F1's entry (version 6 of sequence B, through the wrapper) is refused by both at its index
        api, anna = SEQ_B
        f1 = RecordFaults(lambda gid: api.changes(anna, gid), ["F1"])
        record = next(r for r in f1("cp2.multi") if r["version"] == 6)
        base = api.read_graph(anna, "cp2.multi", record["from_version"])["graph"]
        self.assertEqual(f1.fired["F1"], 1, "F1 never fired (TR-REPLAY-008)")
        self.assertEqual(rc.python_apply(base, record["entries"])[1], 1, "the backend does not refuse F1's entry")
        self.assertEqual(rc.run_js([{"op": "apply", "graph": base, "entries": record["entries"]}])[0]["refused"], 1, "the page does not refuse F1's entry")
        # And F2's record (version 6 without entries) leaves version 5 on both sides, which differs from version 6
        f2 = RecordFaults(lambda gid: api.changes(anna, gid), ["F2"])
        records = f2("cp2.multi")
        contents = {v: api.read_graph(anna, "cp2.multi", v)["graph"] for v in range(4, 8)}
        self.assertEqual(f2.fired["F2"], 1, "F2 never fired (TR-REPLAY-008)")
        empty = next(r for r in records if r["version"] == 6)["entries"]
        states, _ = rc.python_apply(contents[5], empty)
        self.assertFalse(rc.same_content(states[-1] if states else contents[5], contents[6]), "the backend's play-back of F2 gives version 6")
        play = rc.run_js([{"op": "play", "records": records, "contents": {str(k): v for k, v in contents.items()}, "from": 4, "to": 7}])[0]
        self.assertEqual([b["identical"] for b in play["boundaries"] if b["version"] == 6], [False], "the page says version 6 identical under F2")

    @mark.req("REQ-GA-129")
    def test_TC_GA_106_the_pages_difference_is_the_backends(self):
        """TC-GA-106: for every ordered pair (earlier, later) of versions of every graph of the golden store and of the 20 seeded graphs, derive and
        the page's difference module give the same list in the same order (op, target, before, after, a removed step's connections; JSON with
        sorted keys).
        Example: golden cp2.multi 4 -> 5: [change_step step.write {"type": "transform", "toolbox_id": "t4"} -> {... "t5"}] on both sides."""
        import graph_api_v2
        # Given the golden store and the 20 seeded graphs
        pairs = [(gid, a, b, g["contents"][a], g["contents"][b]) for gid, g in sorted({**GOLDEN, **SEEDED}.items())
                 for a in g["contents"] for b in g["contents"] if a < b]
        # When every pair is compared by derive and by the page's difference module
        answers = rc.run_js([{"op": "difference", "before": x, "after": y} for _, _, _, x, y in pairs])
        # Then both lists are the same for every pair
        differing = ["%s %d -> %d" % (gid, a, b) for (gid, a, b, x, y), js in zip(pairs, answers)
                     if rc.difference_key(graph_api_v2.derive(x, y)) != rc.difference_key(js["entries"])]
        print("TC-GA-106: %d pairs compared" % len(pairs), file=sys.stderr)
        self.assertGreater(len(pairs), 0, "nothing compared (TR-REPLAY-009)")
        self.assertEqual(differing, [])

    @mark.req("REQ-GA-130")
    def test_TC_GA_107_every_version_explained_seeded_sequences(self):
        """TC-GA-107 (HR-010): each of the 20 seeded graphs played by the page's playback module from version 1 to its last over routes 4, 5 and 7:
        every boundary and the end identical, every version reached by its chained record or by a named jump; the generator reached the counts of
        D-713, and seed 1 generated twice gives the same records.
        Example: a graph whose version 2 is an editor record of 3 entries and version 3 a restore of 1: steps 2.1, 2.2, 2.3, jump 3 (restore);
        boundaries 2 and 3 identical; the last step's graph equals version 3."""
        # Given the 20 seeded graphs (seeds 1 to 20) kept through the real backend
        self.assertEqual(sorted(SEEDED), sorted(gen.graph_id(s) for s in gen.SEEDS))
        # And the generator reached its minimum counts
        print("TC-GA-107: generator counts %s" % TOTALS, file=sys.stderr)
        self.assertEqual(gen.shortfall(TOTALS), {}, "the generator's minimum counts (D-713) are not reached; amend the generator, never the seeds")
        # When the page's playback module plays each graph from its first version to its last
        jobs = [(gid, g, max(g["contents"])) for gid, g in sorted(SEEDED.items())]
        answers = rc.run_js([{"op": "play", "records": g["records"], "contents": {str(k): v for k, v in g["contents"].items()}, "from": 1, "to": last}
                             for _, g, last in jobs])
        # Then every version is explained and every boundary and the end are identical
        problems = {gid: p for (gid, g, last), js in zip(jobs, answers)
                    for p in [rc.explained(g["records"], js["steps"], js["boundaries"], g["contents"], last)] if p}
        print("TC-GA-107: %d graphs, %d versions played" % (len(jobs), sum(last for _, _, last in jobs)), file=sys.stderr)
        self.assertEqual(problems, {})
        # And seed 1 generated again on a fresh store gives the same records (time aside: it is the clock's, not the generator's)
        again, anna = rc.real_routes(self, "files")
        gen.generate(again, anna, 1)
        self.assertEqual(rc.without_time(again.changes(anna, gen.graph_id(1))), rc.without_time(SEEDED[gen.graph_id(1)]["records"]))

    @mark.req("REQ-GA-128")
    def test_golden_store_holds_every_kind_of_record(self):
        """TC-GA-105 and 106, their setup (TR-REPLAY-004): the golden store holds at least one record of each kind editor, derived, restore and before_the_record, and a change_header entry.
        Example: cp2.multi: versions 1 to 4 before_the_record, 5 derived, 6 restore, 7 derived (change_header), 8 editor (change_header)."""
        # Given the golden store, When its records are counted by kind
        kinds = {}
        for g in GOLDEN.values():
            for r in g["records"]:
                kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
        headers = sum(1 for g in GOLDEN.values() for r in g["records"] for e in r["entries"] if e["op"] == "change_header")
        print("golden store: records per kind %s, change_header entries %d" % (kinds, headers), file=sys.stderr)
        # Then each of the four kinds is there at least once, and a change_header entry
        self.assertEqual({k for k in kinds if kinds[k] > 0} >= {"editor", "derived", "restore", "before_the_record"}, True, kinds)
        self.assertGreater(headers, 0)


if __name__ == "__main__":
    unittest.main()
