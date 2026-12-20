"""Skill files (skill_store.py, ui/REQUIREMENTS_CORE.md 3): the front matter, the sections, the store that reloads changed files.
Characterization tests written before the module moved to the quality standard (G-V4.KOKORO.FOLDER T-12). Run with: python tests/test_skill_store.py"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skill_store import DEFAULT_BUDGET, SkillError, SkillStore, load_skill, parse_skill      # noqa: E402

TEXT = """---
name: demo
pipeline: demo.single
version: 3
triggers: [hello, hi]
tools: [web_search]
budget: {steps: 7}
model: {profile: light}
personal: true
---
## prompts
### plan
Think about {{question}}.
### answer
Say it.

## schemas
### verdict
```json
{"type": "object", "properties": {"ok": {"type": "boolean"}}}
```

## lines
### plan
- planning now
* thinking hard
not a bullet

## examples
### plan
Q: 1+1 A: 2
"""


def with_front(front, body=""):
    return "---\n%s\n---\n%s" % (front, body)


class ParseSkill(unittest.TestCase):
    def test_a_full_file_gives_settings_and_every_section(self):
        """Example: front matter name/pipeline/version and the four sections -> prompts, schemas, lines, examples as dicts, defaults filled."""
        # Given: a skill text with every section
        # When: it is parsed
        skill = parse_skill(TEXT, "demo.md")
        # Then: settings are read and defaults filled
        self.assertEqual((skill["name"], skill["pipeline"], skill["version"], skill["path"]), ("demo", "demo.single", 3, "demo.md"))
        self.assertEqual((skill["triggers"], skill["tools"], skill["model"], skill["personal"], skill["status_block"]), (["hello", "hi"], ["web_search"], {"profile": "light"}, True, True))
        self.assertEqual(skill["budget"], {"steps": 7, "seconds": DEFAULT_BUDGET["seconds"]})
        # And: the texts of the sections
        self.assertEqual(skill["prompts"], {"plan": "Think about {{question}}.", "answer": "Say it."})
        self.assertEqual(skill["examples"], {"plan": "Q: 1+1 A: 2"})
        self.assertEqual(skill["lines"], {"plan": ["planning now", "thinking hard"]})
        self.assertEqual(skill["schemas"]["verdict"]["properties"]["ok"], {"type": "boolean"})

    def test_a_minimal_file_gets_the_defaults(self):
        """Example: only name and pipeline -> version 1, no triggers or tools, the default budget, no model, a status block, not personal."""
        skill = parse_skill(with_front("name: tiny\npipeline: p"), "t.md")
        self.assertEqual((skill["version"], skill["triggers"], skill["tools"], skill["model"], skill["personal"], skill["status_block"]), (1, [], [], {}, False, True))
        self.assertEqual(skill["budget"], DEFAULT_BUDGET)
        self.assertEqual((skill["prompts"], skill["examples"], skill["lines"], skill["schemas"]), ({}, {}, {}, {}))

    def test_headings_inside_a_fenced_block_are_text(self):
        """Example: a `## x` line inside a ``` fence of a prompt stays part of the prompt."""
        body = "## prompts\n### plan\nbefore\n```\n## not a section\n### not a part\n```\nafter\n"
        skill = parse_skill(with_front("name: f\npipeline: p", body), "f.md")
        self.assertEqual(list(skill["prompts"]), ["plan"])
        self.assertIn("## not a section", skill["prompts"]["plan"])
        self.assertTrue(skill["prompts"]["plan"].endswith("after"))

    def test_broken_files_raise_a_skill_error_naming_the_path(self):
        """Example: no front matter, bad YAML, a missing name or pipeline, a bad name, a schema without a block, a schema with bad JSON."""
        cases = {
            "no front matter": "just text",
            "not valid YAML": with_front("name: [unclosed\npipeline: p"),
            "needs 'name' and 'pipeline'": with_front("name: x"),
            "front matter needs": with_front("- a list"),
            "lower case letters": with_front("name: Bad-Name\npipeline: p"),
            "needs a fenced json block": with_front("name: x\npipeline: p", "## schemas\n### s\nplain\n"),
            "is not valid JSON": with_front("name: x\npipeline: p", "## schemas\n### s\n```json\n{oops\n```\n"),
        }
        for word, text in cases.items():
            with self.assertRaises(SkillError, msg=word) as caught:
                parse_skill(text, "broken.md")
            self.assertIn("broken.md", str(caught.exception), word)


class Store(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="skill-store-")
        self.addCleanup(shutil.rmtree, self.folder, True)

    def write(self, name, text, stamp=None):
        path = os.path.join(self.folder, name)
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(text)
        if stamp:
            os.utime(path, ns=(stamp, stamp))
        return path

    def test_load_skill_reads_a_file(self):
        """Example: load_skill(path) -> the parsed skill with that path."""
        path = self.write("demo.md", TEXT)
        self.assertEqual(load_skill(path)["path"], path)

    def test_the_store_lists_good_files_and_remembers_broken_ones(self):
        """Example: demo.md good, bad.md broken, notes.txt ignored -> names ["demo"], errors holds bad.md only."""
        good = self.write("demo.md", TEXT)
        bad = self.write("bad.md", "nothing")
        self.write("notes.txt", "ignored")
        store = SkillStore(self.folder)
        self.assertEqual(store.names(), ["demo"])
        self.assertEqual(list(store.errors), [bad])
        self.assertEqual(store.get("demo")["path"], good)
        self.assertIsNone(store.get("missing"))

    def test_a_missing_folder_is_an_empty_store(self):
        """Example: SkillStore("<no such folder>") -> no skills, no errors, reload False."""
        store = SkillStore(os.path.join(self.folder, "nope"))
        self.assertEqual((store.names(), store.errors, store.reload()), ([], {}, False))

    def test_reload_sees_changed_new_and_removed_files(self):
        """Example: edit demo.md (new version), add other.md, delete demo.md -> reload True each time, then False when nothing changed."""
        path = self.write("demo.md", TEXT, stamp=1_000_000_000)
        store = SkillStore(self.folder)
        self.assertFalse(store.reload())
        self.write("demo.md", TEXT.replace("version: 3", "version: 4"), stamp=2_000_000_000)
        self.assertTrue(store.reload())
        self.assertEqual(store.get("demo")["version"], 4)
        self.write("other.md", TEXT.replace("name: demo", "name: other"))
        self.assertTrue(store.reload())
        self.assertEqual(store.names(), ["demo", "other"])
        os.remove(path)
        self.assertTrue(store.reload())
        self.assertEqual(store.names(), ["other"])

    def test_a_file_that_becomes_broken_drops_its_skill_and_a_fixed_one_clears_the_error(self):
        """Example: demo.md edited into nonsense -> no skill demo, an error; edited back -> the skill again, no error."""
        path = self.write("demo.md", TEXT, stamp=1_000_000_000)
        store = SkillStore(self.folder)
        self.write("demo.md", "broken", stamp=2_000_000_000)
        store.reload()
        self.assertEqual((store.names(), list(store.errors)), ([], [path]))
        self.write("demo.md", TEXT, stamp=3_000_000_000)
        store.reload()
        self.assertEqual((store.names(), store.errors), (["demo"], {}))


if __name__ == "__main__":
    unittest.main()
