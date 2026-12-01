"""Unit tests of tools/build_context.py beyond the acceptance tests (G-V4.BUILDER T-07): the folder order, the skip of unknown formats,
the output of a refused or limited build, the password never in the output.
Run with: python tests/test_build_context.py"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (ROOT, os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests", "helpers"), os.path.join(ROOT, "tests", "helpers", "mocks")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import build_context as bc  # noqa: E402
from builder_http import served  # noqa: E402


def tree(*rels):
    d = tempfile.mkdtemp(prefix="builder-unit-")
    for rel in rels:
        os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
        with open(os.path.join(d, rel), "w") as f:
            f.write("Item 01 is named here.\n")
    return d


class Expand(unittest.TestCase):
    def test_folder_files_in_path_order_unknown_formats_marked(self):
        """A folder gives its .txt, .md, .pdf files and those of sub folders in name order; other files are marked unknown.
        Example: b.txt, a/z.md, a/y.png give a/y.png (unknown), a/z.md, b.txt."""
        # Given a folder with a sub folder
        d = tree("b.txt", "a/z.md", "a/y.png")
        # When it is expanded
        got = [(os.path.relpath(p, d), ok) for p, ok in bc.expand([d])]
        # Then the order is by path and the unknown format is marked
        self.assertEqual(got, [("a/y.png", False), ("a/z.md", True), ("b.txt", True)])

    def test_upper_case_suffix_is_known(self):
        """The suffix is compared in lower case. Example: A.MD is known."""
        d = tree("A.MD")
        self.assertEqual([ok for _, ok in bc.expand([d])], [True])


class Lines(unittest.TestCase):
    def test_counts_with_limit_and_reasons_in_name_order(self):
        """The counts line names the reasons in name order and the limit. Example: bad_reply 1 comes before quote_not_in_document 2."""
        # Given a result with two reasons and a time limit
        result = {"flag": {"found": False, "passages": []}, "proposals": [1, 2], "limit": {"which": "seconds"},
                  "refused": [{"reason": "quote_not_in_document"}, {"reason": "bad_reply"}, {"reason": "quote_not_in_document"}]}
        # When formatted
        got = bc.format_result("x.md", result)
        # Then
        self.assertEqual(got, ["x.md:", "  saved 2, refused 3 (bad_reply 1, quote_not_in_document 2), limit: seconds"])

    def test_no_refusals_has_no_bracket(self):
        """Nothing refused prints no reason list. Example: 'saved 0, refused 0, limit: none'."""
        result = {"flag": {"found": False, "passages": []}, "proposals": [], "limit": None, "refused": []}
        self.assertEqual(bc.format_result("x.md", result)[1], "  saved 0, refused 0, limit: none")


class Main(unittest.TestCase):
    def run_main(self, args, env):
        old = dict(os.environ)
        os.environ.pop("MIA_USER", None)
        os.environ.pop("MIA_PASSWORD", None)
        os.environ.update(env)
        out, err = io.StringIO(), io.StringIO()
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = bc.main(args)
        finally:
            os.environ.clear()
            os.environ.update(old)
        return code, out.getvalue(), err.getvalue()

    def test_refused_document_and_wrong_password_never_print_the_password(self):
        """A refused file prints its code; a wrong password gives exit 2; the password is in no output.
        Example: password 'nope-secret' is not in stdout or stderr."""
        d = tree("2.md")
        with served(refuse=("2.md",)) as (url, api, posts):
            # When the build is refused
            code, out, err = self.run_main([d, "--graph", "ctx.t", "--url", url], {"MIA_USER": "maldun", "MIA_PASSWORD": "pw-owner"})
            self.assertEqual((code, out.strip()), (1, "2.md: refused no_text"))
            # When the login is wrong
            code, out, err = self.run_main([d, "--graph", "ctx.t", "--url", url], {"MIA_USER": "maldun", "MIA_PASSWORD": "nope-secret"})
        # Then exit 2, one post only (the refused one), and the password nowhere
        self.assertEqual(code, 2)
        self.assertEqual(len(posts), 1)
        self.assertNotIn("nope-secret", out + err)
        self.assertNotIn("pw-owner", out + err)


if __name__ == "__main__":
    unittest.main()
