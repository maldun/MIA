"""
Acceptance tests of the run with the live store (group SW of G-V4.GRAPHSTORE.MIGRATION): TC-RUN-061 to TC-RUN-065 (REQ-RUN-061 to 065;
TD-96, TD-97, TD-99); TC-RUN-063 (driver error) of amendment A-244 (D-578, Verify finding V-3); TC-RUN-063 (library error) of amendment A-245
(D-580, re-verify finding R-1: only errors of the store count as store_error, an error of the library's lookup still raises; green on the code it
was drafted against, shown able to fail by its planted defect in fix-round/defects-a245.json, TR-MIGRATION-009).

Runs use RUN's Core on the scripted replies of REQ-WFM-058 with a recording model and recording tools, so "0 model calls" is counted, never assumed
(TR-MIGRATION-007). The stored verify_claim graph is the fixture verify.single@1, unchanged against 45260553, which TC-WFM-209 shows the import
gives (TR-MIGRATION-003). TC-RUN-065 takes the graph store from graph_model.live_store, the one function web_app.py must call for its Core, and
inspects web_app.py for that call (TR-MIGRATION-008). Every store is a new files store (TR-MIGRATION-011). Red until the runner task.
RUN's pin of the old behaviour of TD-99 (tests/test_core_stored_graph.py, a storage error raised) is replaced by the implementing task.

Run with: python tests/acceptance/test_migration_run.py
"""
import ast
import json
import os
import shutil
import sys
import tempfile
import unittest
from mia_kokoro.library_constants import DEFAULT_LIBRARY_DIR   # the core's own files (D-1060, A-390)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                                      # noqa: E402
from call_recording import Recording, RecordingModel, ScriptedModel           # noqa: E402
from run_store import INPUTS, LIBRARY, SKILLS, ThrowAwayStore, run_record, scripted_tools, stored_run   # noqa: E402
import migration_stores as ms                                                 # noqa: E402
import graph_model                                                            # noqa: E402
from graph_model import GraphModel                                            # noqa: E402
from library import Library                                                   # noqa: E402
from storage import StorageError                                              # noqa: E402
from storage_files import FileBackend                                         # noqa: E402

GRAPH = "verify.single@1"
ANSWER_STEP = "var.verdict"          # the data step that holds verify.single's result (pipeline_graph.convert(...)["result"])


def temporary(test, prefix):
    path = tempfile.mkdtemp(prefix=prefix)
    test.addCleanup(shutil.rmtree, path, True)
    ms.assert_throw_away(test, path)
    return path


def store_with(test, *graphs):
    store = ThrowAwayStore()
    test.addCleanup(store.close)
    ms.assert_throw_away(test, store.folder)
    for graph in graphs:
        store.save(graph)
    return store


def run_on(test, store, skill="verify_claim", inputs=None, library=LIBRARY, **kwargs):
    """Core with `graph_store=` the store, on the scripted replies; returns (result, recording, core)"""
    from core import Core
    rec = Recording()
    core = Core(SKILLS, Library(library), temporary(test, "run-log-"), model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec), graph_store=store)
    return core.run(skill, inputs or INPUTS.get(skill), started_by="command", **kwargs), rec, core


def library_copy(test, change):
    """a copy of library/ whose pipeline verify.single@1 is changed by `change(pipeline)`; the graph ID stays verify.single@1"""
    folder = temporary(test, "library-")
    shutil.copytree(DEFAULT_LIBRARY_DIR, folder, dirs_exist_ok=True)
    shutil.copytree(LIBRARY, folder, dirs_exist_ok=True)
    path = os.path.join(folder, "pipelines", "verify.single", "1.json")
    with open(path, encoding="utf-8") as f:
        pipeline = json.load(f)
    change(pipeline)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(pipeline, f, indent=1)
    return folder


def core_store_call(source):
    """(the function whose result web_app.py gives its Core as graph_store= (directly, or as graphs= of make_services), or None; the other assignments of core.graph_store)"""
    tree = ast.parse(source)
    calls = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    calls[target.id] = node.value
    name = lambda call: getattr(call.func, "attr", getattr(call.func, "id", None))      # noqa: E731
    found = None
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and name(node) in ("Core", "make_services"):      # the app builds its Core through the set-up's make_services (A-358, G-V4.KOKORO T-05)
            for keyword in node.keywords:
                if keyword.arg in ("graph_store", "graphs"):
                    value = calls.get(keyword.value.id) if isinstance(keyword.value, ast.Name) else keyword.value
                    found = name(value) if isinstance(value, ast.Call) else None
    others = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assign)
              for t in node.targets if isinstance(t, ast.Attribute) and t.attr == "graph_store"]
    return found, others


class TheAppsStore(unittest.TestCase):
    @mark.req("REQ-RUN-065")
    def test_the_app_runs_a_skill_from_its_stored_graph(self):
        """TC-RUN-065: with the store of graph_model.live_store on a throw-away files store holding the imported verify_claim graph, verify_claim runs
        from it; web_app.py gives its Core the graph store through that function only.

        Example: run record graph "verify.single@1", graph_version 1; web_app.py: Core(..., graph_store=live_store(...)).
        """
        # Given: a throw-away files store holding the imported verify_claim graph (the fixture, as TC-WFM-209 imports it)
        backend = FileBackend(temporary(self, "live-"))
        ms.stored(backend, ms.fixture_at_commit(GRAPH), "import")
        # When: the store is obtained as the app obtains it and verify_claim runs on the scripted replies
        store = graph_model.live_store(backend)
        self.assertIsInstance(store, GraphModel)
        result, _, core = run_on(self, store)
        # Then: it ran from the stored graph, named with its version in the run record
        record = run_record(core, result)
        self.assertEqual((result.status, record.get("graph"), record.get("graph_version")), ("done", GRAPH, 1))
        # And: web_app.py builds its Core's graph store through live_store and sets it nowhere else
        with open(os.path.join(REPO, "web_app.py"), encoding="utf-8") as f:
            self.assertEqual(core_store_call(f.read()), ("live_store", []))


class WhyNoStoredGraph(unittest.TestCase):
    @mark.req("REQ-RUN-061")
    def test_a_run_without_a_stored_graph_says_so(self):
        """TC-RUN-061: chat on an empty store records graph_unused {reason: none_stored} and no graph; a variant run of verify_claim records
        {reason: variant}; verify_claim from its stored graph has no graph_unused.

        Example: chat -> {"graph_unused": {"reason": "none_stored"}}; verify_claim with verify.jury@1 -> {"reason": "variant"}.
        """
        # Given: an empty store, and a store holding verify_claim's graph
        empty = store_with(self)
        full = store_with(self, ms.fixture_at_commit(GRAPH))
        # When: chat runs, a variant of verify_claim runs, and verify_claim runs from its stored graph
        chat, _, chat_core = run_on(self, empty, "chat", {"text": "hi"}, functions={"converse": lambda text: "answer to " + text})
        variant, _, variant_core = run_on(self, full, pipeline="verify.jury@1")
        own, _, own_core = run_on(self, full)
        # Then: chat says none was stored and has no graph; the variant says it was a variant
        record = run_record(chat_core, chat)
        self.assertEqual((chat.status, record.get("graph_unused"), "graph" in record), ("done", {"reason": "none_stored"}, False))
        self.assertEqual(run_record(variant_core, variant).get("graph_unused"), {"reason": "variant"})
        # And: the run from the stored graph has no graph_unused
        record = run_record(own_core, own)
        self.assertEqual((record.get("graph"), "graph_unused" in record), (GRAPH, False))

    @mark.req("REQ-RUN-062")
    def test_a_stored_graph_with_an_ask_step_run_with_ask_is_named(self):
        """TC-RUN-062 (a): verify_claim with a stored graph, whose pipeline (a test library copy) asks the user first, run with `ask`: graph_unused
        names ask_user, the graph and the version, and the run ends as on the path without a stored graph.

        Example: {"reason": "ask_user", "graph": "verify.single@1", "version": 1}; status and answer equal to the run on an empty store.
        """
        # Given: a library copy whose verify.single@1 starts with an ask_user step; the stored graph; an `ask` that answers yes
        library = library_copy(self, lambda p: p["nodes"].insert(0, {"id": "confirm", "kind": "ask_user", "question": "Go on?", "output": "go"}))
        ask = lambda request: "yes"     # noqa: E731
        # When: verify_claim runs with ask, against the store and against an empty store
        result, _, core = run_on(self, store_with(self, ms.fixture_at_commit(GRAPH)), library=library, ask=ask)
        without, _, _ = run_on(self, store_with(self), library=library, ask=ask)
        # Then: the record names why the stored graph was not used
        self.assertEqual(run_record(core, result).get("graph_unused"), {"reason": "ask_user", "graph": GRAPH, "version": 1})
        # And: it ended as the run without a stored graph
        self.assertEqual((result.status, result.answer), (without.status, without.answer))

    @mark.req("REQ-RUN-062")
    def test_a_stored_graph_whose_pipeline_no_longer_converts_is_named(self):
        """TC-RUN-062 (b): verify_claim with a stored graph whose pipeline no longer converts in a test library copy (a code step inside a branch
        that never runs): graph_unused names not_convertible, the graph and the version, and the run ends as on the path without a stored graph.

        Example: {"reason": "not_convertible", "graph": "verify.single@1", "version": 1}; status and answer equal to the run on an empty store.
        """
        # Given: a library copy whose verify.single@1 has a code step inside a branch that is never taken (the converter places no code step)
        never = {"id": "never", "kind": "branch", "if": {"ref": "input.claim", "op": "empty"},
                 "then": [{"id": "never_count", "kind": "code", "function": "tally", "output": "unused"}], "else": []}
        library = library_copy(self, lambda p: p["nodes"].insert(0, never))
        # When: verify_claim runs against the store with its graph and against an empty store
        result, _, core = run_on(self, store_with(self, ms.fixture_at_commit(GRAPH)), library=library)
        without, _, _ = run_on(self, store_with(self), library=library)
        # Then: the record names why the stored graph was not used
        self.assertEqual(run_record(core, result).get("graph_unused"), {"reason": "not_convertible", "graph": GRAPH, "version": 1})
        # And: it ended as the run without a stored graph
        self.assertEqual((result.status, result.answer), (without.status, without.answer))


class UnavailableStore(ThrowAwayStore):
    """a store whose lookup of a graph's versions fails with a storage error other than not_found"""

    def graph_versions(self, graph_id):
        raise StorageError("unavailable")


class DisconnectedStore(ThrowAwayStore):
    """a store whose lookup of a graph's versions fails as a database driver does when the connection is lost: not a StorageError"""

    def graph_versions(self, graph_id):
        raise ConnectionError("connection refused")


class StoreErrors(unittest.TestCase):
    @mark.req("REQ-RUN-063")
    def test_a_store_error_does_not_stop_the_skill(self):
        """TC-RUN-063: when the lookup raises StorageError("unavailable"), verify_claim still ends done with the answer of the path without a stored
        graph, and its record says store_error with the code.

        Example: status "done"; graph_unused {"reason": "store_error", "detail": "unavailable"}.
        """
        # Given: a store holding verify_claim's graph whose version lookup is unavailable; the answer of the run on an empty store
        store = UnavailableStore()
        self.addCleanup(store.close)
        store.save(ms.fixture_at_commit(GRAPH))
        without, _, _ = run_on(self, store_with(self))
        # When: verify_claim runs
        try:
            result, _, core = run_on(self, store)
        except StorageError as error:
            self.fail("the run raised the store error instead of running on: %r" % (error,))
        # Then: done with the answer of the path without a stored graph
        self.assertEqual((result.status, result.answer), ("done", without.answer))
        # And: the record names the store error
        self.assertEqual(run_record(core, result).get("graph_unused"), {"reason": "store_error", "detail": "unavailable"})

    @mark.req("REQ-RUN-063")
    def test_a_driver_error_of_the_store_does_not_stop_the_skill(self):
        """TC-RUN-063 (driver error) (A-244, V-3): when the lookup fails with an error that is not a StorageError (a lost connection, as the
        database driver raises it), verify_claim still ends done with the answer of the path without a stored graph, recorded as `unavailable`.

        Example: status "done"; graph_unused {"reason": "store_error", "detail": "unavailable"}.
        """
        # Given: a store holding verify_claim's graph whose version lookup loses its connection; the answer of the run on an empty store
        store = DisconnectedStore()
        self.addCleanup(store.close)
        store.save(ms.fixture_at_commit(GRAPH))
        without, _, _ = run_on(self, store_with(self))
        # When: verify_claim runs
        try:
            result, _, core = run_on(self, store)
        except ConnectionError as error:
            self.fail("the run raised the driver error instead of running on: %r" % (error,))
        # Then: done with the answer of the path without a stored graph
        self.assertEqual((result.status, result.answer), ("done", without.answer))
        # And: the record names the store error as unavailable
        self.assertEqual(run_record(core, result).get("graph_unused"), {"reason": "store_error", "detail": "unavailable"})

    @mark.req("REQ-RUN-063")
    def test_an_error_of_the_library_lookup_is_not_taken_for_a_store_error(self):
        """TC-RUN-063 (library error) (A-245, R-1): when the library's lookup of the skill's pipeline fails while the stored graph is looked up
        (the store itself is sound), the run raises that error; it is not recorded as `store_error`, because only errors of the store are.

        Example: core.run raises LibraryIndexBroken("library index broken"); no run record says graph_unused store_error.
        """
        # Given: a sound store holding verify_claim's graph, and a library that breaks after the run's own pipeline lookup (Core.graph)
        from core import Core
        store = store_with(self, ms.fixture_at_commit(GRAPH))
        library = BreakingLibrary(LIBRARY)
        rec = Recording()
        core = Core(SKILLS, library, temporary(self, "run-log-"), model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec), graph_store=store)
        own_graph = core.graph

        def graph_then_break(skill):
            found = own_graph(skill)
            library.broken = True
            return found
        core.graph = graph_then_break
        # When: verify_claim runs
        with self.assertRaises(LibraryIndexBroken) as raised:
            result = core.run("verify_claim", INPUTS.get("verify_claim"), started_by="command")
            self.fail("the run ended %r instead of raising the library's error; graph_unused %r"
                      % (result.status, run_record(core, result).get("graph_unused")))
        # Then: the library's own error, raised by the stored-graph lookup after the run's pipeline lookup
        self.assertEqual((str(raised.exception), library.broken, library.calls_after_break >= 1), ("library index broken", True, True))
        # And: no model or tool call was made
        self.assertEqual((rec.model_calls(), rec.tool_calls()), ([], []))


class LibraryIndexBroken(Exception):
    """an error of the library's lookup that is neither a LibraryError nor a StorageError (a broken index)"""


class BreakingLibrary(Library):
    """the shipped library whose `resolve` raises LibraryIndexBroken once `broken` is set"""

    def __init__(self, folder):
        self.broken, self.calls_after_break = False, 0          # set first: Library.__init__ resolves entries itself
        super().__init__(folder)

    def resolve(self, ref, entry_type="pipeline", allow_draft=False):
        if self.broken:
            self.calls_after_break += 1
            raise LibraryIndexBroken("library index broken")
        return super().resolve(ref, entry_type, allow_draft)


class MissingAnswerStep(unittest.TestCase):
    @mark.req("REQ-RUN-064")
    def test_a_stored_graph_without_its_answer_step_is_refused(self):
        """TC-RUN-064: verify_claim's stored graph saved again without var.verdict (version 2) ends the run refused, naming the step, the graph and
        version 2, before any model or tool call.

        Example: status "refused"; error mentions "var.verdict", "verify.single@1" and "version 2"; 0 model calls, 0 tool calls.
        """
        # Given: the stored verify_claim graph, then the same graph without its answer step as version 2; a model and tools that count their calls
        fixture = ms.fixture_at_commit(GRAPH)
        self.assertIn(ANSWER_STEP, [n["id"] for n in fixture["nodes"]])
        without = dict(fixture, nodes=[n for n in fixture["nodes"] if n["id"] != ANSWER_STEP],
                       edges=[e for e in fixture["edges"] if ANSWER_STEP not in (e["from"], e["to"])])
        store = store_with(self, fixture)
        self.assertEqual(store.save(without), 2)
        # When: verify_claim runs
        result, rec, _ = stored_run("verify_claim", store, temporary(self, "run-log-"))
        # Then: refused, naming the step, the graph and the version
        self.assertEqual(result.status, "refused")
        for part in (ANSWER_STEP, GRAPH, "version 2"):
            self.assertIn(part, result.error or "")
        # And: the model and the tools were called 0 times
        self.assertEqual((len(rec.model_calls()), len(rec.tool_calls())), (0, 0))


if __name__ == "__main__":
    unittest.main()
