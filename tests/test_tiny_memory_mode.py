"""
memory_write in tiny mode, the agent's unit tests of G-V4.TINY T-02 (REQ-RUN-059, REQ-RUN-060): the tiny profile reaches only the memory_write run;
the next skill run and a skill run in tiny mode keep their pinned profile. Fake clients only (TR-TINY-001), web_app from a temporary copy (TR-TINY-002).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_tiny_memory_mode.py
"""
import importlib
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("MIA_TEST", "1")

import checkout_copy  # noqa: E402  (MIA from a temporary copy: nothing is written into the checkout, D-169)
checkout_copy.use()

FULL, LIGHT, TINY = ("big:26b", {"num_ctx": 8192}), ("small:12b", {"num_ctx": 8192}), ("tiny:3b", {"num_ctx": 4096, "num_gpu": 0})


class ChatRecorder:
    """an Ollama client that records chat and generate; chat answers an empty memory list"""

    def __init__(self):
        self.chats, self.generated = [], []

    def chat(self, **kwargs):
        self.chats.append(kwargs)
        return {"message": {"content": json.dumps({"records": []})}, "prompt_eval_count": 1, "eval_count": 1}

    def generate(self, **kwargs):
        self.generated.append(kwargs)
        return {}


class TinyMemoryMode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wa = importlib.import_module("MIA.web_app")

    def setUp(self):
        wa = self.wa
        self.saved = (wa.comm.client, dict(wa.comm._profiles), wa.comm.version, wa.comm.llm_options, wa.comm.profile, wa.pipeline_model.client)
        wa.comm.client = ChatRecorder()
        wa.comm._profiles = {"full": FULL, "light": LIGHT, "tiny": TINY}
        wa.comm.version, wa.comm.llm_options, wa.comm.profile = FULL[0], FULL[1], "full"
        self.model = ChatRecorder()
        wa.pipeline_model.client = self.model

    def tearDown(self):
        wa = self.wa
        wa.comm.client, wa.comm._profiles, wa.comm.version, wa.comm.llm_options, wa.comm.profile, wa.pipeline_model.client = self.saved

    def first_model_of(self, task, inputs):
        self.model.chats.clear()
        try:
            self.wa.core.run(task, inputs)
        except Exception:
            pass                     # the fake answer may not fit the schema; only the first call matters
        self.assertTrue(self.model.chats, task + " made no model call")
        return self.model.chats[0]["model"]

    def test_a_skill_in_tiny_mode_keeps_its_profile(self):
        """REQ-RUN-060: summarize (profile light) with all its inputs calls the light model in tiny mode.

        Example: tiny -> core.run("summarize", {"text": ..., "sentences": 2}) -> chat(model="small:12b")
        """
        # Given: MIA on the tiny model
        self.wa.run_chat_command("/tiny!")
        # When / Then: a light skill runs on the light model
        self.assertEqual(self.first_model_of("summarize", {"text": "MIA is a personal assistant.", "sentences": 2}), "small:12b")

    def test_the_tiny_memory_run_does_not_leak_into_the_next_run(self):
        """REQ-RUN-059, REQ-RUN-060: after memory_write ran on tiny, the next summarize in the same thread is on light again.

        Example: tiny -> run_memory_skill(...) on tiny:3b, then core.run("summarize", ...) on small:12b
        """
        # Given: MIA on the tiny model, memory written on it
        self.wa.run_chat_command("/tiny!")
        self.model.chats.clear()
        self.wa.run_memory_skill({"text": "I live in Graz.", "known": ""})
        self.assertEqual(self.model.chats[0]["model"], "tiny:3b")
        # When / Then: the next skill run keeps its pinned profile
        self.assertEqual(self.first_model_of("summarize", {"text": "MIA is a personal assistant.", "sentences": 2}), "small:12b")

    def test_a_failing_memory_run_does_not_leak_either(self):
        """REQ-RUN-060: memory_write that raises still restores the profiles for the next run.

        Example: tiny -> run_memory_skill with a model that raises -> RuntimeError; then summarize on small:12b
        """
        # Given: MIA on the tiny model and a model server that fails once
        self.wa.run_chat_command("/tiny!")
        failing = ChatRecorder()
        failing.chat = lambda **kwargs: (_ for _ in ()).throw(ConnectionError("down"))
        self.wa.pipeline_model.client = failing
        # When: memory_write fails
        with self.assertRaises(Exception):
            self.wa.run_memory_skill({"text": "I live in Graz.", "known": ""})
        # Then: the next skill run is on its own profile
        self.wa.pipeline_model.client = self.model
        self.assertEqual(self.first_model_of("summarize", {"text": "MIA is a personal assistant.", "sentences": 2}), "small:12b")

    def test_in_light_mode_memory_stays_on_light(self):
        """REQ-RUN-059: in light mode memory_write calls the light model with the light options (no num_gpu).

        Example: light -> run_memory_skill(...) -> chat(model="small:12b", options without num_gpu)
        """
        # Given: MIA on the light model
        self.wa.run_chat_command("/light!")
        # When
        self.wa.run_memory_skill({"text": "I live in Graz.", "known": ""})
        # Then
        self.assertEqual(self.model.chats[0]["model"], "small:12b")
        self.assertNotIn("num_gpu", self.model.chats[0].get("options") or {})


if __name__ == "__main__":
    unittest.main()
