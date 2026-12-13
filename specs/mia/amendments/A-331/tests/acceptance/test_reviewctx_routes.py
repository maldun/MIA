"""
Acceptance tests of G-V4.REVIEWCTX (specs/mia/goals/G-V4.REVIEWCTX/test-spec.md): TC-RCX-003 to TC-RCX-014 (REQ-RCX-006 to REQ-RCX-034, without the editor checks
of test_reviewctx_editor.py). Every check runs the real `skills/` and `library/` of the checkout through `Core`, on a fake graph store and a scripted model
(TR-RCX-001 to TR-RCX-003), so each is red until the new versions of the skills, pipelines and nodes exist. The comparisons are exact (TR-RCX-007).
The files "before" are read from the commit BASE of goal/v4 (reviewctx_fixtures.BASE).
Run with: python tests/acceptance/test_reviewctx_routes.py
"""
import json
import os
import shutil
import subprocess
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

from markers import mark                                        # noqa: E402
import context_builder as cb                                    # noqa: E402
import reviewctx_fixtures as fx                                 # noqa: E402

REVIEW_SKILLS = ["review_abstract", "review_full", "review_section", "review_keywords"]
CHANGED = REVIEW_SKILLS + ["research"]


def run(name, question=None, store=None, pipeline=None, core=None, model=None):
    """(result, model, store, core) of one run of the skill on the checkout's files, a store of the shared fixture unless given"""
    store = store or fx.fixture_store()
    model = model or (fx.ResearchModel() if name == "research" else fx.Model())
    core = core or fx.make_core(store, model)
    return fx.run_consumer(core, name, question, pipeline), model, store, core


def prompt_of(name, model):
    """the prompt that holds the graphs: the single prompt of a review skill, the planning prompt of research"""
    if name == "research":
        return model.prompts[model.kinds.index("plan")]
    return model.prompts[-1]


def new_pipeline(name):
    header = fx.skill_header(fx.own_file("skills/%s.md" % name))
    return json.loads(fx.own_file(fx.pipeline_path(*fx.pipeline_ref(header))))


class RegistryChoosesTheField(unittest.TestCase):
    """TC-RCX-003"""

    @mark.req("REQ-RCX-006", "REQ-RCX-008")
    def test_each_question_reads_the_review_the_registry_and_its_field(self):
        """TC-RCX-003: review_full reads ctx.review, ctx.fields and then the graph of the field whose keywords the question shares.
        Example: "Does gradient descent converge on convex functions?" -> reads ctx.review, ctx.fields, ctx.optimisation; the prompt holds OPTFACT-1 and no other field's fact."""
        for field, question in fx.QUESTION_OF.items():
            with self.subTest(field=field):
                # Given the shared fixture and review_full
                # When it runs with the question of the field
                result, model, store, core = run("review_full", question)
                # Then it is done, the reads are the review, the registry and the field graph, in this order
                self.assertEqual((result.status, result.error), ("done", None))
                self.assertEqual(fx.read_graphs(fx.last_record(core)), ["ctx.review", "ctx.fields", "ctx." + field])
                self.assertEqual(store.reads, ["ctx.review", "ctx.fields", "ctx." + field])
                # And the prompt holds the review's text and this field's text, no other field's and nothing of the registry
                prompt = model.prompts[-1]
                self.assertIn("REVIEWRULE-1", fx.paragraph(prompt, fx.H_REVIEW))
                wanted = dict((name, mark_) for name, _, _, mark_ in fx.FIELDS)[field]
                self.assertIn(wanted, fx.paragraph(prompt, fx.H_FIELD))
                self.assertEqual([m for m in fx.MARKERS if m in prompt], [wanted])
                self.assertNotIn("Lagrange", prompt)

    @mark.req("REQ-RCX-009")
    def test_a_question_without_a_field_reads_ctx_none(self):
        """TC-RCX-003: a question that shares no word with a field reads ctx.none as the field graph and gets no field text.
        Example: "Poetry of the Renaissance" -> reads ctx.review, ctx.fields, ctx.none; the field paragraph is empty."""
        # Given the shared fixture
        # When review_full runs with the question that matches no field
        result, model, store, core = run("review_full", fx.Q_NONE)
        # Then the third read is ctx.none and no field fact is in the prompt
        self.assertEqual(result.status, "done")
        self.assertEqual(fx.read_graphs(fx.last_record(core)), ["ctx.review", "ctx.fields", "ctx.none"])
        self.assertEqual(fx.paragraph(model.prompts[-1], fx.H_FIELD), "")
        self.assertEqual([m for m in fx.MARKERS if m in model.prompts[-1]], [])

    @mark.req("REQ-RCX-007", "REQ-RCX-008")
    def test_a_question_that_matches_two_fields_equally_takes_the_earlier_item(self):
        """TC-RCX-003: with one word of `optimisation` and one of `signals` the registry's earlier item wins.
        Example: "gradient spectrum" -> reads ctx.optimisation."""
        # Given the shared fixture, where `optimisation` comes before `signals`
        # When review_full runs with a question that has one keyword of each
        result, model, store, core = run("review_full", fx.Q_TIE)
        # Then the field graph is the earlier item's
        self.assertEqual(fx.read_graphs(fx.last_record(core)), ["ctx.review", "ctx.fields", "ctx.optimisation"])


class NoUsableRegistry(unittest.TestCase):
    """TC-RCX-004"""

    def cases(self):
        proposed = fx.field_item("p1", "optimisation", "gradient convex", "ctx.optimisation")
        proposed["data"]["proposed"] = {"run": "b1", "document": "doc.md", "sha256": "0" * 64, "passages": ["x"], "original": {"kind": "field", "name": "optimisation"}}
        return [("no item", fx.fixture_store(registry_nodes=[])), ("only a proposed item", fx.fixture_store(registry_nodes=[proposed])),
                ("the read raises", fx.fixture_store(raising=("ctx.fields",)))]

    @mark.req("REQ-RCX-010", "REQ-RCX-034")
    def test_the_run_goes_on_with_an_empty_field_paragraph(self):
        """TC-RCX-004: without a usable registry the run is done, the review paragraph is filled and the field paragraph is empty.
        Example: ctx.fields without an item -> done, REVIEWRULE-1 in the prompt, no field fact, one model call."""
        for label, store in self.cases():
            with self.subTest(case=label):
                # Given review_full and a store whose registry is unusable in one of three ways
                # When it runs with Q-opt
                result, model, store, core = run("review_full", fx.Q_OPT, store=store)
                # Then it is done after one model call, the review paragraph is filled and the field paragraph is empty
                self.assertEqual((result.status, result.error), ("done", None))
                self.assertEqual(len(model.prompts), 1)
                self.assertIn("REVIEWRULE-1", fx.paragraph(model.prompts[-1], fx.H_REVIEW))
                self.assertEqual(fx.paragraph(model.prompts[-1], fx.H_FIELD), "")
                self.assertNotIn("ctx.optimisation", store.reads)


class UnreadableGraph(unittest.TestCase):
    """TC-RCX-005"""

    @mark.req("REQ-RCX-011")
    def test_a_graph_that_cannot_be_read_gives_an_empty_paragraph(self):
        """TC-RCX-005: a missing or failing graph empties its paragraph only; the run is done.
        Example: ctx.review raises -> done, the review paragraph is empty, OPTFACT-1 is in the field paragraph."""
        cases = [("field graph missing", fx.fixture_store(without=("ctx.optimisation",)), True, False),
                 ("field graph raises", fx.fixture_store(raising=("ctx.optimisation",)), True, False),
                 ("review graph raises", fx.fixture_store(raising=("ctx.review",)), False, True)]
        for label, store, review_filled, field_filled in cases:
            with self.subTest(case=label):
                # Given review_full with Q-opt and a store where one graph cannot be read
                # When it runs
                result, model, store, core = run("review_full", fx.Q_OPT, store=store)
                # Then it is done; the paragraph of the failing graph is empty and the other is filled
                self.assertEqual((result.status, result.error), ("done", None))
                review, field = fx.paragraph(model.prompts[-1], fx.H_REVIEW), fx.paragraph(model.prompts[-1], fx.H_FIELD)
                self.assertEqual((review != "", field != ""), (review_filled, field_filled))
                self.assertEqual("REVIEWRULE-1" in review, review_filled)
                self.assertEqual("OPTFACT-1" in field, field_filled)


class WhatReachesThePrompt(unittest.TestCase):
    """TC-RCX-006"""

    @mark.req("REQ-RCX-014", "REQ-RCX-015")
    def test_headings_and_confirmed_text_only(self):
        """TC-RCX-006: both headings stand once before the question; the text under them is the confirmed items, as plain data.
        Example: Q-alg -> ALGFACT-1 and ALGINSTR-1 in the field paragraph, ALGPROPOSED-1 and REVIEWPROPOSED-1 nowhere."""
        # Given the shared fixture and review_full
        # When it runs with Q-alg
        result, model, store, core = run("review_full", fx.Q_ALG)
        prompt = model.prompts[-1]
        # Then each heading is there once, before the research question
        self.assertEqual((prompt.count(fx.H_REVIEW), prompt.count(fx.H_FIELD)), (1, 1))
        self.assertLess(max(prompt.index(fx.H_REVIEW), prompt.index(fx.H_FIELD)), prompt.index(fx.Q_ALG))
        # And the field paragraph holds the confirmed items, the instruction-like one too, and no proposed item is anywhere
        field = fx.paragraph(prompt, fx.H_FIELD)
        self.assertIn("ALGFACT-1", field)
        self.assertIn("ALGINSTR-1", field)
        self.assertEqual([m for m in fx.PROPOSED_MARKERS if m in prompt], [])

    @mark.req("REQ-RCX-017")
    def test_the_budget_of_the_header_cuts_the_text(self):
        """TC-RCX-006: with a budget of 0 the heading stands over an empty text; with the size of one item exactly one item is there.
        Example: ctx.algebra with budget 0 -> empty field paragraph; with the tokens of ALGFACT-1 -> one line."""
        first = fx.fixture_graphs()["ctx.algebra"][0]["nodes"][0]["data"]
        one_item = -(-len(cb._item_text(first)) // 4)
        for budget, lines in ((0, 0), (one_item, 1), (800, 2)):
            with self.subTest(budget=budget):
                # Given a store whose field graph has this budget in its header
                store = fx.fixture_store()
                store.set_budget("ctx.algebra", budget)
                # When review_full runs with Q-alg
                result, model, store, core = run("review_full", fx.Q_ALG, store=store)
                # Then the field paragraph has that many items, and the tokens of the read stay within the budget
                field = fx.paragraph(model.prompts[-1], fx.H_FIELD)
                self.assertEqual(len(field.split("\n")) if field else 0, lines)
                tokens = fx.read_events(fx.last_record(core))[2][3]
                self.assertLessEqual(tokens, budget)

    @mark.req("REQ-RCX-017")
    def test_the_budget_of_the_descriptor_cuts_a_long_graph(self):
        """TC-RCX-006: a graph far longer than the budget of its descriptor gives at most that budget, in every changed pipeline.
        Example: ctx.review, ctx.fields and ctx.algebra with 80 more items each -> the tokens of each read are at most the budget in the pipeline file."""
        for name in CHANGED:
            with self.subTest(skill=name):
                # Given a store whose three graphs hold 80 items of about 100 characters (2,000 tokens) and a header budget of 5,000
                store = fx.fixture_store(big={"ctx.review": 80, "ctx.fields": 80, "ctx.algebra": 80})
                nodes = fx.read_nodes(new_pipeline(name))
                # When the skill runs with Q-alg
                result, model, store, core = run(name, fx.Q_ALG, store=store)
                # Then each read gave at most the budget its descriptor names, and fewer items than the graph has
                self.assertEqual(len(nodes), 3)
                budgets = [n["wire"]["descriptor"]["budget"] for n in nodes]
                self.assertTrue(all(isinstance(b, int) and b > 0 for b in budgets), budgets)
                events = fx.read_events(fx.last_record(core))
                self.assertEqual(len(events), 3)
                for (graph, version, items, tokens), budget in zip(events, budgets):
                    self.assertLessEqual(tokens, budget, graph)
                    self.assertLess(items, 80, graph)

    @mark.req("REQ-RCX-012")
    def test_a_graph_is_read_only_by_the_read_stage_with_a_descriptor(self):
        """TC-RCX-006: no node of a changed pipeline names a graph except a read node, and each read node has a graph and a token budget in its descriptor.
        Example: review.full's new version has three nodes with `code.read_context@1`, each with {"graph": ..., "budget": n}."""
        for name in CHANGED:
            with self.subTest(skill=name):
                # Given the pipeline the skill file names now
                pipeline = new_pipeline(name)
                # When its nodes are listed
                reads = fx.read_nodes(pipeline)
                # Then the three reads have a descriptor with a graph and a positive budget, and no other node mentions a context graph
                self.assertEqual(len(reads), 3)
                for node in reads:
                    descriptor = node["wire"]["descriptor"]
                    self.assertTrue(isinstance(descriptor.get("graph"), str) and descriptor["graph"], node["id"])
                    self.assertTrue(isinstance(descriptor.get("budget"), int) and descriptor["budget"] > 0, node["id"])
                others = [n["id"] for n in fx.all_nodes(pipeline["nodes"]) if n not in reads and
                          "ctx." in json.dumps({k: v for k, v in n.items() if k not in ("then", "else", "body")})]
                self.assertEqual(others, [])


class SkillFilesAndVersions(unittest.TestCase):
    """TC-RCX-007"""

    @mark.req("REQ-RCX-016", "REQ-RCX-023")
    def test_new_versions_keep_tools_and_safety_and_the_old_files(self):
        """TC-RCX-007: a changed skill has a higher version, a new pipeline that exists, the same tools and safety, and its old files are untouched.
        Example: review_full 2 -> 3 names review.full@3; its `tools` line is unchanged; library/pipelines/review.full/2.json is byte for byte as before."""
        from core import Core
        from library import Library
        from pipeline import validate_pipeline
        core = Core(fx.SKILLS, Library(fx.LIBRARY), tempfile.mkdtemp(prefix="reviewctx-"), model=fx.Model())
        for name in CHANGED:
            with self.subTest(skill=name):
                # Given the skill file now and at BASE
                old = fx.skill_header(fx.base_file("skills/%s.md" % name))
                new = fx.skill_header(fx.own_file("skills/%s.md" % name))
                # When they are compared
                # Then the version is higher and the pipeline is another one, whose file exists
                self.assertGreater(int(new["version"]), int(old["version"]))
                self.assertNotEqual(fx.pipeline_ref(new), fx.pipeline_ref(old))
                self.assertTrue(os.path.exists(os.path.join(fx.REPO, fx.pipeline_path(*fx.pipeline_ref(new)))))
                # And tools and maximum safety are those of the old file
                self.assertEqual((new.get("tools"), new.get("max_safety")), (old.get("tools"), old.get("max_safety")))
                # And the old pipeline and every node it used are in the library, byte for byte as before
                old_path = fx.pipeline_path(*fx.pipeline_ref(old))
                self.assertEqual(fx.own_file(old_path), fx.base_file(old_path))
                for node in fx.all_nodes(json.loads(fx.base_file(old_path))["nodes"]):
                    if node.get("use"):
                        ident, _, version = node["use"].partition("@")
                        path = "library/nodes/%s/%s.json" % (ident, version)
                        self.assertEqual(fx.own_file(path), fx.base_file(path), path)
                # And the library finds no problem in the skill
                skill = core.skills.get(name)
                self.assertEqual(validate_pipeline(core.graph(skill)[0], tools={**core.runner.tools, **fx.research_tools()}, functions=core.runner.functions, skill=skill), [])


class FourReviewSkills(unittest.TestCase):
    """TC-RCX-008"""

    @mark.req("REQ-RCX-018", "REQ-RCX-019", "REQ-RCX-020", "REQ-RCX-021")
    def test_each_review_skill_reads_the_review_and_its_field_before_its_step(self):
        """TC-RCX-008: each of the four review skills reads ctx.review, ctx.fields and the field graph, and puts the texts under the two headings.
        Example: review_abstract with Q-opt -> reads ctx.review, ctx.fields, ctx.optimisation; the title and the abstract are in the prompt unchanged."""
        for name in REVIEW_SKILLS:
            with self.subTest(skill=name):
                # Given the shared fixture and the skill with the inputs of its pipeline
                # When it runs once with Q-opt
                result, model, store, core = run(name, fx.Q_OPT)
                # Then the reads are the review, the registry and the optimisation graph, and the prompt holds both texts
                self.assertEqual((result.status, result.error), ("done", None))
                self.assertEqual(fx.read_graphs(fx.last_record(core)), ["ctx.review", "ctx.fields", "ctx.optimisation"])
                prompt = model.prompts[-1]
                self.assertIn("REVIEWRULE-1", fx.paragraph(prompt, fx.H_REVIEW))
                self.assertIn("OPTFACT-1", fx.paragraph(prompt, fx.H_FIELD))
                # And the other inputs of the skill are in the prompt unchanged
                for text in fx.INPUT_MARKS[name]:
                    self.assertIn(text, prompt)


class ResearchPlanningStep(unittest.TestCase):
    """TC-RCX-009"""

    @mark.req("REQ-RCX-022", "REQ-RCX-032")
    def test_only_the_planning_step_gets_the_graphs(self):
        """TC-RCX-009: the plan prompt of research.escalate holds the review's and the field's text; the prompts of the answering and calculating steps hold none.
        Example: Q-opt, first try finds nothing -> plan prompt has REVIEWRULE-1 and OPTFACT-1; answer, requery, calc and compose prompts have neither heading."""
        # Given the research skill on its escalate pipeline, scripted tools and a model that finds no answer, so that the pipeline escalates
        # When it runs with Q-opt
        result, model, store, core = run("research", fx.Q_OPT)
        # Then every step of the pipeline ran, among them the planning step
        self.assertEqual((result.status, result.error), ("done", None))
        self.assertTrue({"answer", "plan", "requery", "calc", "compose"} <= set(model.kinds), model.kinds)
        # And the plan prompt holds the review's text and the field's text under their headings
        plan = prompt_of("research", model)
        self.assertIn("REVIEWRULE-1", fx.paragraph(plan, fx.H_REVIEW))
        self.assertIn("OPTFACT-1", fx.paragraph(plan, fx.H_FIELD))
        # And no other prompt holds a heading or a graph text
        for kind, prompt in zip(model.kinds, model.prompts):
            if kind != "plan":
                for text in (fx.H_REVIEW, fx.H_FIELD, "REVIEWRULE-1", "OPTFACT-1"):
                    self.assertNotIn(text, prompt, kind)

    @mark.req("REQ-RCX-022")
    def test_the_other_research_pipelines_are_unchanged(self):
        """TC-RCX-009: the pipelines research.baseline, research.decompose and research.typed are byte for byte as at BASE.
        Example: library/pipelines/research.decompose/1.json equals its version at BASE."""
        for name in ("research.baseline", "research.decompose", "research.typed"):
            with self.subTest(pipeline=name):
                # Given the files of the pipeline at BASE
                paths = fx.base_files("library/pipelines/" + name)
                # When they are compared with the checkout
                # Then each is there and equal
                self.assertTrue(paths)
                for path in paths:
                    self.assertEqual(fx.own_file(path), fx.base_file(path), path)


class TheRecord(unittest.TestCase):
    """TC-RCX-010"""

    @mark.req("REQ-RCX-024")
    def test_the_done_event_of_a_read_names_graph_and_version(self):
        """TC-RCX-010: the record of each changed skill names the three graphs and their versions in the first 200 characters of the read steps' outputs.
        Example: review_full, Q-opt -> (ctx.review, 1), (ctx.fields, 1), (ctx.optimisation, 1); Q-none -> the third is (ctx.none, 1)."""
        for name in CHANGED:
            for question, third in ((fx.Q_OPT, "ctx.optimisation"), (fx.Q_NONE, "ctx.none")):
                with self.subTest(skill=name, question=question):
                    # Given the shared fixture
                    # When the skill runs and its record is read
                    result, model, store, core = run(name, question)
                    events = fx.read_events(fx.last_record(core))
                    # Then the record has three reads, each naming a graph and version 1
                    self.assertEqual(len(events), 3)
                    self.assertTrue(all(events), events)
                    self.assertEqual([(g, v) for g, v, _, _ in events], [("ctx.review", 1), ("ctx.fields", 1), (third, 1)])

    @mark.req("REQ-RCX-025")
    def test_a_skill_that_was_not_changed_has_no_read(self):
        """TC-RCX-010: review_summary, which the subgoal does not change, has no read step and reads no graph.
        Example: review_summary with Q-opt -> no code.read_context event in its record, no ctx.* read in the store."""
        # Given the shared fixture and review_summary
        # When it runs
        result, model, store, core = run("review_summary", fx.Q_OPT)
        # Then it is done, its record has no read step and the store saw no read of a context graph
        self.assertEqual((result.status, result.error), ("done", None))
        self.assertEqual(fx.read_events(fx.last_record(core)), [])
        self.assertEqual(store.reads, [])


class TheLimits(unittest.TestCase):
    """TC-RCX-011"""

    @mark.req("REQ-RCX-026", "REQ-RCX-027")
    def test_steps_rise_by_the_reads_and_seconds_stay(self):
        """TC-RCX-011: each changed skill allows its old steps plus the three reads, the same seconds, and its longest route ends done.
        Example: review_full budget steps 1 -> 4, seconds 30 -> 30; the run with Q-opt is done."""
        for name in CHANGED:
            with self.subTest(skill=name):
                # Given the skill file at BASE and now
                old = fx.skill_header(fx.base_file("skills/%s.md" % name))
                new = fx.skill_header(fx.own_file("skills/%s.md" % name))
                # When the limits are compared
                # Then the steps are the old ones plus one per read of the new pipeline, and the seconds are the old ones
                self.assertEqual(fx.steps_limit(new), fx.steps_limit(old) + len(fx.read_nodes(new_pipeline(name))))
                self.assertEqual(fx.seconds_limit(new), fx.seconds_limit(old))
                # And the longest route (all three reads) runs to its end within them
                result, model, store, core = run(name, fx.Q_OPT)
                self.assertEqual((result.status, result.error), ("done", None))
                self.assertEqual(len(fx.read_events(fx.last_record(core))), 3)


class WithAndWithout(unittest.TestCase):
    """TC-RCX-012"""

    @mark.req("REQ-RCX-028")
    def test_the_previous_pipeline_can_be_run_and_differs_only_by_the_paragraphs(self):
        """TC-RCX-012: a run on the previous pipeline has no read, and its prompt equals the new one without the two graph paragraphs.
        Example: review_full on review.full@2 -> no read event; the new run's prompt minus the two headings and their lines equals it."""
        for name in REVIEW_SKILLS:
            with self.subTest(skill=name):
                # Given a core on the shared fixture
                store, model = fx.fixture_store(), fx.Model()
                core = fx.make_core(store, model)
                # When the skill runs once on its new pipeline and once on its previous one
                first = fx.run_consumer(core, name, fx.Q_OPT)
                second = fx.run_consumer(core, name, fx.Q_OPT, pipeline=fx.PREVIOUS[name])
                # Then both runs are recorded and done; the first has three reads and the second none
                records = core.run_log.read()
                self.assertEqual((first.status, second.status), ("done", "done"))
                self.assertEqual((len(records), len(fx.read_events(records[-2])), len(fx.read_events(records[-1]))), (2, 3, 0))
                self.assertEqual(store.reads, ["ctx.review", "ctx.fields", "ctx.optimisation"])
                # And the two prompts differ only by the two graph paragraphs
                self.assertEqual(fx.without_graph_paragraphs(model.prompts[0]), fx.without_graph_paragraphs(model.prompts[1]))
                self.assertIn(fx.H_REVIEW, model.prompts[0])
                self.assertNotIn(fx.H_REVIEW, model.prompts[1])

    @mark.req("REQ-RCX-028")
    def test_research_can_run_on_its_previous_pipeline(self):
        """TC-RCX-012: research on research.escalate@1 reads no graph and has no graph text in any prompt.
        Example: research with pipeline=research.escalate@1 -> no read event, no heading in any prompt."""
        # Given a core on the shared fixture
        # When research runs on the pipeline it had before
        result, model, store, core = run("research", fx.Q_OPT, pipeline=fx.PREVIOUS["research"])
        # Then it is done without a read and without a heading
        self.assertEqual((result.status, result.error), ("done", None))
        self.assertEqual((fx.read_events(fx.last_record(core)), store.reads), ([], []))
        self.assertFalse([p for p in model.prompts if fx.H_REVIEW in p or fx.H_FIELD in p])


class NoProgramFile(unittest.TestCase):
    """TC-RCX-013"""

    SCRIPT = os.path.join(fx.REPO, "tools", "check_reviewctx_nocode.sh")

    def script(self, *args):
        return subprocess.run(["bash", self.SCRIPT] + list(args), capture_output=True, text=True, timeout=120)

    @mark.req("REQ-RCX-029")
    def test_the_branch_changes_no_program_file(self):
        """TC-RCX-013: no Python, JavaScript, shell or style file outside tests/, tools/, eval/ and specs/ differs from the merge base with goal/v4.
        Example: the branch with only library data, skill files and specs -> the script exits 0."""
        # Given this branch
        # When the script lists its changes against the merge base
        done = self.script()
        # Then it finds no product file
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    @mark.req("REQ-RCX-029")
    def test_the_script_fails_on_a_changed_product_file(self):
        """TC-RCX-013: on a copy where one Python file of the product is changed the script exits non-zero and names the file.
        Example: library data, a skill file, a test and a tool changed -> exit 0; core.py with one more line -> exit 1 and "core.py" in the output."""
        # Given a small repository of one commit with a product file, library data, a skill file, a test, a tool and a spec file
        work = tempfile.mkdtemp(prefix="reviewctx-copy-")
        self.addCleanup(shutil.rmtree, work, True)
        files = {"core.py": "x = 1\n", "library/pipelines/a/1.json": "{}\n", "skills/a.md": "a\n", "tests/test_a.py": "a = 1\n", "tools/a.sh": "echo a\n",
                 "specs/a/b.py": "b = 1\n", "eval/a.py": "a = 1\n"}
        for path, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(work, path)) or work, exist_ok=True)
            with open(os.path.join(work, path), "w", encoding="utf-8") as fp:
                fp.write(text)
        git = lambda *a: subprocess.run(["git", "-C", work, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a), check=True, capture_output=True)   # noqa: E731
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        # When the script runs after changes of the allowed kinds, then after one more line in core.py
        for path in ("library/pipelines/a/1.json", "skills/a.md", "tests/test_a.py", "tools/a.sh", "specs/a/b.py", "eval/a.py"):
            with open(os.path.join(work, path), "a", encoding="utf-8") as fp:
                fp.write("\n# changed\n")
        before = self.script("--root", work, "--base", "HEAD")
        with open(os.path.join(work, "core.py"), "a", encoding="utf-8") as fp:
            fp.write("\n# changed\n")
        after = self.script("--root", work, "--base", "HEAD")
        # Then it passes on the allowed changes and fails, naming core.py, on the product file
        self.assertEqual(before.returncode, 0, before.stdout + before.stderr)
        self.assertNotEqual(after.returncode, 0)
        self.assertIn("core.py", after.stdout + after.stderr)


class ANewFieldJoinsAsData(unittest.TestCase):
    """TC-RCX-014"""

    @mark.req("REQ-RCX-033")
    def test_a_new_graph_and_one_registry_item_are_enough(self):
        """TC-RCX-014: with ctx.chemistry and one registry item added to the store only, all five consumers read the new graph and no file changes.
        Example: "Which acid suits this titration?" -> CHEMFACT-1 in the prompt of each consumer; the sha256 of every file of library/ and skills/ is as before."""
        # Given the checksums of every file of library/ and skills/
        before = fx.checksums("library", "skills")
        for name in CHANGED:
            with self.subTest(skill=name):
                # When the graph and the item are added to the store only and the consumer runs with the question of the new field
                result, model, store, core = run(name, fx.Q_CHEM, store=fx.fixture_store(with_chemistry=True))
                # Then its prompt holds the new field's fact
                self.assertEqual((result.status, result.error), ("done", None))
                self.assertIn("CHEMFACT-1", fx.paragraph(prompt_of(name, model), fx.H_FIELD))
        # And no file of library/ or skills/ changed
        self.assertEqual(fx.checksums("library", "skills"), before)

    @mark.req("REQ-RCX-033", "REQ-RCX-007")
    def test_a_question_without_a_field_still_ends_on_ctx_none(self):
        """TC-RCX-014: the new item comes after `other`, so a question that matches nothing still reads ctx.none.
        Example: "Poetry of the Renaissance" with ctx.chemistry added -> the third read is ctx.none."""
        # Given the store with the new field
        # When review_full runs with Q-none
        result, model, store, core = run("review_full", fx.Q_NONE, store=fx.fixture_store(with_chemistry=True))
        # Then the third read is ctx.none
        self.assertEqual(fx.read_graphs(fx.last_record(core)), ["ctx.review", "ctx.fields", "ctx.none"])


if __name__ == "__main__":
    unittest.main()
