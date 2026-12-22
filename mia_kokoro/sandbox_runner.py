# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
r"""The part of the sandbox that runs INSIDE it (trusted code, not the script).

sandbox.py starts it through bubblewrap. It sets the resource limits, builds the
namespace of the script (data, a restricted set of builtins and imports, optionally
`web`), runs the script, captures what it prints and reports one JSON envelope on the
real stdout:

  \x01SBX\x01{"status": "ok" | "error", "result": ..., "stdout": "...",
               "truncated": bool, "error": {"type", "message", "line"} | null}

It is copied alone into each run, so it keeps its own constants and imports only the
standard library; the script can import only what the allowed-modules list names. This
restriction is a convenience and a second line of defence; the wall is the namespaces,
the missing files and the seccomp filter around this process (sandbox.py).
"""

import builtins
import io
import json
import resource
import sys
import traceback
from collections.abc import Mapping, Sequence
from types import ModuleType
from typing import Any, Final, TextIO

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


class Capped(io.TextIOBase):
    """What the script prints: kept up to a limit, the rest is counted and dropped."""

    def __init__(self, limit: int) -> None:
        """Keep at most `limit` characters."""
        self.limit, self.size, self.dropped = limit, 0, 0
        self.parts: list[str] = []

    def writable(self) -> bool:
        """It can be written to."""
        return True

    def write(self, text: str) -> int:
        """Keep what still fits and say all of it was written."""
        text = str(text)
        room = self.limit - self.size
        if room > 0:
            self.parts.append(text[:room])
            self.size += min(len(text), room)
        self.dropped += max(0, len(text) - max(room, 0))
        return len(text)

    def value(self) -> str:
        """Return what was kept."""
        return "".join(self.parts)


class WebError(RuntimeError):
    """The broker did not give what was asked for."""


class Web:
    """The only way out for a script: asks the broker outside the sandbox.

    GET and search, with the same safety rules and budgets as MIA's own web tools. The
    request is a line on the real stdout, the answer a line on stdin: the sandbox needs
    no network, no socket and no mounted file for it.
    """

    def __init__(self, out: TextIO) -> None:
        """Take the real standard output."""
        self.out = out

    def _ask(self, request: dict[str, Any]) -> dict[str, Any]:
        try:
            self.out.write(REQUEST + json.dumps(request) + "\n")
            self.out.flush()
            line = sys.stdin.readline()
        except (OSError, ValueError) as exc:
            raise WebError(f"the web broker cannot be reached ({exc})") from exc
        if not line.startswith(ANSWER):
            raise WebError("the web broker did not answer")
        try:
            start = len(ANSWER)
            answer: dict[str, Any] = json.loads(line[start:])
        except ValueError as exc:
            raise WebError("the web broker sent an unreadable answer") from exc
        if "error" in answer:
            raise WebError(answer["error"])
        return answer

    def get(self, url: object, mode: str = "text") -> dict[str, Any]:
        """Fetch a page through the broker.

        Returns {"url", "status", "content_type", "title", "text", "clipped",
        "signals"}; mode 'text' extracts the readable text of a page, 'raw' returns the
        body as it is (JSON of an API).
        """
        return self._ask({"op": "get", "url": str(url), "mode": mode})

    def search(
        self, query: object, count: int = DEFAULT_SEARCH_COUNT
    ) -> dict[str, Any]:
        """Return {"backend", "results": [{title, url, snippet}], ...}."""
        return self._ask({"op": "search", "query": str(query), "count": int(count)})


def set_limits(spec: Mapping[str, Any]) -> None:
    """Set the resource limits of this process from the spec."""
    for name, value in (
        ("RLIMIT_AS", int(spec["memory_mb"]) * BYTES_PER_MB),
        ("RLIMIT_CPU", int(spec["cpu_seconds"])),
        ("RLIMIT_FSIZE", int(spec["fsize_mb"]) * BYTES_PER_MB),
        ("RLIMIT_NOFILE", MAX_OPEN_FILES),
        ("RLIMIT_CORE", 0),
    ):
        resource.setrlimit(getattr(resource, name), (value, value))


def _restricted_builtins(allowed: set[str], out: Capped) -> dict[str, object]:
    real_import = builtins.__import__

    def restricted_import(
        name: str,
        globals: Mapping[str, object] | None = None,
        locals: Mapping[str, object] | None = None,
        fromlist: Sequence[str] = (),
        level: int = 0,
    ) -> ModuleType:
        if level != 0 or (
            name not in allowed and name.partition(".")[0] not in allowed
        ):
            raise ImportError(f"importing '{name}' is not allowed here")
        return real_import(name, globals, locals, fromlist, level)

    def capped_print(
        *args: object, sep: str = " ", end: str = "\n", **kw: object
    ) -> int:
        return out.write(sep.join(str(a) for a in args) + end)

    safe: dict[str, object] = {
        name: getattr(builtins, name)
        for name in SAFE_BUILTINS
        if hasattr(builtins, name)
    }
    safe["__import__"] = restricted_import
    safe["print"] = capped_print
    return safe


def build_namespace(
    spec: Mapping[str, Any], data: object, out: Capped, real_stdout: TextIO
) -> dict[str, object]:
    """Return the names the script starts with."""
    safe: object = builtins
    if not spec["raw"]:
        safe = _restricted_builtins(set(spec["allowed_modules"]), out)
    namespace: dict[str, object] = {"__builtins__": safe, "__name__": "__script__"}
    namespace["data"] = data
    if spec.get("broker"):
        namespace["web"] = Web(real_stdout)
    return namespace


def _execute(spec: Mapping[str, Any], out: Capped, real_stdout: TextIO) -> object:
    """Run the script under the limits and return its `result`."""
    with open("/sandbox/input.json", encoding="utf-8") as fp:
        data = json.load(fp)
    with open("/sandbox/script.py", encoding="utf-8") as fp:
        code = fp.read()
    set_limits(spec)
    namespace = build_namespace(spec, data, out, real_stdout)
    sys.stdout = out
    try:
        exec(compile(code, SCRIPT_NAME, "exec"), namespace)
    finally:
        sys.stdout = real_stdout
    result = namespace.get("result")
    try:
        json.dumps(result)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"`result` must be JSON data (numbers, text, lists, dicts): {exc}"
        ) from exc
    return result


def _failure(exc: BaseException) -> dict[str, Any]:
    """Describe the script's error with the last line of the script it went through."""
    lines = [
        frame.lineno
        for frame in traceback.extract_tb(exc.__traceback__)
        if frame.filename == SCRIPT_NAME
    ]
    return {
        "type": type(exc).__name__,
        "message": str(exc)[:ERROR_MESSAGE_CHARS],
        "line": lines[-1] if lines else None,
    }


def run(spec: Mapping[str, Any]) -> None:
    """Run the script of this run and write the envelope on the real stdout."""
    out = Capped(int(spec["max_output"]))
    envelope: dict[str, object] = {
        "status": "ok",
        "result": None,
        "stdout": "",
        "truncated": False,
        "error": None,
    }
    real_stdout = sys.stdout
    try:
        envelope["result"] = _execute(spec, out, real_stdout)
    # also SystemExit and MemoryError: the script's failure is a report, not a crash
    except BaseException as exc:
        sys.stdout = real_stdout
        envelope["status"] = "error"
        envelope["error"] = _failure(exc)
    envelope["stdout"] = out.value()
    envelope["truncated"] = out.dropped > 0
    sys.stdout = real_stdout
    real_stdout.write(MARK + json.dumps(envelope, ensure_ascii=False) + "\n")
    real_stdout.flush()


if __name__ == "__main__":
    run(json.loads(sys.argv[1]))
