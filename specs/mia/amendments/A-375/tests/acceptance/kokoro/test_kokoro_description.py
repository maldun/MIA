"""TC-KOK-013: the developer description states the trusted-code property and its examples run as written (G-V4.KOKORO, A-363).
The description is the README of the core's repository; MIA checks the one the installed core carries in its package metadata (A-375), so
that it is the text of the pinned commit. An example is a block fenced as `python`, followed (blank lines between) by a block
fenced as `output` that holds exactly what the example prints. The examples run in their order in one fresh interpreter, as a reader follows them: names carry
over, the import path holds the package mia_kokoro and the standard libraries only, the working folder is empty and no connection can be opened, so a model
in an example is a scripted one. Other blocks (`bash`, `text`, `json`, ...) are not run. Red until FOLDER T-18. Protected after installation.
Run with: python tests/acceptance/kokoro/test_kokoro_description.py"""
import importlib.metadata
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

from markers import mark                              # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PACKAGE = os.path.dirname(importlib.util.find_spec("mia_kokoro").origin)          # the installed core
STATEMENT = "a transform the owner marks trusted runs with the agent's own rights"       # REQ-KOK-043
RUNNER = """
import contextlib, io, json, socket, sys, traceback
def refused(*_args, **_kwargs):
    raise OSError("an example of the description opened a connection")
socket.socket.connect = socket.socket.connect_ex = refused
with open(sys.argv[1], encoding="utf-8") as handle:
    codes = json.load(handle)
sys.path.insert(0, sys.argv[2])
names, printed = {"__name__": "__main__"}, []
for number, code in enumerate(codes, 1):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, "example %d" % number, "exec"), names)
    except Exception:
        printed.append(out.getvalue() + traceback.format_exc(limit=-3))
        break
    printed.append(out.getvalue())
with open(sys.argv[3], "w", encoding="utf-8") as handle:
    json.dump(printed, handle)
"""


def fences(text):
    """(language, content, first line, last line) of every fenced block, and the text's lines"""
    lines, found, open_at = text.split("\n"), [], None
    for number, line in enumerate(lines):
        if not line.lstrip().startswith("```"):
            continue
        if open_at is None:
            open_at, language = number, line.lstrip()[3:].strip().split(" ")[0]
        else:
            found.append((language, "\n".join(lines[open_at + 1:number]), open_at, number))
            open_at = None
    return found, lines


def examples(text):
    """[(code, stated output or None)] of the `python` blocks"""
    blocks, lines = fences(text)
    found = []
    for index, (language, content, _first, last) in enumerate(blocks):
        if language != "python":
            continue
        after = blocks[index + 1] if index + 1 < len(blocks) else None
        stated = after and after[0] == "output" and not "".join(lines[last + 1:after[2]]).strip()
        found.append((content, after[1] if stated else None))
    return found


def plain(output):
    return "\n".join(line.rstrip() for line in output.strip("\n").split("\n"))


def mismatches(text):
    """[(number, stated, printed)] of the examples that do not print what the description states; runs them"""
    found = examples(text)
    work = tempfile.mkdtemp(prefix="kok-013-")
    try:
        shutil.copytree(PACKAGE, os.path.join(work, "path", "mia_kokoro"), ignore=shutil.ignore_patterns("__pycache__"))
        os.mkdir(os.path.join(work, "run"))
        codes, result = os.path.join(work, "codes.json"), os.path.join(work, "printed.json")
        with open(codes, "w", encoding="utf-8") as handle:
            json.dump([code for code, _stated in found], handle)
        done = subprocess.run([sys.executable, "-I", "-c", RUNNER, codes, os.path.join(work, "path"), result], cwd=os.path.join(work, "run"),
                              capture_output=True, text=True, timeout=300)
        if done.returncode != 0 or not os.path.exists(result):
            return [(0, "every example runs", done.stderr[-1000:])]
        with open(result, encoding="utf-8") as handle:
            printed = json.load(handle)
    finally:
        shutil.rmtree(work, True)
    printed += ["(not run)"] * (len(found) - len(printed))
    return [(number, stated, got) for number, ((_code, stated), got) in enumerate(zip(found, printed), 1) if stated is None or plain(stated) != plain(got)]


def trust_chapter(text):
    """the text under every heading that names trust, up to the next heading of the same or a higher level"""
    blocks, lines = fences(text)
    fenced = {number for block in blocks for number in range(block[2], block[3] + 1)}
    chapter, level = [], 0
    for number, line in enumerate(lines):
        heading = None if number in fenced else re.match(r"(#{1,6})\s+(.*)", line)
        if heading and (not level or len(heading.group(1)) <= level):
            level = len(heading.group(1)) if "trust" in heading.group(2).lower() else 0
        if level and number not in fenced:
            chapter.append(line)
    return "\n".join(chapter)


def states_the_property(text):
    words = " ".join(re.sub(r"[*_`>]", "", trust_chapter(text)).replace("\u2019", "'").lower().split())
    return STATEMENT in words


class Description(unittest.TestCase):
    def description(self):
        text = importlib.metadata.metadata("mia-kokoro").get_payload()
        if not text:
            self.fail("the installed core carries no developer description")
        return text

    @mark.req("REQ-KOK-049")
    def test_every_example_prints_what_the_description_states(self):
        """TC-KOK-013 (REQ-KOK-049): every `python` block of the description has an `output` block and prints exactly that, run as written.
        Example: a block `print(1 + 1)` followed by an output block `2` passes; followed by `3`, or by no output block, it does not."""
        # Given: the developer description, with at least one example
        text = self.description()
        self.assertTrue(examples(text), "the description holds no example (a block fenced as python)")
        # When: the examples run as written / Then: each prints what the description states
        self.assertEqual(mismatches(text), [], "(example number, stated output, printed output)")

    @mark.req("REQ-KOK-043")
    def test_the_chapter_on_trust_states_the_property(self):
        """TC-KOK-013 (REQ-KOK-043): a chapter whose heading names trust says that a transform the owner marks trusted runs with the agent's own rights.
        Example: the sentence under "## Trust" passes; the same sentence under another heading does not."""
        self.assertTrue(states_the_property(self.description()), "under a heading that names trust, the description does not say: %s" % STATEMENT)

    @mark.req("REQ-KOK-043", "REQ-KOK-049")
    def test_the_check_sees_a_wrong_description(self):
        """TC-KOK-013 edge (TR-KOKORO-014): a wrong output, a missing output block, a connection and a statement in the wrong chapter are each found.
        Example: of four planted examples, numbers 2, 3 and 4 are reported and number 1 is not."""
        # Given: a description with one right example and three wrong ones, and the statement under another heading
        right = "```python\nimport mia_kokoro\nx = 1\nprint(x + 1)\n```\n\n```output\n2\n```\n"
        wrong = "```python\nprint(x + 1)\n```\n```output\n3\n```\n```python\nprint(x)\n```\nno output block\n" \
                "```python\nimport socket\nsocket.create_connection(('127.0.0.1', 9))\n```\n```output\n```\n"
        misplaced = "## Trust\n\nNothing here.\n\n## Set-up\n\nA transform the owner marks trusted runs with the agent's own rights.\n"
        # When: the check reads it / Then: the three wrong examples are reported and the statement is not accepted outside the chapter on trust
        self.assertEqual([number for number, _stated, _got in mismatches(right + wrong)], [2, 3, 4])
        self.assertFalse(states_the_property(misplaced))
        self.assertTrue(states_the_property("## Trust\n\nA transform the owner marks **trusted** runs with\nthe agent's own rights.\n"))


if __name__ == "__main__":
    unittest.main()
