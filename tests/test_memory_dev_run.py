"""
The model of the memory dev run by pin (G-V4.TINY T-03, INFO-MEM-TINY): `--pin MP-light | MP-tiny` takes model name and digest from the pin table of
eval-spec.md and the options from the configuration key of that profile. No model server (the tool's main is not run).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_memory_dev_run.py
"""
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

SPEC = """# Eval spec
## Model pins
| Pin | Model | Digest | Quantization | Options | Server |
|---|---|---|---|---|---|
| MP-light | small:12b | sha256:aaaaaaaaaaaa1111 | Q4 | num_ctx=8192 | x |
| MP-tiny | tiny:3b | sha256:bbbbbbbbbbbb2222 | Q4 | llm_options_tiny | x |
## Next
| MP-other | not:apin | sha256:cccc | | | |
"""


def load_tool():
    spec = importlib.util.spec_from_file_location("memory_dev_run", os.path.join(REPO, "tools", "memory_dev_run.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PinnedModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.spec = os.path.join(cls.tmp.name, "eval-spec.md")
        with open(cls.spec, "w", encoding="utf-8") as fp:
            fp.write(SPEC)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_each_pin_takes_its_model_digest_and_options(self):
        """MP-light and MP-tiny name their model and digest from the pin table and the options of their profile key.

        Example: MP-tiny -> ("tiny:3b", "sha256:bbbbbbbbbbbb2222", {"num_ctx": 4096, "num_gpu": 0})
        """
        # Given: a configuration with options for both profiles
        cfg = {"version_light": "ignored", "llm_options_light": {"num_ctx": 8192}, "llm_options_tiny": {"num_ctx": 4096, "num_gpu": 0}}
        # When / Then
        self.assertEqual(self.tool.pinned_model(self.spec, "MP-light", cfg), ("small:12b", "sha256:aaaaaaaaaaaa1111", {"num_ctx": 8192}))
        self.assertEqual(self.tool.pinned_model(self.spec, "MP-tiny", cfg), ("tiny:3b", "sha256:bbbbbbbbbbbb2222", {"num_ctx": 4096, "num_gpu": 0}))

    def test_missing_options_are_none(self):
        """A configuration without the profile's options key gives None (the skill's own options still apply).

        Example: MP-tiny, cfg {} -> options None
        """
        self.assertIsNone(self.tool.pinned_model(self.spec, "MP-tiny", {})[2])

    def test_an_unknown_pin_is_refused(self):
        """Only the pins the tool knows a profile for are accepted, and only from the pin table.

        Example: MP-full -> ValueError (no profile key); MP-other outside the table -> ValueError
        """
        for pin in ("MP-full", "MP-other"):
            with self.assertRaises(ValueError, msg=pin):
                self.tool.pinned_model(self.spec, pin, {})

    def test_the_digest_check_compares_prefixes(self):
        """The server's digest matches the pin when one is a prefix of the other, without the sha256: prefix.

        Example: digest_matches("sha256:bbbbbbbbbbbb2222", "bbbbbbbbbbbb2222ffff") -> True; other digest -> False; None -> False
        """
        self.assertTrue(self.tool.digest_matches("sha256:bbbbbbbbbbbb2222", "bbbbbbbbbbbb2222ffff"))
        self.assertFalse(self.tool.digest_matches("sha256:bbbbbbbbbbbb2222", "aaaaaaaaaaaa"))
        self.assertFalse(self.tool.digest_matches("sha256:bbbbbbbbbbbb2222", None))


if __name__ == "__main__":
    unittest.main()
