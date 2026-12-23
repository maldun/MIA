# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the part of the sandbox that runs inside it.

sandbox.py packs this file together with sandbox_runner.py into the one file each run
gets (runner.py, a Python zip application), so the runner needs nothing of the package.
"""

from typing import Final

MARK: Final = "\x01SBX\x01"
REQUEST: Final = "\x01SBX-REQ\x01"
ANSWER: Final = "\x01SBX-RES\x01"
BYTES_PER_MB: Final = 1024 * 1024
MAX_OPEN_FILES: Final = 64
# results a web search gives when the script names no number
DEFAULT_SEARCH_COUNT: Final = 8
# how much of the text of a script's error is reported
ERROR_MESSAGE_CHARS: Final = 500
SCRIPT_NAME: Final = "<script>"
# frames below the script when the runner was one plain file (its module and `run`)
FRAMES_BELOW_SCRIPT: Final = 2
SAFE_BUILTINS: Final = (
    "abs",
    "all",
    "any",
    "ascii",
    "bin",
    "bool",
    "bytearray",
    "bytes",
    "callable",
    "chr",
    "classmethod",
    "complex",
    "dict",
    "divmod",
    "enumerate",
    "filter",
    "float",
    "format",
    "frozenset",
    "hasattr",
    "hash",
    "hex",
    "id",
    "int",
    "isinstance",
    "issubclass",
    "iter",
    "len",
    "list",
    "map",
    "max",
    "min",
    "next",
    "object",
    "oct",
    "ord",
    "pow",
    "property",
    "range",
    "repr",
    "reversed",
    "round",
    "set",
    "slice",
    "sorted",
    "staticmethod",
    "str",
    "sum",
    "super",
    "tuple",
    "type",
    "zip",
    "ArithmeticError",
    "AssertionError",
    "AttributeError",
    "BaseException",
    "Exception",
    "FloatingPointError",
    "IndexError",
    "KeyError",
    "LookupError",
    "NameError",
    "NotImplementedError",
    "OverflowError",
    "RecursionError",
    "RuntimeError",
    "StopIteration",
    "TypeError",
    "UnicodeError",
    "ValueError",
    "ZeroDivisionError",
    "ImportError",
    "ModuleNotFoundError",
    "OSError",
    "EOFError",
    "SystemExit",
    "UnicodeDecodeError",
    "UnicodeEncodeError",
    "True",
    "False",
    "None",
    "__build_class__",
)
