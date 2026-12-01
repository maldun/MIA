"""Unit tests of context_builder beyond the acceptance tests (G-V4.BUILDER T-02): the reply as text, a reply that does not fit the
schema, the format named in upper case.
Run with: python tests/test_context_builder.py"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import context_builder as cb  # noqa: E402


class Model:
    def __init__(self, message):
        self.message = message

    def chat(self, messages, schema=None, model=None, options=None):
        return {"message": self.message, "model": model}


class Replies(unittest.TestCase):
    def test_a_reply_as_json_text_is_read(self):
        """The real model layer gives the reply as text; it is read as JSON.
        Example: '{"entities": [], "relations": []}' gives the dict."""
        # Given a model answering with JSON text
        reply = {"entities": [{"name": "A", "quote": "A b."}], "relations": []}
        # When the items step asks; Then the dict comes back
        self.assertEqual(cb.ask_items("A b.", Model(json.dumps(reply))), reply)

    def test_a_reply_without_a_required_field_is_bad(self):
        """A proposal without its quote does not fit the schema, so the chunk is refused as bad_reply.
        Example: {"entities": [{"name": "A"}], "relations": []} gives bad_reply."""
        # Given a reply whose entity lacks the quote
        model = Model({"entities": [{"name": "A"}], "relations": []})
        # When the checked list is made
        got = cb.checked("A b.", model, kinds=("items",))
        # Then the chunk is refused bad_reply and nothing is accepted
        self.assertEqual([r["reason"] for r in got["items"]["refused"]], ["bad_reply"])
        self.assertEqual(got["items"]["accepted"], [])


class Reading(unittest.TestCase):
    def test_the_format_ignores_case(self):
        """NOTES.MD is read as Markdown (open question for Verify: REQ-CGB-007 names the endings in lower case).
        Example: read_document("NOTES.MD", b"x")["format"] == "md"."""
        # Given a name in upper case; When it is read; Then its format is md
        self.assertEqual(cb.read_document("NOTES.MD", b"x"), {"text": "x", "format": "md"})


if __name__ == "__main__":
    unittest.main()
