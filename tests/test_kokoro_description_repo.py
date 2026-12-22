"""The parts of mia_kokoro/README.md that TC-KOK-013 does not run (G-V4.KOKORO.FOLDER T-18, REQ-KOK-048, 049): the `python-repository` block, which needs the
repository's skills/ and library/, and the limits the description states, so that a change of behaviour shows here and the description is changed with it.
Run with: python tests/test_kokoro_description_repo.py"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from mia_kokoro import agent_registry, kokoro_setup, pipeline_graph      # noqa: E402
from mia_kokoro.toolbox import ToolboxError                              # noqa: E402

BLOCK = re.compile(r"^```python-repository\n(.*?)^```\n+```output\n(.*?)^```", re.M | re.S)


class RepositoryExample(unittest.TestCase):
    def test_the_context_build_block_prints_what_it_states(self):
        with open(os.path.join(REPO, "mia_kokoro", "README.md"), encoding="utf-8") as handle:
            blocks = BLOCK.findall(handle.read())
        self.assertEqual(len(blocks), 1)
        code, stated = blocks[0]
        done = subprocess.run([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, '.')\n" + code], cwd=REPO, capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-800:])
        self.assertEqual(done.stdout.strip(), stated.strip())


class Model:
    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        return json.dumps({"answer": "x"})


class StatedLimits(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kok-limits-")
        self.addCleanup(shutil.rmtree, self.work, True)

    def write(self, path, text):
        full = os.path.join(self.work, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(text)

    def build(self, **settings):
        parts = [agent_registry.AgentParts("hello", functions={"shout": lambda text: text.upper()})]
        return kokoro_setup.build(dict({"root": self.work}, **settings), model=Model(), parts=parts)

    def stored_skill(self, function, wire, **settings):
        """a one-step skill that calls `function`, saved as a stored graph; returns (services, result of a run)"""
        self.write("library/nodes/code.step/1.json", json.dumps({"id": "code.step", "version": 1, "title": "s", "kind": "code", "status": "tested",
                                                                "body": {"function": function}}))
        self.write("library/pipelines/one.step/1.json", json.dumps({"id": "one.step", "version": 1, "title": "s", "status": "tested", "result": "out",
                                                                   "nodes": [{"id": "a", "use": "code.step@1", "wire": wire, "output": "out"}]}))
        self.write("skills/step.md", "---\nname: step\npipeline: one.step@1\n---\n")
        services = self.build(**settings)
        pipeline = services.library.resolve("one.step@1")
        nodes = {"code.step": services.library.resolve("code.step@1", "node")}
        found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, 60)
        self.assertTrue(services.graphs.save_graph(pipeline_graph.bind_skill(found["graph"], nodes, services.core.skills.get("step"))).saved)
        return services, services.core.run("step", {"text": "hi", "n": 3}, started_by="command")

    def test_a_stored_graph_cannot_use_an_agents_function(self):
        _services, result = self.stored_skill("shout", {"text": "$input.text"})
        self.assertEqual(result.status, "error")

    def test_trusted_code_off_refuses_a_stored_graph_run(self):
        """REQ-KOK-045: the run of a stored graph runs no trusted transform either."""
        _services, result = self.stored_skill("sequence", {"n": "$input.n"}, trusted_code=False)
        self.assertEqual((result.status, result.answer), ("error", None))
        self.assertEqual(result.error, "the graph run ended with failed ['step.a']")

    def test_trusted_code_on_runs_a_stored_graph(self):
        _services, result = self.stored_skill("sequence", {"n": "$input.n"})
        self.assertEqual((result.status, result.answer), ("done", [0, 1, 2]))

    def test_trusted_code_off_refuses_the_converted_run_of_the_harness(self):
        """REQ-KOK-045: the harness's graph path is the same transforms."""
        services, _result = self.stored_skill("sequence", {"n": "$input.n"}, trusted_code=False)
        ended = services.harness._run_converted(services.core.skills.get("step"), {"n": 3}, {})
        self.assertEqual((ended.status, ended.answer), ("failed", None))

    def test_the_toolbox_option_reaches_the_graph_path_too(self):
        """REQ-KOK-045: an agent that switches trusted code off on the toolbox switches it off for its graph runs."""
        services = self.build()
        off = kokoro_setup.make_services(
            settings={}, backend=services.backend, store=services.store, model=Model(), profiles=services.profiles, library=services.library,
            registry=services.registry, access=services.access, runs_dir=os.path.join(self.work, "r"), skills_dir=self.work,
            toolbox_options={"trusted_code": False})
        self.assertFalse(off.core.trusted_code)

    def test_a_trusted_transform_is_not_replaced_without_an_event_record(self):
        owner = type("Owner", (), {"account_of": lambda self, request: "ann", "is_owner": lambda self, account: True})()
        services = kokoro_setup.build({"root": self.work}, model=Model(), access=owner)
        text = json.dumps({"id": "a.b", "version": 1, "inputs": {}, "outputs": {}, "code": "def run(args):\n    return 1\n"})
        services.toolbox.import_transform(text, "ann")
        services.toolbox.set_trust("a.b", "trusted", "ann")
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.import_transform(text.replace('"version": 1', '"version": 2'), "ann")
        self.assertEqual(caught.exception.code, "store_failed")


if __name__ == "__main__":
    unittest.main()
