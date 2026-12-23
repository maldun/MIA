"""
No word of MIA's agent in the code of the core's run and harness modules (G-V4.KOKORO.SEAMS T-04, finding 6 / D-961). TC-KOK-006 scans the imports; this reads the
strings and names of the code (not comments or docstrings), so a persona, a skill digest or the behaviour rules cannot come back as a hard-coded kind or key.
A finding that needs an interface of its own is listed in KNOWN: the test fails when one is fixed (remove it there) or when a new one appears.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_core_without_mia_words.py
"""
import ast
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                  # noqa: E402

FILES = (os.path.join("mia_kokoro", "core.py"), os.path.join("mia_kokoro", "harness.py"), os.path.join("mia_kokoro", "common_operations.py"), os.path.join("mia_kokoro", "pipeline_model.py"))   # FOLDER T-19
WORDS = {"persona", "skill_digest", "digest_score", "behaviour", "text_rules", "chat_log", "mia"}
# the two that remain: the harness checks the cases of MIA's `text_rules` kind when it loads a suite, and prints the table of her behaviour rules; both need a hook of
# the agent's parts that the interface IF-407 does not have yet (a finding for the owner, T-04 report)
KNOWN = {("harness.py", "text_rules"), ("harness.py", "behaviour")}


def words_in(path):
    """{(file, word)} of the strings and names of the code; docstrings are left out"""
    with open(path, encoding="utf-8") as fp:
        tree = ast.parse(fp.read())
    docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef)) and n.body
            and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    found = set()
    for node in ast.walk(tree):
        text = node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs else \
            node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else node.arg if isinstance(node, ast.arg) else ""
        found |= {(os.path.basename(path), w) for w in re.findall(r"[a-z_]+", text.lower()) if w in WORDS}
    return found


class CoreWords(unittest.TestCase):
    @mark.req("REQ-KOK-035")
    def test_the_core_names_no_part_of_mia(self):
        """strings and names of core.py, harness.py, common_operations.py and pipeline_model.py hold none of MIA's words, except the known findings"""
        found = set().union(*(words_in(os.path.join(REPO, name)) for name in FILES))
        self.assertEqual(sorted(found - KNOWN), [])
        self.assertEqual(sorted(KNOWN - found), [], "a known finding is gone: remove it from KNOWN")

    @mark.req("REQ-KOK-035")
    def test_the_harness_key_table_names_only_the_core_kinds(self):
        """an agent's kind of suite takes the default key `input`, so the table lists only the core's kinds"""
        import harness
        self.assertEqual(sorted(harness.INPUT_KEY), ["checks", "extraction", "pipeline", "plan", "research", "workflow"])


if __name__ == "__main__":
    unittest.main()
