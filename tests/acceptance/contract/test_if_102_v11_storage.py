"""IF-102 v11 (A-412): what v11 adds to the storage interface, on the mock and on the real provider (files, PostgreSQL). The suite of the earlier
versions, test_if_102_storage.py, is unchanged and keeps passing (TC-GTB-045 compares it with goal/v4).
Protected after the Plan gate. Run with: python tests/acceptance/contract/test_if_102_v11_storage.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HELPERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers")
sys.path.insert(0, HELPERS)

from contract import contract, each_provider  # noqa: E402
from markers import mark                      # noqa: E402
from errors import StorageError               # noqa: E402

IF = "IF-102"


@contract
class StorageV11(unittest.TestCase):
    @mark.req("IF-102", "REQ-DB-004")
    @each_provider(IF)
    def test_a_lone_surrogate_is_refused_and_a_whole_character_kept(self, store):
        """TC-IF-102-013 (A-412): half a surrogate pair in a text, a key or the id is refused with invalid/schema; a whole character beyond U+FFFF is kept.
        Example: put("memos", "m", {"text": "a\\ud800b"}, "anna") -> StorageError("invalid", rule="schema"), ids("memos") stays []; {"text": "\\U0001f600"} -> version 1."""
        # Given: a lone surrogate in a text, deep in the document, in a key and in the id
        calls = [lambda: store.put("memos", "m", {"text": "a\ud800b"}, "anna"), lambda: store.put("memos", "m", {"text": "a", "n": [{"x": "\udfff"}]}, "anna"),
                 lambda: store.put("memos", "m", {"text": "a", "\udc00": 1}, "anna"), lambda: store.put("memos", "\ud800", {"text": "a"}, "anna")]
        # When / Then: each is refused with the rule schema, and nothing is stored
        for call in calls:
            with self.assertRaises(StorageError) as caught:
                call()
            self.assertEqual((caught.exception.code, caught.exception.rule), ("invalid", "schema"))
        self.assertEqual(store.ids("memos"), [])
        # And a whole character beyond U+FFFF is no lone surrogate
        self.assertEqual(store.put("memos", "m", {"text": "\U0001f600 \u00e4"}, "anna"), {"version": 1})
        self.assertEqual(store.get("memos", "m")["doc"], {"text": "\U0001f600 \u00e4"})


if __name__ == "__main__":
    unittest.main()
