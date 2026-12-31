"""
Per-machine settings of the stack (owner's remark 2026-10-29): deploy/setup_cfg.compose.json is tracked and is the same everywhere; what belongs to one machine (the login, for example) goes into
setup_cfg.local.json next to it, which is NOT in git and wins over the tracked file key by key. config.load(path) reads both. Run: python tests/test_config_local.py
"""
import json
import os
import sys
import tempfile
import unittest
import urllib.parse

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import config  # noqa: E402


class ReaderSeconds(unittest.TestCase):
    """REQ-CTQ-056 beyond the acceptance case: absent is fine, a bool is not a number, the local file is checked too"""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.main = os.path.join(self.tmp.name, "setup_cfg.json")

    def write(self, path, doc):
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(doc, fp)

    def test_an_absent_option_loads(self):
        self.write(self.main, {"port": 1})
        self.assertNotIn("reader_docling_seconds", config.load(self.main))

    def test_a_bool_and_null_are_refused(self):
        for bad in (True, False, None):
            self.write(self.main, {"reader_docling_seconds": bad})
            with self.assertRaises(ValueError, msg=repr(bad)):
                config.load(self.main)

    def test_a_bad_value_in_the_local_file_stops_the_load(self):
        self.write(self.main, {"reader_docling_seconds": 120})
        self.write(os.path.join(self.tmp.name, "setup_cfg.local.json"), {"reader_docling_seconds": 3})
        with self.assertRaises(ValueError):
            config.load(self.main)


class GraphLimits(unittest.TestCase):
    """REQ-API-111: char_limit_ctx_name and graph_id_max_chars are whole numbers of at least 10; absent is fine (the defaults apply); the local file is checked too"""
    OPTIONS = ("char_limit_ctx_name", "graph_id_max_chars")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.main = os.path.join(self.tmp.name, "setup_cfg.json")

    def write(self, path, doc):
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(doc, fp)

    def test_absent_and_the_lowest_value_load(self):
        self.write(self.main, {"port": 1})
        config.load(self.main)
        for option in self.OPTIONS:
            self.write(self.main, {option: 10})
            self.assertEqual(config.load(self.main)[option], 10)

    def test_a_wrong_value_stops_the_load_and_names_the_option(self):
        for option in self.OPTIONS:
            for bad in (9, 0, -1, 2.5, "many", True, False, None):
                self.write(self.main, {option: bad})
                with self.assertRaises(ValueError, msg="%s=%r" % (option, bad)) as caught:
                    config.load(self.main)
                self.assertIn(option, str(caught.exception))

    def test_the_id_limit_ends_where_a_file_name_does(self):
        """REQ-API-111 (A-412): Example: 80 loads, 81 stops the load; the label limit has no such end. 80 colons are 240 characters of a file name, and
        "%2F", a version of 7 digits and ".json" make the 255 of the record of changes; above it the record was lost without a word."""
        self.write(self.main, {"graph_id_max_chars": 80, "char_limit_ctx_name": 5000})
        config.load(self.main)
        self.assertEqual(len(urllib.parse.quote(":" * 80 + "/9999999", safe="") + ".json"), 255)
        self.write(self.main, {"graph_id_max_chars": 81})
        with self.assertRaisesRegex(ValueError, "graph_id_max_chars must be a whole number from 10 to 80"):
            config.load(self.main)

    def test_a_bad_value_in_the_local_file_stops_the_load(self):
        self.write(self.main, {"graph_id_max_chars": 64})
        self.write(os.path.join(self.tmp.name, "setup_cfg.local.json"), {"graph_id_max_chars": 3})
        with self.assertRaises(ValueError):
            config.load(self.main)


class LocalOverlay(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.main = os.path.join(self.tmp.name, "setup_cfg.json")
        self.local = os.path.join(self.tmp.name, "setup_cfg.local.json")
        self.write(self.main, {"accounts_enabled": False, "port": 8585, "public_hosts": [], "nested": {"a": 1}})

    def write(self, path, doc):
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(doc, fp)

    def test_without_a_local_file_the_configuration_is_the_main_file(self):
        self.assertEqual(config.load(self.main), {"accounts_enabled": False, "port": 8585, "public_hosts": [], "nested": {"a": 1}})

    def test_the_local_file_wins_key_by_key_and_the_other_keys_stay(self):
        self.write(self.local, {"accounts_enabled": True, "public_hosts": ["mia.example"]})
        found = config.load(self.main)
        self.assertEqual((found["accounts_enabled"], found["public_hosts"], found["port"]), (True, ["mia.example"], 8585))

    def test_an_object_in_the_local_file_replaces_the_whole_object(self):
        self.write(self.local, {"nested": {"b": 2}})
        self.assertEqual(config.load(self.main)["nested"], {"b": 2})                      # shallow: what the file says is what holds, no hidden mixing

    def test_an_empty_local_file_changes_nothing_and_a_broken_one_is_named(self):
        self.write(self.local, {})
        self.assertEqual(config.load(self.main)["port"], 8585)
        with open(self.local, "w", encoding="utf-8") as fp:
            fp.write("{ not json")
        with self.assertRaises(ValueError) as caught:
            config.load(self.main)
        self.assertIn("setup_cfg.local.json", str(caught.exception))                      # a typo in the override must not be ignored silently
        with open(self.local, "w", encoding="utf-8") as fp:
            fp.write("[1, 2]")
        with self.assertRaises(ValueError):
            config.load(self.main)

    def test_set_local_writes_the_key_and_keeps_the_others(self):
        self.write(self.local, {"public_hosts": ["mia.example"]})
        config.set_local(self.main, "accounts_enabled", True)
        with open(self.local, encoding="utf-8") as fp:
            self.assertEqual(json.load(fp), {"public_hosts": ["mia.example"], "accounts_enabled": True})
        config.set_local(self.main, "accounts_enabled", True)                              # idempotent
        self.assertTrue(config.load(self.main)["accounts_enabled"])
        os.remove(self.local)
        config.set_local(self.main, "accounts_enabled", True)                              # the file is made when it is missing
        self.assertTrue(os.path.exists(self.local))


if __name__ == "__main__":
    unittest.main()
