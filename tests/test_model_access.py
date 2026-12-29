"""
The model access of the core (G-V4.KOKORO.SEAMS T-04; REQ-KOK-020 to 025): chat and usage, a failed call frees the turn, the profiles are one value
(`ModelProfiles`) that MIA's Communicator uses too (D-975, no second table). The model server is a fake client; no server, no model.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_model_access.py
"""
import os
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                                           # noqa: E402
from pipeline_model import ModelProfiles, ModelServerUnreachable, ModelTurns, OllamaModel, TurnClient    # noqa: E402

TABLE = {"full": ("big", {"num_ctx": 8192}), "light": ("small", {"num_ctx": 4096}), "tiny": ("mini", None)}


class FakeClient:
    def __init__(self, reply=None, error=None):
        self.reply, self.error, self.calls, self.generated = reply, error, [], []

    def chat(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.reply if self.reply is not None else {"message": {"content": "hello"}, "prompt_eval_count": 7, "eval_count": 3}

    def generate(self, **kwargs):
        self.generated.append(kwargs)
        return {}


class Chat(unittest.TestCase):
    @mark.req("REQ-KOK-020")
    def test_chat_gives_the_text_and_usage_gives_the_counts(self):
        """REQ-KOK-020: reply "hello": chat gives "hello", chat_with_usage the counts as the server gave them, None when it gave none; a named model is the model of the call."""
        client = FakeClient()
        model = OllamaModel.from_profiles(client, ModelProfiles(TABLE, "light"))
        self.assertEqual(model.chat([{"role": "user", "content": "hi"}]), "hello")
        self.assertEqual(model.chat_with_usage([], model="m1")[1], {"tokens_in": 7, "tokens_out": 3})
        self.assertEqual(client.calls[-1]["model"], "m1")
        client.reply = {"message": {"content": "x"}}
        self.assertEqual(model.chat_with_usage([]), ("x", None))

    @mark.req("REQ-KOK-020")
    def test_a_profile_name_and_options_resolve_as_the_contract_says(self):
        """IF-409 `chat`: `model` wins over `profile`; `current` or none is the current profile; the options of the call override the profile's."""
        client = FakeClient()
        model = OllamaModel.from_profiles(client, ModelProfiles(TABLE, "light"))
        model.chat([], profile="full", options={"temperature": 0})
        self.assertEqual((client.calls[-1]["model"], client.calls[-1]["options"]), ("big", {"num_ctx": 8192, "temperature": 0}))
        model.chat([], profile="current")
        self.assertEqual(client.calls[-1]["model"], "small")
        model.chat([], model="m1", profile="full")
        self.assertEqual(client.calls[-1]["model"], "m1")


class Failures(unittest.TestCase):
    @mark.req("REQ-KOK-021", "REQ-KOK-024")
    def test_an_unreachable_server_is_named_and_the_turn_is_free(self):
        """REQ-KOK-021, 024: ConnectionError gives ModelServerUnreachable; any other failure passes through; after either the turn is free and nobody waits."""
        for error, expected in ((ConnectionError("down"), ModelServerUnreachable), (RuntimeError("bug"), RuntimeError)):
            turns = ModelTurns()
            model = OllamaModel.from_profiles(TurnClient(FakeClient(error=error), turns, "chat"), ModelProfiles(TABLE))
            with self.assertRaises(expected):
                model.chat([])
            # another thread takes the turn: the holder's own call would pass a turn that was never freed (it does not wait for itself)
            taken = []
            other = threading.Thread(target=lambda: (turns.acquire("chat"), taken.append(1), turns.release()), daemon=True)
            other.start()
            other.join(2)
            self.assertEqual(taken, [1], "the turn was not freed after %s" % type(error).__name__)
            self.assertEqual(turns.waiting(), {"chat": 0, "background": 0})


class Profiles(unittest.TestCase):
    @mark.req("REQ-KOK-023", "REQ-KOK-025")
    def test_lookup_current_and_switch(self):
        """REQ-KOK-023, 025: lookup of nope is None; switch("nope") raises ValueError and current is unchanged; switch("full") makes current the full profile."""
        profiles = ModelProfiles(TABLE, "light")
        self.assertIsNone(profiles.lookup("nope"))
        with self.assertRaises(ValueError):
            profiles.switch("nope")
        self.assertEqual(profiles.current(), TABLE["light"])
        profiles.switch("full")
        self.assertEqual(profiles.current(), profiles.lookup("full"))

    @mark.req("REQ-KOK-023")
    def test_the_table_comes_from_the_settings(self):
        """the settings `version`, `version_light`, `version_tiny` with their options, and `default_profile` (a missing one is the full model)"""
        profiles = ModelProfiles.from_settings({"version": "big", "llm_options": {"a": 1}, "version_tiny": "mini", "default_profile": "tiny"})
        self.assertEqual((profiles.lookup("full"), profiles.lookup("light"), profiles.current()), (("big", {"a": 1}), None, ("mini", None)))


class MiaChat(unittest.TestCase):
    """D-975: MIA's Communicator holds a ModelProfiles value; there is no second table, and what she sends stays as it was"""

    def communicator(self, **settings):
        import communicator
        folder = tempfile.mkdtemp()
        comm = communicator.Communicator(history_file=os.path.join(folder, "m.json"), long_time_history_file=os.path.join(folder, "l.json"),
                                         version="big", llm_options={"num_ctx": 8192}, version_light="small", llm_options_light={"num_ctx": 4096}, **settings)
        comm.client = FakeClient()
        return comm

    @mark.req("REQ-KOK-023")
    def test_the_communicator_reads_one_table(self):
        """the table of the Communicator is a ModelProfiles; version, llm_options and the old `_profiles` are views of it"""
        comm = self.communicator(default_profile="light")
        self.assertIsInstance(comm.model_profiles, ModelProfiles)
        self.assertIs(comm._profiles, comm.model_profiles.profiles)
        self.assertEqual((comm.version, comm.llm_options, comm.profile), ("small", {"num_ctx": 4096}, "light"))
        self.assertEqual((comm.version, comm.llm_options), comm.model_profiles.current())

    @mark.req("REQ-KOK-023", "REQ-KOK-025")
    def test_a_switch_of_the_communicator_is_a_switch_of_the_value_and_unloads_the_old_model(self):
        """set_profile("light"): the value's current is the light profile, the old model is unloaded once; an unknown profile is False, changes nothing and unloads nothing"""
        comm = self.communicator()
        model = OllamaModel.from_profiles(comm.client, comm.model_profiles)
        self.assertTrue(comm.set_profile("light"))
        self.assertEqual((comm.model_profiles.profile, comm.version), ("light", "small"))
        self.assertEqual(comm.client.generated, [{"model": "big", "keep_alive": 0}])
        model.chat([])                              # a model built on the value follows the switch at its next call
        self.assertEqual(comm.client.calls[-1]["model"], "small")
        self.assertFalse(comm.set_profile("nope"))
        self.assertEqual((comm.profile, comm.version, len(comm.client.generated)), ("light", "small", 1))

    @mark.req("REQ-KOK-023")
    def test_a_test_may_still_set_the_current_choice_by_hand(self):
        """tests build a Communicator without __init__ and assign `_profiles`, `version`, `llm_options`, `profile` (also in that order, also to restore them): the table stays the
        one source for the profile, a version given by hand counts until the next switch"""
        import communicator
        comm = communicator.Communicator.__new__(communicator.Communicator)
        comm._profiles = dict(TABLE)
        comm.version, comm.llm_options, comm.profile = "big", {"num_ctx": 8192}, "full"
        self.assertEqual((comm.version, comm.llm_options, comm.model_profiles.current()), ("big", {"num_ctx": 8192}, TABLE["full"]))
        comm.version = "m"
        self.assertEqual((comm.version, comm.llm_options), ("m", {"num_ctx": 8192}))
        comm.profile = "light"
        self.assertEqual((comm.version, comm.llm_options), TABLE["light"])
        self.assertEqual(TABLE["full"], ("big", {"num_ctx": 8192}))          # the table was not rewritten by the hand-set version
        del comm._profiles["tiny"]
        self.assertNotIn("tiny", comm.model_profiles.profiles)


if __name__ == "__main__":
    unittest.main()
