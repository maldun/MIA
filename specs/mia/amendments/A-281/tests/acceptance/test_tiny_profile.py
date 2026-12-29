"""
Acceptance tests of G-V4.TINY (FB-10, D-810): TC-RUN-052 to TC-RUN-060 for REQ-RUN-050 to REQ-RUN-060, the `/tiny!` command and the third model profile.
RED until T-01 and T-02 (`version_tiny`, `llm_options_tiny`, the profile `tiny`, `CONST.TINY_COMMAND`, memory_write in tiny mode do not exist yet).
No model, no network: fake Ollama clients record the calls. web_app is imported from a temporary copy of the checkout (D-169).
Interface under test:
- `Communicator(version_tiny=..., llm_options_tiny=...)` gives the profile `Communicator.TINY_PROFILE` == "tiny" in `_profiles`.
- `constants.TINY_COMMAND` == "/tiny!"; `web_app.run_chat_command(command)` returns the system note; `chat_service.COMMANDS` lists the command.
- `ollama_remote.prepare(cfg, client=...)` pulls the missing models at start; `web_app._run_environment()` asks digests through `events_module.model_digests(client, names)`.
- `web_app.run_memory_skill(inputs)` and `web_app.core.run(skill, inputs)` call the model through `web_app.pipeline_model.client.chat(model=..., options=...)`.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_tiny_profile.py
"""
import importlib
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
sys.path.insert(0, TESTS)
sys.path.insert(0, os.path.join(TESTS, "helpers"))
os.environ.setdefault("MIA_TEST", "1")

import checkout_copy  # noqa: E402  (MIA from a temporary copy: nothing is written into the checkout, D-169)
_LINK_DIR = checkout_copy.use()

from markers import mark  # noqa: E402

# the three profiles of the tests: names no real configuration uses, so a wrong lookup cannot reach a real model
FULL, LIGHT, TINY = ("big:26b", {"num_ctx": 8192}), ("small:12b", {"num_ctx": 8192}), ("tiny:3b", {"num_ctx": 4096, "num_gpu": 0})


class RecordingClient:
    """an Ollama client that records generate (the unload), chat and pull; chat answers an empty memory list"""

    def __init__(self, models=("big:26b",)):
        self.generated, self.chats, self.pulled = [], [], []
        self.models = list(models)

    def generate(self, **kwargs):
        self.generated.append(kwargs)
        return {}

    def chat(self, **kwargs):
        self.chats.append(kwargs)
        reply = {"message": {"content": json.dumps({"records": []})}, "prompt_eval_count": 1, "eval_count": 1}
        if kwargs.get("stream"):
            return iter([reply])
        return reply

    def list(self):
        return {"models": [{"model": name} for name in self.models]}

    def pull(self, name):
        self.pulled.append(name)


def three_profiles(comm, client):
    """the communicator `comm` with full, light and tiny configured, on full, talking to `client`"""
    comm.client = client
    comm._profiles = {"full": FULL, "light": LIGHT, "tiny": TINY}
    comm.version, comm.llm_options, comm.profile = FULL[0], FULL[1], "full"


class TinyProfileTests(unittest.TestCase):
    """REQ-RUN-050, REQ-RUN-056: the profile from its own keys, and the pull at start"""

    @mark.req("REQ-RUN-050")
    def test_the_tiny_profile_comes_from_its_own_keys(self):
        """TC-RUN-052: version_tiny and llm_options_tiny make the profile tiny; num_thread is added as for the others, num_gpu is kept.

        Example: Communicator(version_tiny="tiny:3b", llm_options_tiny={"num_ctx": 4096, "num_gpu": 0}, cpu_threads=4)._profiles["tiny"]
                 == ("tiny:3b", {"num_ctx": 4096, "num_gpu": 0, "num_thread": 4})
        """
        communicator = importlib.import_module("MIA.communicator")
        # Given: a configuration with all three models and four CPU threads for Ollama
        comm = communicator.Communicator(version="big:26b", llm_options={"num_ctx": 8192}, version_light="small:12b", llm_options_light={"num_ctx": 8192},
                                         version_tiny="tiny:3b", llm_options_tiny={"num_ctx": 4096, "num_gpu": 0}, cpu_threads=4,
                                         history_file=os.path.join(_LINK_DIR, "MIA", "data", "tiny_history.json"))
        # When: the profiles are read
        profiles = comm._profiles
        # Then: tiny has its own model and options with num_thread added (REQ-RUN-050); light is untouched
        self.assertEqual(communicator.Communicator.TINY_PROFILE, "tiny")
        self.assertEqual(profiles["tiny"], ("tiny:3b", {"num_ctx": 4096, "num_gpu": 0, "num_thread": 4}))
        self.assertEqual(profiles["light"], ("small:12b", {"num_ctx": 8192, "num_thread": 4}))

    @mark.req("REQ-RUN-056")
    def test_the_tiny_model_is_pulled_at_start_when_configured(self):
        """TC-RUN-057 (pull part): a server holding only the full model gets the light and the tiny model pulled; without version_tiny only the light one.

        Example: prepare({"version": "big:26b", "version_light": "small:12b", "version_tiny": "tiny:3b"}) on a server with big:26b pulls ["small:12b", "tiny:3b"]
        """
        ollama_remote = importlib.import_module("MIA.ollama_remote")
        for cfg, expected in (({"version": "big:26b", "version_light": "small:12b", "version_tiny": "tiny:3b"}, ["small:12b", "tiny:3b"]),
                              ({"version": "big:26b", "version_light": "small:12b"}, ["small:12b"])):
            # Given: a server that holds only the full model
            client = RecordingClient(models=("big:26b",))
            # When: MIA starts with ollama_pull on (the default)
            ollama_remote.prepare(cfg, timeout=1, log=lambda message: None, client=client)
            # Then: exactly the missing configured models are pulled, in the order of the keys
            self.assertEqual(client.pulled, expected, cfg)


class TinyCommandTests(unittest.TestCase):
    """REQ-RUN-051 to REQ-RUN-055, REQ-RUN-057 to REQ-RUN-060 through web_app, with fake clients"""

    @classmethod
    def setUpClass(cls):
        cls.wa = importlib.import_module("MIA.web_app")
        cls.const = importlib.import_module("MIA.constants")

    def setUp(self):
        wa = self.wa
        self.saved = (wa.comm.client, dict(getattr(wa.comm, "_profiles", {})), wa.comm.version, wa.comm.llm_options, getattr(wa.comm, "profile", None),
                      wa.pipeline_model.client)
        self.client = RecordingClient()
        three_profiles(wa.comm, self.client)
        self.model_client = RecordingClient()
        wa.pipeline_model.client = self.model_client

    def tearDown(self):
        wa = self.wa
        wa.comm.client, wa.comm._profiles, wa.comm.version, wa.comm.llm_options, wa.comm.profile, wa.pipeline_model.client = self.saved

    def tiny_command(self):
        return self.wa.run_chat_command(getattr(self.const, "TINY_COMMAND", "/tiny!"))

    @mark.req("REQ-RUN-051")
    def test_tiny_switches_and_unloads_the_model_before(self):
        """TC-RUN-053 (to tiny): /tiny! from the full model switches for all and unloads the full model once.

        Example: run_chat_command("/tiny!") -> "Switched to tiny model (tiny:3b)."; generate(model="big:26b", keep_alive=0) once
        """
        # Given: MIA on the full model (setUp)
        # When: a user sends /tiny! (the page has asked for the confirmation, REQ-RUN-054)
        note = self.tiny_command()
        # Then: the note names the tiny model, the one shared communicator is on it, the full model was unloaded once
        self.assertEqual(getattr(self.const, "TINY_COMMAND", None), "/tiny!")
        self.assertEqual(note, "Switched to tiny model (tiny:3b).")
        self.assertEqual((self.wa.comm.version, self.wa.comm.profile), ("tiny:3b", "tiny"))
        self.assertEqual(self.client.generated, [{"model": "big:26b", "keep_alive": 0}])

    @mark.req("REQ-RUN-052")
    def test_light_and_full_switch_back_from_tiny_and_unload_it(self):
        """TC-RUN-053 (back): from tiny, /light! and /full! each switch and unload the tiny model once.

        Example: tiny -> run_chat_command("/light!") -> small:12b current, generate(model="tiny:3b", keep_alive=0)
        """
        for command, model in ((self.const.LIGHT_COMMAND, "small:12b"), (self.const.FULL_COMMAND, "big:26b")):
            # Given: MIA on the tiny model
            self.tiny_command()
            self.assertEqual(self.wa.comm.version, "tiny:3b", "the switch to tiny did not happen")
            self.client.generated.clear()
            # When: a user sends /light! or /full!
            self.wa.run_chat_command(command)
            # Then: that model is current and only the tiny model was unloaded
            self.assertEqual(self.wa.comm.version, model, command)
            self.assertEqual(self.client.generated, [{"model": "tiny:3b", "keep_alive": 0}], command)

    @mark.req("REQ-RUN-053")
    def test_tiny_without_a_tiny_model_keeps_the_model(self):
        """TC-RUN-054: without version_tiny, /tiny! says so and changes nothing.

        Example: profiles {full, light} -> run_chat_command("/tiny!") -> "No tiny model configured!", still big:26b, no unload
        """
        # Given: MIA on the full model, no tiny model configured
        del self.wa.comm._profiles["tiny"]
        # When: a user sends /tiny!
        note = self.tiny_command()
        # Then: the plain answer, the model unchanged, nothing unloaded
        self.assertEqual(note, "No tiny model configured!")
        self.assertEqual(self.wa.comm.version, "big:26b")
        self.assertEqual(self.client.generated, [])

    @mark.req("REQ-RUN-054")
    def test_tiny_is_listed_once_and_needs_a_confirmation(self):
        """TC-RUN-055: the command list has one /tiny! with confirm true and a description.

        Example: [c for c in COMMANDS if c["command"] == "/tiny!"] == [{"command": "/tiny!", "description": "...", "confirm": True}]
        """
        # Given: the fixed commands of the chat service
        chat_service = importlib.import_module("MIA.chat_service")
        # When: the /tiny! entries are taken
        found = [c for c in chat_service.COMMANDS if c["command"] == "/tiny!"]
        # Then: exactly one, confirmed like /light! (REQ-RUN-002), with a description of at least one word
        self.assertEqual(len(found), 1)
        self.assertIs(found[0]["confirm"], True)
        self.assertTrue(found[0]["description"].split())

    @mark.req("REQ-RUN-055")
    def test_the_status_names_the_tiny_model(self):
        """TC-RUN-056: after /tiny! the chat status (the header) has model tiny:3b and profile tiny.

        Example: chat_service.status() -> {"model": "tiny:3b", "profile": "tiny", ...}
        """
        # Given: MIA switched to the tiny model
        self.tiny_command()
        # When: the page asks for the status
        status = self.wa.chat_service.status()
        # Then: the header names the tiny model
        self.assertEqual((status["model"], status["profile"]), ("tiny:3b", "tiny"))

    @mark.req("REQ-RUN-057")
    def test_the_run_environment_names_the_tiny_model(self):
        """TC-RUN-057 (record part): the run environment asks digests for version, version_light and version_tiny.

        Example: cfg version=big:26b, version_light=small:12b, version_tiny=tiny:3b -> model_digests(client, ["big:26b", "small:12b", "tiny:3b"])
        """
        wa = self.wa
        asked = []
        saved = (dict(wa.cfg), wa.events_module.model_digests, dict(wa._environment_cache))
        try:
            # Given: a configuration with all three models, digests answered by a recorder
            wa.cfg.update({"version": "big:26b", "version_light": "small:12b", "version_tiny": "tiny:3b"})
            wa.events_module.model_digests = lambda client, names: asked.append(list(names)) or {}
            wa._environment_cache.update(at=0.0, value=None)
            # When: a run records its environment
            wa._run_environment()
            # Then: the three models, in this order, each once
            self.assertEqual(asked, [["big:26b", "small:12b", "tiny:3b"]])
        finally:
            wa.cfg.clear()
            wa.cfg.update(saved[0])
            wa.events_module.model_digests = saved[1]
            wa._environment_cache.clear()
            wa._environment_cache.update(saved[2])

    @mark.req("REQ-RUN-058")
    def test_a_chat_turn_in_tiny_mode_uses_the_tiny_model_and_options(self):
        """TC-RUN-058: after /tiny!, the shared communicator sends a chat turn with the tiny model and its options.

        Example: comm.exchange("hi") -> chat(model="tiny:3b", options={"num_ctx": 4096, "num_gpu": 0, ...})
        """
        # Given: MIA switched to the tiny model
        self.tiny_command()
        self.client.chats.clear()
        # When: a chat turn is sent through the shared communicator
        try:
            self.wa.comm.exchange("hi")
        except Exception:
            pass             # the fake answer is not a full chat answer; only the call matters
        # Then: the first chat call names the tiny model with its options (num_gpu kept)
        self.assertTrue(self.client.chats, "no chat call reached the client")
        self.assertEqual(self.client.chats[0]["model"], "tiny:3b")
        self.assertEqual((self.client.chats[0].get("options") or {}).get("num_gpu"), 0)

    @mark.req("REQ-RUN-059")
    def test_memory_write_follows_tiny_mode(self):
        """TC-RUN-059: memory_write runs on tiny in tiny mode and on the light model in light and full mode.

        Example: tiny -> chat(model="tiny:3b", options={..., "num_gpu": 0}); light -> chat(model="small:12b"); full -> chat(model="small:12b")
        """
        for command, model in (("/tiny!", "tiny:3b"), (self.const.LIGHT_COMMAND, "small:12b"), (self.const.FULL_COMMAND, "small:12b")):
            # Given: MIA switched by the command
            self.wa.run_chat_command(command)
            self.model_client.chats.clear()
            # When: the memory of a plain chat turn is written
            try:
                self.wa.run_memory_skill({"text": "I live in Graz.", "known": ""})
            except Exception:
                pass         # only the model call matters
            # Then: the model call names the model of the mode
            self.assertTrue(self.model_client.chats, command)
            self.assertEqual(self.model_client.chats[0]["model"], model, command)
            # And: in tiny mode the options of the tiny profile come along, so num_gpu 0 keeps it off the GPU (D-811 (1))
            if model == "tiny:3b":
                self.assertEqual((self.model_client.chats[0].get("options") or {}).get("num_gpu"), 0)

    @mark.req("REQ-RUN-060")
    def test_other_skills_keep_their_pinned_model_in_tiny_mode(self):
        """TC-RUN-060: in tiny mode, the skill summarize (profile light) still calls the light model.

        Example: tiny -> core.run("summarize", {...}) -> first chat(model="small:12b")
        """
        # Given: MIA on the tiny model
        self.tiny_command()
        self.assertEqual(self.wa.comm.version, "tiny:3b", "the switch to tiny did not happen")
        self.model_client.chats.clear()
        # When: a skill pinned to the light profile runs
        try:
            self.wa.core.run("summarize", {"text": "MIA is a personal assistant. She runs on local models.", "sentences": 2})
        except Exception:
            pass             # the fake answer may not fit the skill's schema; only the first call matters
        # Then: its first model call names the light model, not the tiny one
        self.assertTrue(self.model_client.chats, "the skill made no model call")
        self.assertEqual(self.model_client.chats[0]["model"], "small:12b")


if __name__ == "__main__":
    unittest.main()
