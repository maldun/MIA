"""
The package behaves as the modules did before the move into mia_kokoro (G-V4.KOKORO.FOLDER, D-964; findings F2 to F5 of its verification report).
F2: a keyword a function does not know is a TypeError. F3: a model that offers chat_with_usage only through __getattr__ is seen. F4: a damaged record
file is refused and kept. F5: a sandboxed script has as many recursion frames as before. F7: a broken passage number raises as before. F12: the text of
the refused export names who ships. F14: what could be given by position can be given by position. No model is called.
Run with: python tests/test_kokoro_parent_behaviour.py
"""
import inspect
import json
import os
import sqlite3
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import checks                                           # noqa: E402
import context_builder                                  # noqa: E402
import graph_edit                                       # noqa: E402
import research                                         # noqa: E402
import skill_converter                                  # noqa: E402
from core import Core                                   # noqa: E402
from events import EventStream                          # noqa: E402
from library import Library                             # noqa: E402
from pipeline import Runner                             # noqa: E402
from run_log import RunLog                              # noqa: E402
from sandbox import BubblewrapSandbox                   # noqa: E402
from skill_store import parse_skill                     # noqa: E402
from storage_files import FileBackend                   # noqa: E402
from toolbox import Toolbox, ToolboxError               # noqa: E402
from workflow_library import WorkflowLibrary            # noqa: E402

SKILL = """---
name: budgeted
version: 1
description: one model step
budget: {steps: 20, seconds: 60}
model: {profile: light}
pipeline: budgeted
---
## prompts
### ask
Say something about {{input.text}}.
"""

GRAPH = {"name": "budgeted", "version": 1, "result": "a",
         "nodes": [{"id": "a", "kind": "model", "prompt": "ask", "output": "a"}]}

SANDBOX = BubblewrapSandbox()
# the recursion depth the runner reached as a plain script (996) less one frame of room
DEPTH = 995

DOC = {"text": "t", "format": "txt"}
MERGED = {"proposals": [], "refused": [], "chunks": 0, "chunks_not_read": 0}


class ForwardedUsage:
    """A model whose chat_with_usage is reached only through __getattr__, as a wrapper forwards it."""

    class _Inner:
        def chat_with_usage(self, messages, schema=None, model=None, profile=None, options=None):
            return "ok", {"tokens_in": 9000, "tokens_out": 1000}

    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        return "ok"

    def __getattr__(self, name):
        return getattr(self._Inner(), name)


class UnknownKeywords(unittest.TestCase):
    def test_an_unknown_keyword_is_a_type_error(self):
        """F2: a misspelled keyword is refused, not dropped.
        Example: Runner(shouldstop=None) -> TypeError."""
        # Given every function whose options are typed with a TypedDict
        folder = tempfile.mkdtemp()
        library = Library(folder, index_path=os.path.join(folder, "library.db"))
        chat = ForwardedUsage().chat
        skill = parse_skill(SKILL, "budgeted.md")
        calls = {
            "Runner": lambda: Runner(bogus=1),
            "Runner.run": lambda: Runner(model=ForwardedUsage()).run(skill, GRAPH, {"text": "t"}, bogus=1),
            "RunLog.start": lambda: RunLog(folder).start("task", bogus=1),
            "Library.add_case": lambda: library.add_case("task", "text", bogus=1),
            "EventStream": lambda: EventStream(bogus=1),
            "EventStream.emit": lambda: EventStream().emit("note", bogus=1),
            "context_builder.build": lambda: context_builder.build("n.md", b"# a", chat, bogus=1),
            "checked": lambda: context_builder.checked("text", chat, bogus=1),
            "judge": lambda: context_builder.judge("c", None, "t", (), None, bogus=1),
            "record_of": lambda: context_builder.record_of("n.md", "s", DOC, {}, MERGED, pin="MP-light", settings=None, bogus=1),
            "node_collect": lambda: context_builder.node_collect("n.md", "s", "t", "txt", {}, merged=MERGED, bogus=1),
        }
        for name, call in calls.items():
            with self.subTest(name):
                # When it gets a keyword it does not know, Then it raises TypeError
                with self.assertRaisesRegex(TypeError, "bogus"):
                    call()

    def test_a_missing_required_keyword_is_a_type_error(self):
        """F2: a keyword that had no default is still required.
        Example: record_of without settings -> TypeError."""
        # Given calls that leave out a parameter without a default, When made, Then they raise TypeError
        with self.assertRaisesRegex(TypeError, "settings"):
            context_builder.record_of("n.md", "s", DOC, {}, MERGED, pin="MP-light")
        with self.assertRaisesRegex(TypeError, "merged"):
            context_builder.node_collect("n.md", "s", "t", "txt", {})


class ForwardedUsageCounts(unittest.TestCase):
    def test_usage_reported_through_getattr_counts_against_the_budget(self):
        """F3: the model reports 10000 tokens through a forwarded chat_with_usage.
        Example: budget {tokens: 100} -> status budget."""
        # Given a model that forwards chat_with_usage and a budget of 100 tokens
        skill = parse_skill(SKILL, "budgeted.md")
        skill["budget"].update(tokens=100)
        # When a step is run
        result = Runner(model=ForwardedUsage()).run(skill, GRAPH, {"text": "t"})
        # Then the reported tokens end the run
        self.assertEqual((result.status, result.missing, result.cost["tokens"]), ("budget", ["tokens"], 10000))


class DamagedRecord(unittest.TestCase):
    def test_a_record_that_is_not_a_list_is_refused_and_kept(self):
        """F4: a hand-edited record file is not overwritten.
        Example: the file holds {"k": 1} -> append raises TypeError, the file is unchanged."""
        for content in ({"k": 1}, "text"):
            with self.subTest(content=content):
                # Given a record file that does not hold a list
                backend = FileBackend(tempfile.mkdtemp())
                backend.append("notes", "r1", {"version": 1})
                path = backend._path("notes", "r1")
                with open(path, "w", encoding="utf-8") as handle:
                    json.dump(content, handle)
                # When an entry is added, Then it is refused and the file is as before
                with self.assertRaises(TypeError):
                    backend.append("notes", "r1", {"version": 2})
                with open(path, encoding="utf-8") as handle:
                    self.assertEqual(json.load(handle), content)


@unittest.skipUnless(SANDBOX.available, "no working sandbox here: %s" % SANDBOX.reason)
class RecursionDepth(unittest.TestCase):
    def test_a_script_can_recurse_as_deep_as_before(self):
        """F5: the runner's own frames do not take recursion depth from the script.
        Example: a recursion of depth 995 -> status ok, result 0."""
        # Given a script that recurses to a depth
        code = "def f(n):\n    return 0 if n == 0 else f(n - 1)\nresult = f(data['depth'])"
        # When it runs in the sandbox
        run = SANDBOX.run(code, {"depth": DEPTH})
        # Then it finishes
        self.assertEqual((run.status, run.result), ("ok", 0), run.error)


class BrokenPassageNumber(unittest.TestCase):
    def test_an_unhashable_passage_number_is_a_type_error_also_without_an_answer(self):
        """F7: the passages are numbered before the answer is looked at.
        Example: anchor_answer(None, [{"n": []}]) -> TypeError."""
        for answer in (None, "text", ["a"], {"sources": []}):
            with self.subTest(answer=answer):
                # Given a passage whose number cannot be a key, When anchored, Then TypeError
                with self.assertRaises(TypeError):
                    research.anchor_answer(answer, [{"n": [], "url": "u", "text": "t"}])


class ShippedExport(unittest.TestCase):
    def test_the_refusal_names_who_ships_the_transform(self):
        """F12: the text names the author of the shipped transforms.
        Example: export of a shipped transform -> "... ships with MIA and has no code text to export."."""
        # the parent has no such setting: there the author is always MIA
        configurable = hasattr(Toolbox(None, None, None), "shipped_author")
        for settings, author in [({}, "MIA")] + ([({"shipped_author": "Hello"}, "Hello")] if configurable else []):
            with self.subTest(author=author):
                # Given a toolbox with a shipped transform
                store = types.SimpleNamespace(list_ids=lambda kind: ["a.b"], get_meta=lambda tid: {"shipped": True})
                toolbox = Toolbox(store, lambda account: True, None, **settings)
                # When it is exported, Then the refusal names the author
                with self.assertRaises(ToolboxError) as caught:
                    toolbox.export_transform("a.b")
                self.assertIn("a.b ships with %s and has no code text to export." % author, str(caught.exception))


def workflows(*positional, **named):
    return WorkflowLibrary(object(), *positional, **named)


class ByPosition(unittest.TestCase):
    """F14: the options that the parent took by position, in its order."""

    def test_runner(self):
        """Example: Runner(None, None, None, None, rng, clock) -> the runner uses both."""
        # Given every option of a runner, by position in the parent's order
        given = (None, None, None, None, "rng", "clock", "sandbox", "brokers", "environment", True, "store", "texts", 5, "door", {"t": None}, "events")
        # When a runner is made
        runner = Runner(*given)
        # Then each option arrived
        self.assertEqual((runner.rng, runner.clock, runner.sandbox, runner.broker_factory, runner.environment, runner.strict_events, runner.store,
                          runner.store_texts, runner.max_input_tokens, runner.tool_calls, runner.door_tools, runner.run_events), given[4:])

    def test_runner_run(self):
        """Example: run(skill, graph, inputs, on_event, should_stop) -> the run stops at once."""
        # Given a run with the options by position
        skill, events = parse_skill(SKILL, "budgeted.md"), []
        # When it is run with a stop request
        result = Runner(ForwardedUsage()).run(skill, GRAPH, {"text": "t"}, events.append, lambda: True, None, None, None, "other", "command", "ann")
        # Then the run saw the event sink and the stop request
        self.assertEqual(result.status, "stopped")
        self.assertTrue(events)

    def test_run_log_start(self):
        """Example: start(task, skill, version, pipeline) -> the record names the pipeline."""
        run = RunLog(tempfile.mkdtemp()).start("t", "s", 1, "p", 2, "m", "i", ["u@1"])
        self.assertEqual([run.record[k] for k in ("pipeline", "pipeline_version", "model", "input", "uses")], ["p", 2, "m", "i", ["u@1"]])

    def test_library_select(self):
        """Example: select("pipeline", ["nosuchtag"]) -> every entry is dropped."""
        library = Library(os.path.join(os.path.dirname(HERE), "library"))
        self.assertTrue(library.select("pipeline")["selected"])
        found = library.select("pipeline", ["nosuchtag"], None, None, None, None, False, False, False, None, ("tested", "trusted"))
        self.assertEqual(found["selected"], [])

    def test_library_add_case(self):
        """Example: add_case(task, text, tags, applied, verdict, outcome) -> both are kept."""
        folder = tempfile.mkdtemp()
        index = os.path.join(folder, "library.db")
        Library(folder, index_path=index).add_case("task", "text", ["t"], ["a"], "supported", {"o": 1})
        with sqlite3.connect(index) as db:
            self.assertEqual(db.execute("SELECT verdict, outcome FROM cases").fetchall(), [("supported", '{"o": 1}')])

    def test_event_stream_and_emit(self):
        """Example: EventStream(id, None, None, clock, t0, True) -> strict."""
        stream = EventStream("r", None, None, lambda: 7.0, 2.0, True)
        self.assertEqual((stream.clock(), stream.t0, stream.strict), (7.0, 2.0, True))
        event = EventStream().emit("note", {}, "who", 0, "where", 3, "words", 4)
        self.assertEqual([event[k] for k in ("actor", "parent", "node", "item", "plain", "round")], ["who", 0, "where", 3, "words", 4])

    def test_context_builder(self):
        """Example: checked(text, chat, model, settings, clock, ["items"]) -> no definitions."""
        chat = ForwardedUsage().chat
        found = context_builder.checked("text", chat, "MP-light", None, None, ("items",))
        self.assertNotIn("definitions", found)
        self.assertEqual(context_builder.judge("c", None, "t", (), None, "why")["detail"], "why")
        clock = iter([0.0, 5.0, 10.0]).__next__
        built = context_builder.build("n.md", b"# a", chat, "light", None, {"seconds_limit": 1.0}, clock)
        self.assertEqual(built["limit"], {"which": "seconds", "chunks_not_read": 1})
        record = context_builder.record_of("n.md", "s", DOC, {}, dict(MERGED), "MP-light", None,
                                           [("MP-light", "items and relations")])
        self.assertEqual((record["model"], record["unmeasured"]), ("MP-light", ["definitions and facts"]))
        collected = context_builder.node_collect("n.md", "s", "t", "txt", {}, dict(MERGED), {"proposal_limit": 0})
        self.assertEqual(collected["proposals"], [])

    def test_run_converted(self):
        """Example: run_converted(name, inputs, model, tools, skills_dir, library_dir) -> the skill is read from skills_dir."""
        folder = os.path.join(tempfile.mkdtemp(), "skills-here")
        with self.assertRaisesRegex(FileNotFoundError, "skills-here"):
            skill_converter.run_converted("none", {}, None, None, folder, folder, None, None, None, None, None, None, None, None, None, None)

    def test_core(self):
        """Example: Core(skills, library, runs, model, ..., conversion_dir, graph_store, registry) -> all arrive."""
        folder = tempfile.mkdtemp()
        core = Core(folder, Library(folder), folder, "model", None, None, "rng", None, None, "environment", "store", "texts", None, None, "events",
                    "conversions", "graphs")
        runner = core.runner
        self.assertEqual((runner.model, runner.rng, runner.environment, runner.store, runner.store_texts, runner.run_events, core.conversion_dir, core.graph_store),
                         ("model", "rng", "environment", "store", "texts", "events", "conversions", "graphs"))

    def test_toolbox(self):
        """Example: Toolbox(library, is_owner, events, False) -> no trusted code."""
        self.assertFalse(Toolbox(None, None, None, False).trusted_code)

    def test_workflow_library(self):
        """Example: WorkflowLibrary(storage, costs, meta, is_owner, pins, graphs) -> all arrive."""
        owner = lambda account: True                     # noqa: E731
        library = workflows({"n": 1}, "meta", owner, {"p": 1}, "graphs")
        self.assertEqual((library._costs(), library._meta, library._is_owner, library._pins(), library.graph_storage),
                         ({"n": 1}, "meta", owner, {"p": 1}, "graphs"))
        named = inspect.signature(WorkflowLibrary).parameters
        self.assertEqual(list(named)[:6], ["storage", "costs", "meta", "is_owner", "pins", "graphs"])

    def test_keep(self):
        """Example: keep(storage, id, stored, graph, author, kind, entries_of) -> None for the same content."""
        graph = {"id": "c", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "", "categories": [], "relations": [],
                 "nodes": [], "edges": []}
        self.assertIsNone(graph_edit.keep(None, "c", {"graph": graph, "current": 1}, graph, "ann", "save", lambda: []))

    def test_date_claim(self):
        """Example: date_claim("leap_year", ... year, leap) -> pass."""
        none = [None] * 8
        self.assertEqual(checks.date_claim("leap_year", *none, 2024, True)["status"], "pass")
        order = checks.date_claim("order", *none, None, None, "2026-01-01", "2026-02-01", "before")
        self.assertEqual(order["status"], "pass")

    def test_web_confirm(self):
        """Example: web_confirm(entities, facts, claim, "de") -> the search gets the language."""
        asked = []

        def search(query, count, language, time_range):
            asked.append((language, time_range))
            return {"results": []}

        checks.make_web_confirm(search, None)(["Graz"], None, None, "de", 1, 1, "false", "week")
        self.assertEqual(asked[0], ("de", "week"))

    def test_script_check(self):
        """Example: script_check(script, data, expect, True, "user", "high", 3) -> the run has a timeout of 3."""
        seen = {}

        def run(script, data, operation, timeout, **more):
            seen.update(timeout=timeout, operation=operation)
            return types.SimpleNamespace(status="rejected", problems=["no"], script_hash="h", stdout="", backend="b", tier="t", degraded=False,
                                         seconds=0.0, result=None)

        checks.make_script_check(types.SimpleNamespace(run=run))("result = 1", None, None, True, "user", "high", 3)
        self.assertEqual((seen["timeout"], seen["operation"].tainted, seen["operation"].origin, seen["operation"].stakes), (3, True, "user", "high"))

    def test_too_many_positionals_and_a_value_given_twice_are_type_errors(self):
        """Example: Toolbox(lib, owner, events, False, "extra") and (..., False, trusted_code=True) -> TypeError."""
        chat, folder = ForwardedUsage().chat, tempfile.mkdtemp()
        library, stream = Library(folder, index_path=os.path.join(folder, "library.db")), EventStream()
        skill = parse_skill(SKILL, "budgeted.md")
        # (call, positionals up to the last option, the last positional's name)
        calls = {
            "Runner": (lambda *a, **k: Runner(*a, **k), [None] * 16, "run_events"),
            "Runner.run": (lambda *a, **k: Runner(chat).run(skill, GRAPH, {}, *a, **k), [None] * 8, "user"),
            "RunLog.start": (lambda *a, **k: RunLog(folder).start("t", *a, **k), [None] * 7, "uses"),
            "Library.select": (lambda *a, **k: library.select("pipeline", *a, **k), [()] * 10, "statuses"),
            "Library.add_case": (lambda *a, **k: library.add_case("t", "x", *a, **k), [()] * 2 + [None] * 2, "outcome"),
            "EventStream": (lambda *a, **k: EventStream(None, None, None, *a, **k), [None] * 3, "strict"),
            "emit": (lambda *a, **k: stream.emit("note", {}, *a, **k), [None] * 6, "round"),
            "checked": (lambda *a, **k: context_builder.checked("t", chat, "MP-light", None, None, *a, **k), [()], "kinds"),
            "judge": (lambda *a, **k: context_builder.judge("c", None, "t", (), None, *a, **k), [None], "detail"),
            "build": (lambda *a, **k: context_builder.build("n.md", b"a", chat, "light", None, *a, **k), [None] * 2, "clock"),
            "record_of": (lambda *a, **k: context_builder.record_of("n", "s", DOC, {}, dict(MERGED), *a, **k), ["MP-light", None, None], "measured"),
            "node_collect": (lambda *a, **k: context_builder.node_collect("n", "s", "t", "txt", {}, *a, **k), [dict(MERGED), None], "settings"),
            "run_converted": (lambda *a, **k: skill_converter.run_converted("none", {}, *a, **k), [None] * 14, "graph"),
            "Core": (lambda *a, **k: Core(folder, library, folder, *a, **k), [None] * 15, "registry"),
            "Toolbox": (lambda *a, **k: Toolbox(None, None, None, *a, **k), [False], "trusted_code"),
            "WorkflowLibrary": (workflows, [None] * 5, "graphs"),
            "keep": (lambda *a, **k: graph_edit.keep(None, "c", {}, {}, *a, **k), ["a", "save", None], "entries_of"),
            "date_claim": (lambda *a, **k: checks.date_claim("x", None, None, *a, **k), [None] * 12, "result_date"),
            "web_confirm": (lambda *a, **k: checks.make_web_confirm(None, None)([], None, None, *a, **k), [None] * 5, "time_range"),
            "script_check": (lambda *a, **k: checks.make_script_check(None)("", None, None, *a, **k), [None] * 4, "timeout"),
        }
        for name, (call, positional, last) in calls.items():
            with self.subTest(name, case="too many"):
                with self.assertRaisesRegex(TypeError, "positional argument"):
                    call(*positional, "one too many")
            with self.subTest(name, case="twice"):
                with self.assertRaisesRegex(TypeError, "multiple values for .*%s" % last):
                    call(*positional, **{last: None})

    def test_an_option_the_parent_did_not_have_stays_by_name(self):
        """Example: a sixth value of Toolbox (shipped_author) is one too many."""
        with self.assertRaises(TypeError):
            Toolbox(None, None, None, False, "Hello")


if __name__ == "__main__":
    unittest.main()
