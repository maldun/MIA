"""
The package behaves as the modules did before the move into mia_kokoro (G-V4.KOKORO.FOLDER, D-964; findings F2 to F5 of its verification report).
F2: a keyword a function does not know is a TypeError. F3: a model that offers chat_with_usage only through __getattr__ is seen. F4: a damaged record
file is refused and kept. F5: a sandboxed script has as many recursion frames as before. No model is called.
Run with: python tests/test_kokoro_parent_behaviour.py
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import context_builder                                  # noqa: E402
from events import EventStream                          # noqa: E402
from library import Library                             # noqa: E402
from pipeline import Runner                             # noqa: E402
from run_log import RunLog                              # noqa: E402
from sandbox import BubblewrapSandbox                   # noqa: E402
from skill_store import parse_skill                     # noqa: E402
from storage_files import FileBackend                   # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
