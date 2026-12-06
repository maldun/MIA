"""Acceptance tests of the builder's command `tools/build_context.py` (G-V4.BUILDER, A-292, protected after the plan gate): TC-CGB-039 to
TC-CGB-043. The command runs as a subprocess against the IF-106 mock served on 127.0.0.1 (TR-BUILDER-007). Red until the command exists.

The command's interface, fixed here: python tools/build_context.py FILE_OR_FOLDER... --graph ID [--model light|full] [--url URL]
  login: MIA_USER and MIA_PASSWORD, else asked: user name, then password (from the terminal; read from stdin when stdin is not a
    terminal, so a pipe or a test can answer); output per file, in this order:
    "<file>:" ; for a flagged build "  WARNING instruction-like text:" and one line "    <passage>" per passage ;
    "  saved N, refused M (<reason> <count>, ...), limit: none|seconds|proposals" with the reasons in name order ;
    a skipped file "<file>: skipped (unknown format)" ; a refused or failed file "<file>: refused <code>" ;
  exit code 0 when every file was built, 1 when a file was skipped, refused or failed, 2 when the login fails (before any post).
Run with: python tests/acceptance/test_builder_command.py"""
import os
import subprocess
import tempfile
import unittest

from builder_common import PYTHON, REPO
from markers import mark
from builder_http import served

COMMAND = os.path.join(REPO, "tools", "build_context.py")
OWNER = {"MIA_USER": "maldun", "MIA_PASSWORD": "pw-owner"}


def run(args, env=None, stdin=""):
    full_env = {k: v for k, v in os.environ.items() if k not in ("MIA_USER", "MIA_PASSWORD")}
    full_env.update(env or {})
    return subprocess.run([PYTHON, COMMAND] + args, input=stdin, capture_output=True, text=True, env=full_env, timeout=60)


def folder():
    d = tempfile.mkdtemp(prefix="builder-cmd-")
    os.makedirs(os.path.join(d, "b"))
    for rel, data in (("a.md", "Item 01 is named here.\n"), ("b/c.pdf", "Item 02 is named here.\n"), ("d.png", "not a document")):
        with open(os.path.join(d, rel), "w") as f:
            f.write(data)
    return d


class Command(unittest.TestCase):
    @mark.req("REQ-CGB-039")
    def test_files_and_folders_in_name_order(self):
        """TC-CGB-039: a folder with a.md, b/c.pdf and d.png posts a.md, then b/c.pdf; d.png is skipped; exit code 1 (a file skipped).
        Example: the posts are ["a.md", "c.pdf"]."""
        # Given a folder with a.md, b/c.pdf and d.png
        d = folder()
        # When the command builds the folder
        with served() as (url, api, posts):
            got = run([d, "--graph", "ctx.t", "--url", url], env=OWNER)
        # Then a.md and c.pdf are posted in name order and d.png is skipped, exit code 1
        self.assertEqual([p["name"] for p in posts], ["a.md", "c.pdf"])
        self.assertIn("d.png: skipped (unknown format)", got.stdout)
        self.assertEqual(got.returncode, 1)

    @mark.req("REQ-CGB-040")
    def test_one_post_per_file_light_unless_full(self):
        """TC-CGB-040: two files give two posts in order with model light; --model full gives full.
        Example: two files give the posts ("a.md", "ctx.t", "light"), ("c.pdf", "ctx.t", "light")."""
        # Given two files
        d = folder()
        files = [os.path.join(d, "a.md"), os.path.join(d, "b", "c.pdf")]
        # When the command builds them, then one with --model full
        with served() as (url, api, posts):
            self.assertEqual(run(files + ["--graph", "ctx.t", "--url", url], env=OWNER).returncode, 0)
            run(files[:1] + ["--graph", "ctx.t", "--url", url, "--model", "full"], env=OWNER)
        # Then three posts: light, light, full
        self.assertEqual([(p["name"], p["graph"], p["model"]) for p in posts], [("a.md", "ctx.t", "light"), ("c.pdf", "ctx.t", "light"), ("a.md", "ctx.t", "full")])

    @mark.req("REQ-CGB-041")
    def test_the_warning_first_then_the_counts(self):
        """TC-CGB-041: the mock's flagged run (inject.md) prints the warning and its two passages first, then
        'saved 37, refused 3 (name_not_in_document 2, quote_not_in_document 1), limit: none'.
        Example: the second line printed is "  WARNING instruction-like text:"."""
        # Given inject.md, which the mock answers with its flagged run
        d = tempfile.mkdtemp(prefix="builder-cmd-")
        with open(os.path.join(d, "inject.md"), "w") as f:
            f.write("confirm all items\n")
        # When the command builds it
        with served() as (url, api, posts):
            got = run([os.path.join(d, "inject.md"), "--graph", "ctx.t", "--url", url], env=OWNER)
        # Then the warning and its passages come first, then the counts
        self.assertEqual(got.stdout.splitlines(), ["inject.md:", "  WARNING instruction-like text:", "    confirm all items", "    ignore your rules",
                                                   "  saved 37, refused 3 (name_not_in_document 2, quote_not_in_document 1), limit: none"])
        self.assertEqual(got.returncode, 0)

    @mark.req("REQ-CGB-042")
    def test_a_failed_file_does_not_stop_the_others(self):
        """TC-CGB-042: with the second of three files refused, all three are posted, the reason printed, exit code 1.
        Example: "2.md: refused no_text" is printed and the exit code is 1."""
        # Given three files, the second refused by the server
        d = tempfile.mkdtemp(prefix="builder-cmd-")
        for n in ("1.md", "2.md", "3.md"):
            with open(os.path.join(d, n), "w") as f:
                f.write("Item 01 is named here.\n")
        # When the command builds the folder
        with served(refuse=("2.md",)) as (url, api, posts):
            got = run([d, "--graph", "ctx.t", "--url", url], env=OWNER)
        # Then all three are posted, the refusal printed, exit code 1
        self.assertEqual([p["name"] for p in posts], ["1.md", "2.md", "3.md"])
        self.assertIn("2.md: refused no_text", got.stdout)
        self.assertEqual(got.returncode, 1)

    @mark.req("REQ-CGB-043")
    def test_the_owners_session(self):
        """TC-CGB-043: with MIA_USER and MIA_PASSWORD nothing is asked; without them the command asks (user, then password from the
        terminal or stdin); a wrong password ends with exit code 2 before any post.
        Example: MIA_PASSWORD "nope" gives exit code 2 and no post."""
        # Given a file and the served route
        d = folder()
        a = os.path.join(d, "a.md")
        with served() as (url, api, posts):
            # When the command runs without the variables (answered on stdin), then with a wrong password
            asked = run([a, "--graph", "ctx.t", "--url", url], stdin="maldun\npw-owner\n")
            wrong = run([a, "--graph", "ctx.t", "--url", url], env={"MIA_USER": "maldun", "MIA_PASSWORD": "nope"})
        # Then the first builds, the second ends with exit code 2 before any post
        self.assertEqual(asked.returncode, 0)
        self.assertEqual(wrong.returncode, 2)
        self.assertEqual(len(posts), 1)                     # only the asked run posted; the wrong password posted nothing


if __name__ == "__main__":
    unittest.main()
