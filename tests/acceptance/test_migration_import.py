"""
Acceptance tests of the import of a skill's pipeline as its stored graph (group IM of G-V4.GRAPHSTORE.MIGRATION): TC-WFM-209 to TC-WFM-211
(REQ-WFM-216 to 221).

The import must give exactly the graphs RUN's checks and equivalence runs used: the fixtures in tests/fixtures/graphs, unchanged against commit
45260553 (TR-MIGRATION-003, checked by git before each comparison). The Core is the one of RUN's checks on the scripted replies; no model is
called (TR-MIGRATION-007). Every store is a new files store in a temporary folder (TR-MIGRATION-011). Red until graph_import.py is built.

Run with: python tests/acceptance/test_migration_import.py
"""
import os
import shutil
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

from markers import mark                                           # noqa: E402
import graph_import                                                # noqa: E402
from call_recording import Recording, RecordingModel, ScriptedModel   # noqa: E402
from core_stores import fresh_backend                              # noqa: E402
from run_store import LIBRARY, SKILLS, scripted_tools              # noqa: E402
from transfer_stores import entries                                # noqa: E402
import migration_stores as ms                                      # noqa: E402
import pipeline_graph                                              # noqa: E402
import skill_converter                                             # noqa: E402
from graph_model import GraphModel                                 # noqa: E402
from library import Library                                        # noqa: E402
from mia_agent import Storage                                        # noqa: E402

# the six skills with an equivalence suite and the stored graph `<pipeline>@<version>` of each (the fixtures of RUN, D-490, D-495)
# A-332 (G-V4.REVIEWCTX): the research skill runs research.escalate@4 now (three reads before the planning step); no fixture of RUN exists for it, so its
# stored graph is compared with the converter's graph of the same pipeline, built now (RESEARCH_GRAPH below)
SIX = {"verify_claim": "verify.single@1", "research": "research.escalate@4", "plan_question": "plan.free@1",
       "verify_computable": "verify.computable@2", "extract_claims": "extract.llm@1", "extract_claims_rules": "extract.rules@1"}
def RESEARCH_GRAPH(core):
    """the stored form the converter makes of the research skill's pipeline with the skill's seconds, built here from the converter and not by graph_import (A-332)"""
    skill = core.skills.get("research")
    pipeline = core.library.resolve(skill["pipeline"], "pipeline")
    nodes = skill_converter._latest_nodes(os.path.join(core.library.shipped_dir, "nodes"))
    found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, skill["budget"]["seconds"])
    return pipeline_graph.bind_skill(found["graph"], nodes, skill, None)


NUMBER_SKILL = """---
name: number_test
version: 1
description: "a test skill bound to the pipeline verify.number_gate@5, which the converter refuses"
model: {profile: light}
pipeline: verify.number_gate@5
tools: []
budget: {steps: 12, seconds: 300}
status_block: false
---
"""


def make_core(test, skills=SKILLS):
    runs = tempfile.mkdtemp(prefix="import-runs-")
    test.addCleanup(shutil.rmtree, runs, True)
    from core import Core
    rec = Recording()
    return Core(skills, Library(LIBRARY), runs, model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec))


class ImportCase(unittest.TestCase):
    def setUp(self):
        self.backend = fresh_backend("files", self)
        ms.assert_throw_away(self, self.backend)
        self.storage = Storage(self.backend)
        self.store = GraphModel(self.storage, "import")
        self.core = make_core(self)

    def versions(self, graph_id):
        return [v["version"] for v in self.store.graph_versions(graph_id)]

    def steps_and_connections(self, graph_id, version=None):
        graph = self.store.read_graph(graph_id, version)
        return graph["nodes"], graph["edges"]


class FirstImport(ImportCase):
    @mark.req("REQ-WFM-216", "REQ-WFM-217")
    def test_the_first_import_stores_the_fixture_graph_and_again_adds_nothing(self):
        """TC-WFM-209: each of the six skills imported into an empty store is version 1 of <pipeline>@<version>, equal to its fixture; verify_claim
        imported again answers unchanged and keeps one version; no skill record is written (D-571).

        Example: verify_claim -> {"status": "saved", "graph": "verify.single@1", "version": 1}; again -> "unchanged", versions [1].
        """
        for skill, graph_id in sorted(SIX.items()):
            with self.subTest(skill=skill):
                # Given: the skill's fixture as RUN used it (unchanged against 45260553)
                fixture = RESEARCH_GRAPH(self.core) if skill == "research" else ms.fixture_at_commit(graph_id)
                # When: the skill is imported the first time
                answer = graph_import.import_skill(self.core, skill, self.store)
                # Then: version 1 of <pipeline>@<version>, equal in steps and connections to the fixture
                self.assertEqual((answer["status"], answer["graph"], answer["version"]), ("saved", graph_id, 1))
                self.assertEqual(self.steps_and_connections(graph_id), (fixture["nodes"], fixture["edges"]))
        # When: verify_claim is imported once more
        again = graph_import.import_skill(self.core, "verify_claim", self.store)
        # Then: unchanged, still one version
        self.assertEqual((again["status"], again["graph"], again["version"]), ("unchanged", "verify.single@1", 1))
        self.assertEqual(self.versions("verify.single@1"), [1])


class ChangedImport(ImportCase):
    @mark.req("REQ-WFM-218", "REQ-WFM-219")
    def test_a_changed_import_lists_the_differences_and_saves_only_with_the_yes(self):
        """TC-WFM-210: one prompt of the stored verify_claim graph changed by hand (version 2): without the yes the import lists that step and field
        and saves nothing; with it version 3 equals the converted pipeline; versions 1 and 2 stay as they were.

        Example: differences [{"what": "step", "id": "literal.judge.context", "change": "changed", "fields": ["value"]}]; then version 3.
        """
        # Given: verify_claim imported, then the prompt text of the judge (literal.judge.context) changed by hand as version 2
        fixture = ms.fixture_at_commit("verify.single@1")
        self.assertEqual(graph_import.import_skill(self.core, "verify_claim", self.store)["status"], "saved")
        edited = self.store.read_graph("verify.single@1")
        next(n for n in edited["nodes"] if n["id"] == "literal.judge.context")["data"]["value"] = "a strict checker"
        self.assertEqual(self.store.save_graph(edited).version, 2)
        # When: verify_claim is imported without the yes
        listed = graph_import.import_skill(self.core, "verify_claim", self.store)
        # Then: the changed step and its field are listed, nothing saved
        self.assertEqual((listed["status"], listed["differences"]),
                         ("differs", [{"what": "step", "id": "literal.judge.context", "change": "changed", "fields": ["value"]}]))
        self.assertEqual(self.versions("verify.single@1"), [1, 2])
        # And: with the yes version 3 equals the converted pipeline; versions 1 and 2 unchanged
        agreed = graph_import.import_skill(self.core, "verify_claim", self.store, agree=True)
        self.assertEqual((agreed["status"], agreed["version"]), ("saved", 3))
        self.assertEqual(self.steps_and_connections("verify.single@1", 3), (fixture["nodes"], fixture["edges"]))
        self.assertEqual(self.steps_and_connections("verify.single@1", 1), (fixture["nodes"], fixture["edges"]))
        self.assertEqual(self.steps_and_connections("verify.single@1", 2), (edited["nodes"], edited["edges"]))


class RefusedImport(ImportCase):
    @mark.req("REQ-WFM-221")
    def test_chat_and_an_unconvertible_pipeline_are_refused(self):
        """TC-WFM-211: chat is refused because it stays on the old runner; a skill bound to verify.number_gate@5 is refused with the converter's
        reason; the store is unchanged.

        Example: chat -> refused, "chat stays on the old runner until G-V4.GRAPHAPI.SWITCH"; number_test -> refused, "... the variable input is not known at this step ...".
        """
        # Given: an empty store; chat; a test skill bound to verify.number_gate@5 in a copy of the skills folder; the converter's reasons for that pipeline
        skills = tempfile.mkdtemp(prefix="import-skills-")
        self.addCleanup(shutil.rmtree, skills, True)
        shutil.copytree(SKILLS, skills, dirs_exist_ok=True)
        with open(os.path.join(skills, "number_test.md"), "w", encoding="utf-8") as f:
            f.write(NUMBER_SKILL)
        pipeline = Library(LIBRARY).resolve("verify.number_gate@5", "pipeline")
        refused = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")},
                                         skill_converter._latest_nodes(os.path.join(LIBRARY, "nodes")), 300)["refused"]
        self.assertEqual([r["reason"] for r in refused], ["the variable input is not known at this step"])
        self.assertIn("chat", graph_import.UI_SKILLS)
        # When: each is imported
        chat = graph_import.import_skill(self.core, "chat", self.store)
        number = graph_import.import_skill(make_core(self, skills), "number_test", self.store)
        # Then: chat names the goal it waits for
        self.assertEqual((chat["status"], chat["reason"]), ("refused", "chat stays on the old runner until G-V4.GRAPHAPI.SWITCH"))
        # And: the test skill is refused with the converter's reason, and the store is unchanged
        self.assertEqual(number["status"], "refused")
        for reason in refused:
            self.assertIn(reason["reason"], number["reason"])     # the refusal's free text: only the converter's words are fixed (TR-MIGRATION-001)
        self.assertEqual(entries(self.backend), {})


if __name__ == "__main__":
    unittest.main()
