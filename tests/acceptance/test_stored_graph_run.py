"""Acceptance tests of the stored-graph path of the run (G-V4.GRAPHAPI.RUN, protected after the Plan gate): TC-RUN-044 to TC-RUN-047, TC-WFM-187 and
TC-RUN-048 (A-190), TC-RUN-050 (A-191, A-192), TC-WFM-187 and
TC-WFM-115 (REQ-RUN-042 to 046, REQ-RUN-048, REQ-WFM-168, REQ-WFM-115) against Core with `graph_store=` (D-480), on the scripted replies of REQ-WFM-058 and a throw-away
files store (TR-RUN-005, -006, -009). The model here is the scripted fake: it shows the code path, never decides an eval criterion. TC-RUN-045 is green from the
start (it guards a run without a stored graph); the others are red until the runner task. "No step ran" is shown by the model and the tools as markers: every
step of verify_claim with an effect goes through one of them, and the sound twin of each check shows they fire (TR-RUN-006).
Run with: python tests/acceptance/test_stored_graph_run.py
"""
import json
import os
import sys
import tempfile
import unittest
from mia_kokoro.skill_store import skill_file   # the core's own files (D-1060, A-390)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(REPO, "tests", "helpers", "mocks"))

from markers import mark                                                      # noqa: E402
from call_recording import RecordingModel, Recording, ScriptedModel, first_difference   # noqa: E402
from rules_graphs import converted_skills                                     # noqa: E402
from run_store import INPUTS, LIBRARY, SIX, SKILLS, ThrowAwayStore, old_run, oracle, run_record, scripted_tools, stored_run   # noqa: E402
import skill_converter                                                        # noqa: E402

# the two headings of the context paragraphs with nothing under them (G-V4.REVIEWCTX), as json.dumps writes them
EMPTY_PARAGRAPHS = "Review knowledge (confirmed, data):\\n\\n\\nField knowledge (confirmed, data):\\n\\n\\n"

GRAPHS = dict(converted_skills())     # built at test time (TR-RUN-004)
VERIFY = GRAPHS["verify_claim.md"]


def cycle_in(stored):
    """the graph with one connection added that makes the writer of an input step read its own result: a cycle the save path would refuse (the rules)"""
    out = json.loads(json.dumps(stored))
    first = next(e for e in out["edges"] if e["from"].startswith("input."))
    out["edges"].append({"id": "cycle", "from": first["to"], "to": first["from"], "data": {}})
    return out


class StoreCase(unittest.TestCase):
    def setUp(self):
        self.store = ThrowAwayStore()
        self.addCleanup(self.store.close)
        self.runs = tempfile.mkdtemp(prefix="run-log-")
        self.addCleanup(__import__("shutil").rmtree, self.runs, True)


class RunFromTheStore(StoreCase):
    @mark.req("REQ-RUN-042")
    def test_a_skill_with_a_stored_graph_runs_from_it(self):
        """TC-RUN-044: verify_claim reads its stored graph once, by its ID, newest version, and gives the answer of the in-memory converted run.

        Example: the read is [("verify.single@1", None)]; the answer equals run_converted's.
        """
        # Given: the converted graph of verify_claim saved through CORE's save path; scripted replies; the answer of the in-memory converted run
        self.store.save(VERIFY)
        rec = Recording()
        in_memory = skill_converter.run_converted("verify_claim", INPUTS["verify_claim"], model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec),
                                                  skills_dir=SKILLS, library_dir=LIBRARY).answer
        # When: verify_claim runs one claim
        result, _, _ = stored_run("verify_claim", self.store, self.runs)
        # Then: the graph was read once, by its ID, at its newest version
        self.assertEqual(self.store.reads, [("verify.single@1", None)])
        # And: the answer equals the answer of the in-memory converted run
        self.assertEqual((result.status, result.answer), ("done", in_memory))

    @mark.req("REQ-RUN-043")
    def test_without_a_stored_graph_the_six_skills_run_as_before(self):
        """TC-RUN-045: with an empty store each of the six skills makes the model calls and gives the answer recorded at goal/v4.

        Example: research makes the 5 recorded model calls and the recorded answer; extract_claims_rules makes none.
        """
        # Given: an empty throw-away store; the scripted replies; the oracle recorded at goal/v4
        recorded = oracle()["old_runner"]
        for skill in SIX:
            with self.subTest(skill=skill):
                # When: the skill runs its scripted input
                result, rec, _ = stored_run(skill, self.store, self.runs)
                # Then: the recorded model calls (order, prompt, options) and the recorded answer, 0 differences
                # A-333 (G-V4.REVIEWCTX): research's planning prompt starts with the two headings of the context paragraphs, empty with an empty store; the recorded calls have none
                calls = json.dumps(rec.model_calls()).replace(EMPTY_PARAGRAPHS, "")
                self.assertEqual(json.loads(calls), recorded[skill]["model_calls"])
                self.assertEqual(json.loads(json.dumps(result.answer)), recorded[skill]["answer"])
        self.assertEqual(self.store.reads, [])      # an empty store: nothing was found, and the run did not need a stored graph

    @mark.req("REQ-RUN-044")
    def test_the_run_record_names_graph_and_version(self):
        """TC-RUN-046: the run record of a run from the store has graph and graph_version (the newest); a run without a stored graph has neither field.

        Example: graph "verify.single@1", graph_version 2 after two saves; with an empty store neither key is in the record.
        """
        # Given: verify.single@1 saved twice (the second with a changed description), and an empty store
        self.store.save(VERIFY)
        self.assertEqual(self.store.save(dict(VERIFY, description="changed")), 2)
        # When: verify_claim runs once against each store
        result, _, core = stored_run("verify_claim", self.store, self.runs)
        empty = ThrowAwayStore()
        self.addCleanup(empty.close)
        other_runs = tempfile.mkdtemp(prefix="run-log-")
        self.addCleanup(__import__("shutil").rmtree, other_runs, True)
        without, _, other = stored_run("verify_claim", empty, other_runs)
        # Then: the first record names the graph and version 2, the second neither
        record = run_record(core, result)
        self.assertEqual((record.get("graph"), record.get("graph_version")), ("verify.single@1", 2))
        bare = run_record(other, without)
        self.assertEqual(("graph" in bare, "graph_version" in bare), (False, False))

    @mark.req("REQ-RUN-045")
    def test_a_stored_graph_that_cannot_run_is_refused_and_named(self):
        """TC-RUN-047: a version 2 with a cycle ends the run refused, naming cycle, the graph ID and version 2, and no step runs; version 1 alone runs.

        Example: error mentions "cycle", "verify.single@1" and "version 2"; the model and the tools were called 0 times; with version 1 only: done, model called.
        """
        # Given: version 1 sound and a version 2 that has a cycle (planted: the save path refuses cycles); the model and the tools as markers
        self.store.save(VERIFY)
        self.store.save(dict(VERIFY, description="version 2"))
        self.store.plant("verify.single@1", cycle_in)
        # When: verify_claim runs
        result, rec, core = stored_run("verify_claim", self.store, self.runs)
        # Then: refused, naming the rule, the graph and the version; no marker fired; the runner did not fall back to version 1
        self.assertEqual(result.status, "refused")
        for part in ("cycle", "verify.single@1", "version 2"):
            self.assertIn(part, result.error)
        self.assertEqual((rec.model_calls(), rec.tool_calls()), ([], []))
        # And: the sound twin (version 1 alone) runs to the end and fires its markers
        twin = ThrowAwayStore()
        self.addCleanup(twin.close)
        twin.save(VERIFY)
        sound, sound_rec, _ = stored_run("verify_claim", twin, tempfile.mkdtemp(prefix="run-log-"))
        self.assertEqual(sound.status, "done")
        self.assertGreaterEqual(len(sound_rec.model_calls()), 1)

    @mark.req("REQ-RUN-046")
    def test_the_answer_is_the_value_of_the_pipelines_result_step(self):
        """TC-RUN-048 (A-190): each of the six skills run from its stored graph gives the answer the oracle recorded for the old runner.

        Example: research, whose stored graph has 22 data steps no step reads, answers with the value of var.answer#2, as recorded.
        """
        # Given: the oracle's answers of the old runner; research's stored graph has more than one data step that no step reads
        recorded = oracle()["old_runner"]
        research = GRAPHS["research.md"]
        unread = {n["id"] for n in research["nodes"] if n["data"].get("type") == "data"} - {e["from"] for e in research["edges"]}
        self.assertGreater(len(unread), 1)
        for skill in SIX:
            with self.subTest(skill=skill):
                # When: the skill runs its scripted input from its stored graph
                store = ThrowAwayStore()
                self.addCleanup(store.close)
                store.save(GRAPHS[skill + ".md"])
                result, _, _ = stored_run(skill, store, tempfile.mkdtemp(prefix="run-log-"))
                # Then: it read the stored graph once and gives the recorded answer
                self.assertEqual(len(store.reads), 1)
                self.assertEqual(json.loads(json.dumps(result.answer)), recorded[skill]["answer"])

    @mark.req("REQ-RUN-048")
    def test_a_variant_run_does_not_use_the_stored_graph(self):
        """TC-RUN-050 (A-191, A-192): with the skill's and the variant's graph stored, a variant run asks the store 0 times, has no graph in its record and runs as without a store.

        Example: verify_claim with verify.jury@1 against a store holding verify.single@1 and verify.jury@1: asked [], reads [], 3 model calls, done, as on a Core without a store.
        """
        for skill, variant in (("verify_claim", "verify.jury@1"), ("research", "research.baseline@1")):
            with self.subTest(skill=skill):
                # Given: the skill's own graph and the variant's graph saved into a throw-away store that counts both kinds of read (A-192); the scripted replies
                store = AskCountingStore()
                self.addCleanup(store.close)
                store.save(GRAPHS[skill + ".md"])
                store.save(variant_graph(skill, variant))
                # When: the skill runs its scripted input with the variant, against the store and on a Core without a store
                result, rec, core = variant_run(skill, variant, store)
                without, bare = variant_run(skill, variant, None)[:2]
                # Then: the store was asked for no graph's versions and read 0 times, and the run record has neither graph nor graph_version
                self.assertEqual((store.asked, store.reads), ([], []))
                record = run_record(core, result)
                self.assertEqual(("graph" in record, "graph_version" in record), (False, False))
                # And: the model calls and the answer equal those of the same variant without a store
                self.assertEqual((result.status, without.status), ("done", "done"))
                self.assertIsNone(first_difference(bare.model_calls(), rec.model_calls()), "%s: the calls differ" % skill)
                self.assertEqual(json.loads(json.dumps(result.answer)), json.loads(json.dumps(without.answer)))
                # And: the sound twin, the same skill without a variant against the same kind of store, asks for and reads its own graph once (both counters can fire)
                twin = AskCountingStore()
                self.addCleanup(twin.close)
                twin.save(GRAPHS[skill + ".md"])
                twin.save(variant_graph(skill, variant))
                stored_run(skill, twin, tempfile.mkdtemp(prefix="run-log-"))
                own = GRAPHS[skill + ".md"]["id"]
                # A-333 (G-V4.REVIEWCTX): the reads of research ask the store for the context graphs too; only the skill's own graph is counted here
                self.assertEqual(([g for g in twin.asked if not g.startswith("ctx.")], [r for r in twin.reads if not r[0].startswith("ctx.")]), ([own], [(own, None)]))


class AskCountingStore(ThrowAwayStore):
    """the throw-away store of TR-RUN-009 that also counts `graph_versions` as a read (A-192): asking for a graph's versions is how the run looks for it"""

    def __init__(self):
        super().__init__()
        self.asked = []

    def graph_versions(self, graph_id):
        self.asked.append(graph_id)
        return self.model.graph_versions(graph_id)


def variant_graph(skill, variant):
    """the variant pipeline converted and bound under the skill's settings, as converted_skills() builds a skill's own graph (TR-RULES-004); its ID is `<variant>`"""
    import pipeline_graph
    from library import Library
    from skill_converter import _latest_nodes
    from skill_store import load_skill
    cwd = os.getcwd()
    os.chdir(REPO)
    try:
        nodes, lib = _latest_nodes("library/nodes"), Library("library")
        bound = dict(load_skill(skill_file("skills", skill)), pipeline=variant)
        found = pipeline_graph.convert({k: v for k, v in lib.resolve(variant, "pipeline").items() if not k.startswith("_")}, nodes, 300)
        graph = pipeline_graph.bind_skill(found["graph"], nodes, bound, None)
    finally:
        os.chdir(cwd)
    assert graph["id"] == variant, "the variant's graph has the ID %s, not %s" % (graph["id"], variant)
    return graph


def variant_run(skill, variant, store):
    """Core with the variant pipeline given by the caller, with `graph_store=` the store or none, on the scripted replies; returns (result, recording, core)"""
    from core import Core
    from library import Library
    rec = Recording()
    extra = {"graph_store": store} if store is not None else {}
    core = Core(SKILLS, Library(LIBRARY), tempfile.mkdtemp(prefix="run-log-"), model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec), **extra)
    return core.run(skill, INPUTS[skill], pipeline=variant, started_by="command"), rec, core


class SameCallsAndOutputs(StoreCase):
    @mark.req("REQ-WFM-168")
    def test_the_stored_graph_makes_the_model_calls_of_the_old_runner(self):
        """TC-WFM-187: for each of the six skills the model calls from the stored graph equal those of the old runner; a planted option is reported.

        Example: research from its stored graph: the same 5 calls; with temperature 0.2 in descriptor.model the diff names call 1, field options.
        """
        for skill in SIX:
            with self.subTest(skill=skill):
                # Given: the skill saved into the store; When: it runs from there and on the old runner, on the same scripted replies
                store = ThrowAwayStore()
                self.addCleanup(store.close)
                store.save(GRAPHS[skill + ".md"])
                _, old = old_run(skill, tempfile.mkdtemp(prefix="run-log-"))
                result, new, _ = stored_run(skill, store, tempfile.mkdtemp(prefix="run-log-"))
                # Then: the lists of model calls (order, prompt text, options) are equal, and the run was from the stored graph
                self.assertEqual(len(store.reads), 1)
                self.assertIsNone(first_difference(old.model_calls(), new.model_calls()), "%s: the calls differ" % skill)
        # And: with one option changed in the stored graph the check fails and names the first differing call
        for skill in [s for s in SIX if s != "extract_claims_rules"]:
            with self.subTest(planted=skill):
                changed = json.loads(json.dumps(GRAPHS[skill + ".md"]))
                node = next(n for n in changed["nodes"] if n["id"] == "descriptor.model")
                node["data"]["value"]["options"] = {"temperature": 0.2}
                store = ThrowAwayStore()
                self.addCleanup(store.close)
                store.save(changed)
                _, old = old_run(skill, tempfile.mkdtemp(prefix="run-log-"))
                _, new, _ = stored_run(skill, store, tempfile.mkdtemp(prefix="run-log-"))
                diff = first_difference(old.model_calls(), new.model_calls())
                self.assertIsNotNone(diff)
                self.assertEqual((diff["call"], diff["field"]), (1, "options"))

    @mark.req("REQ-WFM-115")
    def test_the_rule_based_skill_gives_the_same_outputs_from_the_stored_graph(self):
        """TC-WFM-115: the 51 dev cases of EV-extraction give equal outputs from the stored graph and on the old runner; a planted difference names the case.

        Example: 51 equal outputs; with the output of one case changed the report is {"case": "num-budget", ...}.
        """
        # Given: extract_claims_rules saved; the 51 dev cases of EV-extraction (no model)
        with open(os.path.join(REPO, "eval", "suites", "extraction", "cases.jsonl"), encoding="utf-8") as fp:
            cases = [c for c in map(json.loads, fp) if "split:dev" in c["tags"]]
        self.assertEqual(len(cases), 51)
        self.store.save(GRAPHS["extract_claims_rules.md"])
        # When: every case runs from the stored graph and on the old runner in the same check
        old, new = {}, {}
        for case in cases:
            old[case["id"]] = old_run_case(case, self.runs)
            result, _, _ = stored_run("extract_claims_rules", self.store, self.runs, inputs=case["input"])
            new[case["id"]] = result.answer
        # Then: the 51 outputs are equal
        self.assertEqual(differing(old, new), [])
        self.assertEqual(len(self.store.reads), 51)
        # And: a planted difference in one output is reported with the case
        planted = dict(new, **{cases[0]["id"]: {"claims": [], "dropped": [], "snapped": 99}})
        self.assertEqual([d["case"] for d in differing(old, planted)], [cases[0]["id"]])


def old_run_case(case, folder):
    from core import Core
    from library import Library
    rec = Recording()
    core = Core(SKILLS, Library(LIBRARY), folder, model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec))
    return core.run("extract_claims_rules", case["input"], started_by="command").answer


def differing(old, new):
    """[{"case", "old", "new"}] for every case whose outputs differ"""
    return [{"case": case, "old": old[case], "new": new.get(case)} for case in old if old[case] != new.get(case)]


if __name__ == "__main__":
    unittest.main()
