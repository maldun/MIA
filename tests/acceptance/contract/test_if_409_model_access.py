"""IF-409 model access of the core (agent to core): the contract suite runs against the scripted mock (stage 1) and the real access (stage 2, skipped until
G-V4.KOKORO.SEAMS builds it). Protected after the Plan gate (A-321). Run with: python tests/acceptance/contract/test_if_409_model_access.py"""
import os
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider         # noqa: E402
from markers import mark                             # noqa: E402

from if_409_model_access import ModelServerUnreachable         # noqa: E402

IF = "IF-409"


def _wait(condition, seconds=3.0):
    end = time.time() + seconds
    while time.time() < end:
        if condition():
            return True
        time.sleep(0.01)
    return False


@contract
class ModelAccessContract(unittest.TestCase):
    @mark.req("IF-409", "REQ-KOK-020")
    @each_provider(IF)
    def test_chat_gives_the_text_and_usage_counts(self, model):
        """TC-IF-409-01 golden 1: chat gives the scripted text; chat_with_usage adds the token counts; a named model wins over the profile.
        Example: replies ["hello"]; chat gives "hello"; usage has tokens_in and tokens_out; model="m1" is the model of the call."""
        # Given: a scripted reply / When: chat and chat_with_usage are called / Then: text, counts and the named model
        model.replies = ["hello"]
        self.assertEqual(model.chat([{"role": "user", "content": "hi"}]), "hello")
        text, usage = model.chat_with_usage([{"role": "user", "content": "hi"}], model="m1")
        self.assertEqual(text, "hello")
        self.assertEqual(sorted(usage), ["tokens_in", "tokens_out"])
        self.assertEqual(model.calls[-1]["model"], "m1")

    @mark.req("IF-409", "REQ-KOK-021", "REQ-KOK-024")
    @each_provider(IF)
    def test_an_unreachable_server_is_named_and_the_next_turn_is_served(self, model):
        """TC-IF-409-02 golden 2: ModelServerUnreachable carries the plain sentence; the turn is released, so the next caller is served.
        Example: after the failure, acquire and release of "chat" return at once."""
        # Given: a server that does not answer / When: a call is made / Then: the plain sentence, and the turn is free again
        model.unreachable = True
        with self.assertRaises(ModelServerUnreachable) as caught:
            model.chat([{"role": "user", "content": "hi"}])
        self.assertIn("brain", str(caught.exception))
        # the turn must be free for ANOTHER thread: a holder does not wait for itself, so the same thread would pass even with a turn the failed call kept
        served = []
        other = threading.Thread(target=lambda: (model.turns.acquire("chat"), model.turns.release(), served.append(True)))
        other.start()
        other.join(2)
        self.assertEqual(served, [True])
        self.assertEqual(model.turns.waiting(), {"chat": 0, "background": 0})

    @mark.req("IF-409", "REQ-KOK-022")
    @each_provider(IF)
    def test_a_chat_call_is_served_before_background_calls(self, model):
        """TC-IF-409-03 golden 3: while one call holds the turn, a background call waits first and a chat call second; the chat call is served first.
        Example: holder; background b1 queued, then chat c1 queued; on release the order is c1, b1."""
        order, queued = [], threading.Event()

        def call(kind):
            model.turns.acquire(kind)
            order.append(kind)
            model.turns.release()
        model.turns.acquire("background")           # the holder
        threads = [threading.Thread(target=call, args=("background",)), threading.Thread(target=call, args=("chat",))]
        threads[0].start()
        self.assertTrue(_wait(lambda: model.turns.waiting()["background"] == 1))
        threads[1].start()
        self.assertTrue(_wait(lambda: model.turns.waiting()["chat"] == 1))
        model.turns.release()
        for t in threads:
            t.join(3)
        self.assertEqual(order, ["chat", "background"])

    @mark.req("IF-409", "REQ-KOK-023", "REQ-KOK-025")
    @each_provider(IF)
    def test_profiles_lookup_current_and_switch(self, model):
        """TC-IF-409-04: lookup gives (model, options) or None; switch changes current; an unknown profile is a ValueError and changes nothing.
        Example: switch("full") makes current() the full model; switch("nope") raises and current() stays full."""
        # Given: the profiles of the settings / When: an unknown one is looked up, then switched to / Then: None, a ValueError, current unchanged
        self.assertIsNone(model.profiles.lookup("nope"))
        model.profiles.switch("full")
        self.assertEqual(model.profiles.current(), model.profiles.lookup("full"))
        with self.assertRaises(ValueError):
            model.profiles.switch("nope")
        self.assertEqual(model.profiles.current(), model.profiles.lookup("full"))


if __name__ == "__main__":
    unittest.main()
