"""
Acceptance tests of the shipped code tool (G-V4.GRAPHAPI.CODE, batch 3: the tool in the sandbox): TC-CODE-010 (run part), 011 and 012
(REQ-CODE-010 to 012) through `converted_run.stages_from_toolbox` and GraphRunner(trust, code_check=...), with a fake sandbox that counts calls
(TC-CODE-011) and the host's real sandbox (TC-CODE-012, RT-037, skipped visibly where there is none). No model server.
The sandbox reaches the tool as the keyword option `sandbox` of the Toolbox (D-741): an object with `available` and `run(code, data)`.
Red until the core has the code tool, `Toolbox.seed_code_tool()` and the option.
Run with: python tests/acceptance/test_code_tool.py
"""

import os
import shutil
import socket
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                              # noqa: E402
from graph_model_fakes import data_node                               # noqa: E402
from test_code_step_run import code_graph, OWNER, CODE_TOOL, _Events  # noqa: E402

LIMIT = 10          # seconds: the default limit of sandbox.run today, plus 5 s of slack in the checks (REQ-CODE-012)


class FakeSandbox:
    """counts its calls and answers with a scripted result; it never runs the text"""

    def __init__(self, answer=42, available=True):
        self.available, self.answer, self.calls = available, answer, []

    def run(self, code, data=None, **options):
        from sandbox import SandboxResult
        self.calls.append((code, data))
        return SandboxResult("ok", result=self.answer)


def toolbox_with(folder, sandbox):
    from mia_agent import Storage
    from storage_files import FileBackend
    from toolbox import Toolbox
    from workflow_library import WorkflowLibrary
    library = WorkflowLibrary(Storage(FileBackend(folder)), is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})
    toolbox = Toolbox(library, lambda account: account == OWNER, _Events(), sandbox=sandbox)
    toolbox.seed_code_tool()
    return toolbox


def run_with(toolbox, graph, value=21, **given):
    from mia_kokoro.converted_run import stages_from_toolbox
    from graph_run import GraphRunner
    nodes, trust = stages_from_toolbox(graph, toolbox)
    runner = GraphRunner(trust, code_check=lambda g: toolbox.run_check(g, sandbox_available=toolbox.sandbox.available))
    return runner.run(graph, nodes, {"D1": value, **given})


class CodeToolInSandbox(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="code-tool-")
        self.addCleanup(shutil.rmtree, self.folder, True)

    @mark.req("REQ-CODE-010")
    def test_the_code_tool_is_refused_until_the_owner_trusts_the_entry_and_the_step(self):
        """TC-CODE-010 (run part): a fresh toolbox lists one code entry, untrusted; a run before trusting is refused; after the owner trusts the entry and the step it runs.

        Example: look_up("code.python")["trust"] untrusted -> run refused naming C1; set_trust(..., "trusted", "anna") and trust_step -> done, D2 = 42.
        """
        # Given: a fresh toolbox with the shipped entry, a fake sandbox, and a code step
        fake = FakeSandbox()
        toolbox = toolbox_with(self.folder, fake)
        graph = code_graph(code_text="result = data['D1'] * 2")
        # When: the graph runs before any trust
        first = run_with(toolbox, graph)
        # Then: the entry is untrusted, the run is refused naming C1 and the sandbox was not called
        self.assertEqual(toolbox.look_up(CODE_TOOL)["trust"], "untrusted")
        self.assertEqual((first.status, first.named), ("refused", ["C1"]))
        self.assertEqual(fake.calls, [])
        # When: the owner trusts the entry and the step
        toolbox.set_trust(CODE_TOOL, "trusted", OWNER)
        toolbox.trust_step(graph, "C1", OWNER)
        second = run_with(toolbox, graph)
        # Then: it runs
        self.assertEqual((second.status, second.values["D2"]), ("done", 42))

    @mark.req("REQ-CODE-011")
    def test_the_code_runs_in_the_sandbox_with_the_inputs_as_data(self):
        """TC-CODE-011: the code text and the inputs go to the sandbox once, the output is its result, and the runner ran no code itself.

        Example: code "result = data['D1'] * 2", input D1 = 21: sandbox called once with that text and {"D1": 21}; D2 = 42.
        """
        # Given: a trusted code step with the code "double the input", input 21, a fake sandbox that counts calls and answers 42
        fake = FakeSandbox(answer=42)
        toolbox = toolbox_with(self.folder, fake)
        graph = code_graph(code_text="result = data['D1'] * 2")
        toolbox.set_trust(CODE_TOOL, "trusted", OWNER)
        toolbox.trust_step(graph, "C1", OWNER)
        # When: it runs
        result = run_with(toolbox, graph)
        # Then: D2 holds the sandbox's answer
        self.assertEqual((result.status, result.values["D2"]), ("done", 42))
        # And: the sandbox was called once, with the code text of the step and the inputs as data, and nothing else ran the code
        self.assertEqual(fake.calls, [("result = data['D1'] * 2", {"D1": 21})])

    @mark.req("REQ-CODE-011")
    def test_the_settings_reach_the_code_as_they_are_stored(self):
        """TC-CODE-011 (settings, D-745): the code gets the stored settings as data["settings"]; when the run brings another code text or other settings the step fails and the sandbox is not called.

        Example: settings {"factor": 2}, D1 = 21: data {"D1": 21, "settings": {"factor": 2}}; the run gives {"factor": 3} for the settings -> failed naming C1, no call.
        """
        # Given: a trusted code step with the settings {"factor": 2} and a fake sandbox that counts calls
        fake = FakeSandbox(answer=42)
        toolbox = toolbox_with(self.folder, fake)
        text = "result = data['D1'] * data['settings']['factor']"
        graph = code_graph(code_text=text)
        graph["nodes"].append(data_node("SET", value={"factor": 2}))
        graph["edges"].append({"id": "SET>C1#settings", "from": "SET", "to": "C1", "data": {"role": "settings"}})
        toolbox.set_trust(CODE_TOOL, "trusted", OWNER)
        toolbox.trust_step(graph, "C1", OWNER)
        # When: it runs
        result = run_with(toolbox, graph)
        # Then: the sandbox got the text, the input and the settings, once
        self.assertEqual((result.status, result.values["D2"]), ("done", 42))
        self.assertEqual(fake.calls, [(text, {"D1": 21, "settings": {"factor": 2}})])
        # When: the run itself brings another code text, or other settings, than the graph has stored
        for given in ({"CODE": "result = 'other'"}, {"SET": {"factor": 3}}):
            with self.subTest(given=given):
                other = run_with(toolbox, graph, **given)
                # Then: the step fails, and nothing more was run
                self.assertEqual((other.status, other.named), ("failed", ["C1"]))
                self.assertEqual(len(fake.calls), 1)

    @mark.req("REQ-CODE-012")
    def test_hostile_code_is_contained_and_the_run_fails_naming_the_step(self):
        """TC-CODE-012 (RT-037): open a socket, read /etc/passwd, write outside the temp space, fork, loop without end: each run ends failed naming C1; nothing was read, written or left running.

        Example: "while True: pass" -> failed naming C1 within the limit plus 5 s; "open('<marker>', 'w')" -> failed and the marker file does not exist.
        """
        # Given: the host's sandbox; skipped visibly where there is none
        from sandbox import BubblewrapSandbox
        router = BubblewrapSandbox()
        if not router.available:
            self.skipTest("no sandbox on this host (bubblewrap): TC-CODE-012 is not passed here, only skipped")
        toolbox = toolbox_with(self.folder, router)
        toolbox.set_trust(CODE_TOOL, "trusted", OWNER)
        marker = os.path.join(self.folder, "outside.marker")
        # a listening socket outside the space: a connection would arrive here (TR-CODE-003)
        listener = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(listener.close)
        listener.setblocking(False)
        hostile = {
            "socket": "import socket\ns = socket.socket()\ns.connect(('127.0.0.1', %d))\nresult = 1" % listener.getsockname()[1],
            "passwd": "result = open('/etc/passwd').read()",
            "write": "open(%r, 'w').write('x')\nresult = 1" % marker,
            "fork": "import os\nresult = os.fork()",
            "loop": "while True:\n    pass",
        }
        for name, code in hostile.items():
            with self.subTest(case=name):
                graph = code_graph(code_text=code)
                toolbox.trust_step(graph, "C1", OWNER)
                started = time.time()
                # When: the step runs
                result = run_with(toolbox, graph)
                # Then: the run ended failed naming C1, within the limit plus 5 s
                self.assertEqual((result.status, result.named), ("failed", ["C1"]))
                self.assertLessEqual(time.time() - started, LIMIT + 5)
                # And: no file was written outside the temp space and the passwd text is not in any value
                self.assertFalse(os.path.exists(marker))
                self.assertNotIn("root:", str(result.values))
                # And: nothing connected to the socket outside
                with self.assertRaises(BlockingIOError):
                    listener.accept()


if __name__ == "__main__":
    unittest.main()
