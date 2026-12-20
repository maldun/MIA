"""
The namespace a trusted transform's code text runs in (mia_kokoro/toolbox.py `_code_namespace`, D-1022): the same names, errors and traceback as running the text with `exec`. No network, no model. Run: python tests/test_toolbox_namespace.py
"""
import os
import sys
import traceback
import unittest
from unittest import mock

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (REPO, os.path.join(REPO, "tests", "helpers"), os.path.join(REPO, "tests", "helpers", "mocks")):
    sys.path.insert(0, path)

from if_203_transforms import TransformLibraryMock     # noqa: E402
from toolbox_fakes import EventRecord                   # noqa: E402
from mia_kokoro.toolbox import Toolbox, ToolboxError    # noqa: E402

CODE = '''import json
LIMIT = 3
class Box:
    size = LIMIT
SQUARES = [n * n for n in range(LIMIT)]
def helper(n):
    return n + LIMIT
def run(args):
    global CALLS
    CALLS = 1
    return json.dumps([helper(args), SQUARES, Box.size, common_operations is not None])
'''
BROKEN = "x = 1\nraise ValueError('boom')\n"


def box_for(code, trust="trusted", trusted_code=True):
    box = Toolbox(TransformLibraryMock(), lambda account: True, EventRecord())
    box.trusted_code = trusted_code
    entry = {"lifecycle": "live", "trust": trust, "doc": {"code": code}}
    for patch in (mock.patch.object(box, "_latest", return_value=entry), mock.patch.object(box.library, "get_meta", return_value={})):
        patch.start()
    return box


def last_frame(call):
    """The file name, line and function of the innermost frame, and the error text."""
    try:
        call()
    except ValueError as err:
        frame = traceback.extract_tb(err.__traceback__)[-1]
        return frame.filename, frame.lineno, frame.name, str(err)
    raise AssertionError("no error")


def reference(code):
    namespace = {"common_operations": __import__("common_operations")}
    exec(code, namespace)
    return namespace


class CodeNamespace(unittest.TestCase):
    def test_the_names_are_those_of_exec(self):
        """Example: imports, a class, a comprehension, a function and `global` all land in the namespace, with `__builtins__`."""
        got = box_for(CODE)._code_namespace("t.one", False)
        self.assertEqual(sorted(got), sorted(reference(CODE)))
        self.assertEqual(got["run"](2), reference(CODE)["run"](2))
        self.assertEqual(got["CALLS"], 1)

    def test_an_error_has_the_same_type_and_traceback_lines(self):
        """Example: a module-level raise keeps its text, `<string>` as file name and the line number."""
        mine = last_frame(lambda: box_for(BROKEN)._code_namespace("t.one", False))
        theirs = last_frame(lambda: reference(BROKEN))
        self.assertEqual(mine, theirs)

    def test_trusted_code_off_and_untrusted_run_nothing(self):
        """Example: with the switch off the code text is not even run; an untrusted entry is refused."""
        with self.assertRaises(ToolboxError) as off:
            box_for(BROKEN, trusted_code=False)._code_namespace("t.one", False)
        self.assertEqual(off.exception.code, "trusted_code_off")
        with self.assertRaises(ToolboxError) as untrusted:
            box_for(BROKEN, trust="untrusted")._code_namespace("t.one", False)
        self.assertEqual(untrusted.exception.code, "untrusted")


if __name__ == "__main__":
    unittest.main()
