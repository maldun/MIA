"""The parts of the core's README (as the installed package carries it) that TC-KOK-013 does not run (G-V4.KOKORO.FOLDER T-18, REQ-KOK-048, 049): the `python-repository` block, which needs the
repository's skills/ and library/, and the limits the description states, so that a change of behaviour shows here and the description is changed with it.
Run with: python tests/test_kokoro_description_repo.py"""
import importlib.metadata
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

BLOCK = re.compile(r"^```python-repository\n(.*?)^```\n+```output\n(.*?)^```", re.M | re.S)


class RepositoryExample(unittest.TestCase):
    def test_the_context_build_block_prints_what_it_states(self):
        blocks = BLOCK.findall(importlib.metadata.metadata("mia-kokoro").get_payload())
        self.assertEqual(len(blocks), 1)
        code, stated = blocks[0]
        done = subprocess.run([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, '.')\n" + code], cwd=REPO, capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-800:])
        self.assertEqual(done.stdout.strip(), stated.strip())


class Model:
    def __init__(self):
        self.asked = []

    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        self.asked.append((model, profile, options))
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

    def build(self, functions=None, **settings):
        parts = [agent_registry.AgentParts("hello", functions=functions if functions is not None else {"shout": lambda text: text.upper()})]
        return kokoro_setup.build(dict({"root": self.work}, **settings), model=Model(), parts=parts)

    def stored_skill(self, function, wire, node=None, functions=None, model="model: {profile: light}\n", **settings):
        """a one-step skill that calls `function` (or does what `node` says), saved as a stored graph; returns (services, result of a run)"""
        kind = node or {"kind": "code", "body": {"function": function}}
        self.write("library/nodes/code.step/1.json", json.dumps(dict({"id": "code.step", "version": 1, "title": "s", "status": "tested"}, **kind)))
        self.write("library/pipelines/one.step/1.json", json.dumps({"id": "one.step", "version": 1, "title": "s", "status": "tested", "result": "out",
                                                                   "nodes": [{"id": "a", "use": "code.step@1", "wire": wire, "output": "out"}]}))
        self.write("skills/step.md", "---\nname: step\npipeline: one.step@1\n" + model + "---\n")
        services = self.build(functions, **settings)
        pipeline = services.library.resolve("one.step@1")
        nodes = {"code.step": services.library.resolve("code.step@1", "node")}
        found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, 60)
        self.assertTrue(services.graphs.save_graph(pipeline_graph.bind_skill(found["graph"], nodes, services.core.skills.get("step"))).saved)
        return services, services.core.run("step", {"text": "hi", "n": 3}, started_by="command")

    def test_a_stored_graph_uses_an_agents_function_as_an_unstored_run_does(self):
        services, result = self.stored_skill("shout", {"text": "$input.text"})
        self.assertEqual((result.status, result.answer), ("done", "HI"))
        unstored = services.core.run("step", {"text": "hi"}, pipeline="one.step@1", started_by="command")
        self.assertEqual((unstored.status, unstored.answer), ("done", "HI"))

    def test_a_stored_graph_sees_the_function_of_the_run(self):
        services, _result = self.stored_skill("shout", {"text": "$input.text"})
        result = services.core.run("step", {"text": "hi"}, functions={"shout": lambda text: text + "!"}, started_by="command")
        self.assertEqual((result.status, result.answer), ("done", "hi!"))

    def test_two_agents_in_one_process_see_their_own_functions_in_stored_runs(self):
        first, one = self.stored_skill("shout", {"text": "$input.text"})
        self.work = os.path.join(self.work, "second")
        second, two = self.stored_skill("shout", {"text": "$input.text"}, functions={"shout": lambda text: text * 2})
        again = first.core.run("step", {"text": "hi"}, started_by="command")
        self.assertEqual((one.answer, two.answer, again.answer), ("HI", "hihi", "HI"))

    def test_the_harness_converted_run_uses_an_agents_function(self):
        services, _result = self.stored_skill("shout", {"text": "$input.text"})
        ended = services.harness._run_converted(services.core.skills.get("step"), {"text": "yo"}, {})
        self.assertEqual((ended.status, ended.answer), ("done", "YO"))

    def test_a_model_step_without_a_system_text_runs_stored_as_unstored(self):
        node = {"kind": "model", "body": {"template": "{text}"}}
        services, result = self.stored_skill(None, {"text": "$input.text"}, node=node)
        unstored = services.core.run("step", {"text": "hi"}, pipeline="one.step@1", started_by="command")
        self.assertEqual((unstored.status, result.status), ("done", "done"), result.error)
        self.assertEqual(result.answer, unstored.answer)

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

    def asked_stored_and_unstored(self, model):
        """what the model was asked for by the stored and by the unstored run of a skill with the front matter line `model`"""
        node = {"kind": "model", "body": {"template": "{text}"}}
        services, result = self.stored_skill(None, {"text": "$input.text"}, node=node, model=model)
        asked = services.model.asked
        unstored = services.core.run("step", {"text": "hi"}, pipeline="one.step@1", started_by="command")
        self.assertEqual((result.status, unstored.status), ("done", "done"), result.error)
        self.assertEqual(result.answer, unstored.answer)
        return asked

    def test_a_stored_model_step_chooses_the_model_as_the_unstored_run_does(self):
        for line, chosen in (("", (None, None, None)),
                             ("model: {profile: light}\n", (None, "light", None)),
                             ("model: {name: big}\n", ("big", None, None)),
                             ("model: {name: big, options: {temperature: 0}}\n", ("big", None, {"temperature": 0}))):
            with self.subTest(line=line):
                stored, unstored = self.asked_stored_and_unstored(line)
                self.assertEqual((stored, unstored), (chosen, chosen))

    def test_a_model_step_inside_a_stored_map_chooses_the_model_as_the_unstored_run_does(self):
        self.write("library/nodes/code.say/1.json", json.dumps({"id": "code.say", "version": 1, "title": "s", "status": "tested",
                                                                 "kind": "model", "body": {"template": "{text}"}}))
        self.write("library/pipelines/each.step/1.json", json.dumps({
            "id": "each.step", "version": 1, "title": "s", "status": "tested", "result": "out",
            "nodes": [{"id": "m", "kind": "map", "over": "$input.items", "as": "item", "collect": "said", "workers": 1, "output": "out",
                       "body": [{"id": "a", "use": "code.say@1", "wire": {"text": "$item"}, "output": "said"}]}]}))
        for line, chosen in (("", (None, None, None)), ("model: {name: big}\n", ("big", None, None))):
            with self.subTest(line=line):
                self.write("skills/each.md", "---\nname: each\npipeline: each.step@1\n" + line + "---\n")
                services = self.build()
                nodes = {"code.say": services.library.resolve("code.say@1", "node")}
                pipeline = services.library.resolve("each.step@1")
                found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, 60)
                bound = pipeline_graph.bind_skill(found["graph"], nodes, services.core.skills.get("each"))
                self.assertTrue(services.graphs.save_graph(bound).saved)
                result = services.core.run("each", {"items": ["a"]}, started_by="command")
                self.assertEqual(result.status, "done", result.error)
                self.assertEqual(services.model.asked, [chosen])

    def replaced(self, trust):
        """an agent whose owner imported transform a.b, set its trust and imported version 2; returns its services"""
        owner = type("Owner", (), {"account_of": lambda self, request: "ann", "is_owner": lambda self, account: True})()
        services = kokoro_setup.build({"root": self.work}, model=Model(), access=owner)
        text = json.dumps({"id": "a.b", "version": 1, "inputs": {}, "outputs": {}, "code": "def run(args):\n    return 1\n"})
        services.toolbox.import_transform(text, "ann")
        services.toolbox.set_trust("a.b", trust, "ann")
        services.toolbox.import_transform(text.replace('"version": 1', '"version": 2'), "ann")
        self.assertEqual(services.toolbox.look_up("a.b")["version"], 2)
        return services

    def log_lines(self, services):
        folder = services.core.run_log.folder
        lines = []
        for name in sorted(os.listdir(folder)):
            if name.endswith(".jsonl"):
                with open(os.path.join(folder, name), encoding="utf-8") as handle:
                    lines += [json.loads(line) for line in handle]
        return lines

    def test_replacing_a_trusted_transform_leaves_a_record_in_the_agents_run_log(self):
        """REQ-WFM-093: ID, old and new version, author."""
        services = self.replaced("trusted")
        (line,) = self.log_lines(services)
        self.assertEqual((line["kind"], line["id"], line["old_version"], line["new_version"], line["author"]),
                         ("transform_replaced", "a.b", 1, 2, "ann"))
        self.assertTrue(line["created"])
        self.assertEqual(services.core.run_log.read(), [])

    def test_replacing_an_untrusted_transform_leaves_no_record(self):
        services = self.replaced("untrusted")
        self.assertFalse(os.path.isdir(services.core.run_log.folder) and self.log_lines(services))

    def test_the_record_stays_with_the_agent_that_replaced(self):
        first = self.replaced("trusted")
        self.work = os.path.join(self.work, "second")
        second = kokoro_setup.build({"root": self.work}, model=Model())
        self.assertEqual(len(self.log_lines(first)), 1)
        self.assertEqual(self.log_lines(second), [])


if __name__ == "__main__":
    unittest.main()
