"""
The playback after a move (G-V4.REPLAY, level contract, stage 2): TC-GA-108 of specs/mia/goals/G-V4.REPLAY/test-spec.md, under TR-REPLAY-005 (the
seeded generator), 009 (the two sides), 011 (the move to PostgreSQL) and 014. The 20 seeded graphs are kept on a files store, moved with
TRANSFER's code as merged (graph_store_transfer.move_store, unchanged) to a throw-away PostgreSQL 16 database started by the test (postgres:16
local, never pulled, data on tmpfs, as tests/test_storage_postgres.py through tests/helpers/core_stores.py) and back to a new files store; the
page's playback module plays each graph over routes 4, 5 and 7 of the source and of the destination. Skipped with the reason where podman, the
image or psycopg 3 is missing, never passed. Run with the venv mia312:
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_replay_move.py
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

import replay_contract as rc       # noqa: E402
import replay_generator as gen     # noqa: E402
from markers import mark           # noqa: E402


def tearDownModule():
    import core_stores
    core_stores.stop_database()


def steps_key(steps):
    """the steps of a playback as the check compares them: kind, version, entry number, kind of jump and the played graph's content"""
    import graph_api_v2
    return [json.dumps({"kind": s["kind"], "version": s["version"], "n": s.get("n"), "jump": s.get("jump"), "graph": graph_api_v2.content(s["graph"])},
                       sort_keys=True) for s in steps]


class ReplayAfterMove(unittest.TestCase):

    @mark.req("REQ-GA-131")
    def test_TC_GA_108_the_same_playback_after_a_move(self):
        """TC-GA-108 (HR-012): the 20 seeded graphs moved files -> PostgreSQL -> new files store give, played by the page's playback module from
        version 1 to the last, the same steps one by one at the source and at the destination, and route 7 gives the same records at both places.
        Example: seq.1 with versions 1 to n: step k at the destination has the kind, version, entry number and content of step k at the source."""
        import core_stores
        import graph_store_transfer
        # Given the 20 seeded graphs on a files store and a throw-away PostgreSQL store (skipped with its reason where it cannot run)
        database = core_stores.fresh_backend("postgres", self)
        source, anna = rc.real_routes(self, "files")
        for seed in gen.SEEDS:
            gen.generate(source, anna, seed)
        destination_backend = core_stores.fresh_backend("files", self)
        # When TRANSFER moves them to PostgreSQL and back to a fresh files store
        graph_store_transfer.move_store(source.raw, database)
        graph_store_transfer.move_store(database, destination_backend)
        destination, anna_there = rc.real_routes(self, backend=destination_backend)
        # And the page's playback module plays each graph at both places
        ids = [gen.graph_id(s) for s in gen.SEEDS]
        at_source = {gid: g for gid, g in rc.graphs_of(source, anna).items() if gid in ids}
        at_destination = {gid: g for gid, g in rc.graphs_of(destination, anna_there).items() if gid in ids}
        self.assertEqual(sorted(at_destination), sorted(ids), "graphs missing after the move")
        play = lambda graphs: rc.run_js([{"op": "play", "records": graphs[gid]["records"], "from": 1, "to": max(graphs[gid]["contents"]),       # noqa: E731
                                          "contents": {str(k): v for k, v in graphs[gid]["contents"].items()}} for gid in ids])
        here, there = play(at_source), play(at_destination)
        # Then the steps are the same, one by one, at both places
        differing = ["%s step %d" % (gid, i + 1) for gid, a, b in zip(ids, here, there)
                     for i, (x, y) in enumerate(zip(steps_key(a["steps"]), steps_key(b["steps"]))) if x != y]
        differing += ["%s: %d steps at the source, %d at the destination" % (gid, len(a["steps"]), len(b["steps"]))
                      for gid, a, b in zip(ids, here, there) if len(a["steps"]) != len(b["steps"])]
        print("TC-GA-108: %d graphs, %d steps compared" % (len(ids), sum(len(a["steps"]) for a in here)), file=sys.stderr)
        self.assertGreater(sum(len(a["steps"]) for a in here), 0, "nothing compared (TR-REPLAY-009)")
        self.assertEqual(differing, [])
        # And the records of every graph are the same at both places
        self.assertEqual({gid: at_destination[gid]["records"] for gid in ids}, {gid: at_source[gid]["records"] for gid in ids})


if __name__ == "__main__":
    unittest.main()
