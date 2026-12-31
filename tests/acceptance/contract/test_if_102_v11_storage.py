"""IF-102 v11 (A-412) and v12 (A-413): what they add to the storage interface, on the mock and on the real provider (files, PostgreSQL). The suite of the earlier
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

    @mark.req("IF-102", "REQ-DB-004")
    @each_provider(IF)
    def test_an_id_too_long_for_a_file_name_is_refused_on_every_backend(self, store):
        """TC-IF-102-014 (A-413): an id of 250 percent-encoded characters is kept, one more is refused with invalid/schema; reading an id no record can have is not_found.
        Example: put("memos", "a" * 251, {"text": "a"}, "anna") -> StorageError("invalid", rule="schema"); get("memos", "\\ud800") -> StorageError("not_found")."""
        # Given: ids of letters (one character each), of colons (three each) and of u umlauts (six each), at the limit and one longer
        pairs = [("a" * 250, "a" * 251), (":" * 83, ":" * 84), ("\u00fc" * 41, "\u00fc" * 42)]
        for kept, refused in pairs:
            with self.subTest(kept=kept[:1]):
                # When the longest id is written, then it is version 1 and reads back
                self.assertEqual(store.put("memos", kept, {"text": "a"}, "anna"), {"version": 1})
                self.assertEqual(store.get("memos", kept)["id"], kept)
                # When one character more is written, then it is refused with the rule schema
                with self.assertRaises(StorageError) as caught:
                    store.put("memos", refused, {"text": "a"}, "anna")
                self.assertEqual((caught.exception.code, caught.exception.rule), ("invalid", "schema"))
        # And only the ids at the limit are stored
        self.assertEqual(store.ids("memos"), sorted(kept for kept, _ in pairs))
        # And no read and no delete of an id no record can have raises anything but not_found
        for record_id in ("a" * 251, "\ud800"):
            for call in (lambda: store.get("memos", record_id), lambda: store.history("memos", record_id), lambda: store.delete("memos", record_id, "anna")):
                with self.assertRaises(StorageError) as caught:
                    call()
                self.assertEqual(caught.exception.code, "not_found")


if __name__ == "__main__":
    unittest.main()
