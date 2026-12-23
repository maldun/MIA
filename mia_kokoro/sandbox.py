# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The sandbox for code that MIA did not write (ui/REQUIREMENTS_CORE.md 12.2, HC2).

That is model-written verification scripts and, later, anything else that has to run.

The wall (what keeps a hostile script away from the machine) is made of operating
system features, not of Python:
  - bubblewrap: new user, pid, ipc, uts, cgroup and **network** namespaces; the script
    sees only the Python standard library (read-only), an empty temporary directory of
    limited size and its own input; no home directory, no /etc, no project files, no
    environment, no network (not even this machine's localhost: it has an empty network
    of its own);
  - a seccomp filter: no new processes (fork, vfork, clone without CLONE_THREAD,
    clone3), no ptrace, no mount, no io_uring, no bpf, no kernel modules, no
    keyring ... ;
  - resource limits inside (address space, CPU time, file size, open files) and a
    wall-clock timeout from outside that kills the whole sandbox;
  - output caps: what the script prints, the size of the result and of files.
On top of the wall come two convenience layers that give clear messages: an AST policy
(check_script: allowed imports, no open/eval/exec, no dunder tricks) and a restricted
namespace in the runner. They are NOT the boundary and can be bypassed; the wall holds
anyway (tests/test_sandbox.py tests the wall with the policy switched off).

If no working sandbox exists (no bubblewrap, user namespaces forbidden), `available` is
False and run() refuses: the feature is off, never weakened.
"""

import ast
import contextlib
import hashlib
import json
import os
import platform
import secrets
import selectors
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import IO, Any, NoReturn, Protocol, cast

from .sandbox_constants import (
    ALLOWED_MODULES,
    ANSWER,
    AUDIT_ARCH_X86_64,
    BPF_FORMAT,
    BPF_JEQ,
    BPF_JSET,
    BPF_LD,
    BPF_RET,
    BYTES_PER_MB,
    CLONE,
    CLONE3,
    CLONE_THREAD,
    CONTAINER_EXTRA_MB,
    CONTAINER_PREFIX,
    CONTAINER_TOKEN_BYTES,
    DEFAULT_FSIZE_MB,
    DEFAULT_IMAGE,
    DEFAULT_MAX_OUTPUT,
    DEFAULT_MEMORY_MB,
    DEFAULT_TIMEOUT_S,
    DEFAULT_TMP_MB,
    DENIED_X86_64,
    ENOSYS,
    ENVELOPE_ROOM,
    EPERM,
    FAILED_STDOUT_CHARS,
    FORBIDDEN_ATTRIBUTES,
    FORBIDDEN_NAMES,
    HASH_CHARS,
    HERE,
    INSIDE_DIR,
    INSIDE_RUNNER,
    INSIDE_TMP,
    MARK,
    MAX_JUMP,
    MAX_PROBLEMS,
    MAX_REQUEST_LINE,
    MAX_SCRIPT_CHARS,
    MAX_SCRIPT_NODES,
    OFFSET_ARCH,
    OFFSET_FLAGS,
    OFFSET_NUMBER,
    OUTPUT_FACTOR,
    OUTPUT_PREFIX,
    PODMAN_PROFILE_SOURCES,
    PODMAN_QUERY_TIMEOUT_S,
    PODMAN_REMOVE_TIMEOUT_S,
    POLL_SECONDS,
    PROBE_DETAIL_CHARS,
    PROBE_RESULT,
    PROBE_SCRIPT,
    PROBE_TIMEOUT_S,
    PROBLEMS_IN_MESSAGE,
    READ_CHUNK,
    READ_ONLY_NAMES,
    REQUEST,
    REQUEST_TOO_LONG,
    RET_ALLOW,
    RET_ERRNO,
    RET_KILL_PROCESS,
    RUNNER_MAIN,
    RUNNER_PARTS,
    SCRIPT_GUIDE,
    SECCOMP_MACHINE,
    SECCOMP_PREFIX,
    SECONDS_DIGITS,
    STDERR_LIMIT,
    THREAD_ONLY,
    WORK_PREFIX,
)

__all__ = [
    "ALLOWED_MODULES",
    "ANSWER",
    "AUDIT_ARCH_X86_64",
    "CLONE",
    "CLONE3",
    "CLONE_THREAD",
    "DEFAULT_IMAGE",
    "DENIED_X86_64",
    "ENOSYS",
    "EPERM",
    "FORBIDDEN_ATTRIBUTES",
    "FORBIDDEN_NAMES",
    "HERE",
    "MARK",
    "MAX_REQUEST_LINE",
    "MAX_SCRIPT_CHARS",
    "PODMAN_PROFILE_SOURCES",
    "READ_ONLY_NAMES",
    "REQUEST",
    "RET_ALLOW",
    "RET_KILL_PROCESS",
    "SCRIPT_GUIDE",
    "THREAD_ONLY",
    "BubblewrapSandbox",
    "NoSandbox",
    "Operation",
    "PodmanSandbox",
    "Sandbox",
    "SandboxResult",
    "SandboxRouter",
    "SandboxUnavailable",
    "SandboxUnavailableError",
    "check_script",
    "create_router",
    "podman_seccomp_profile",
    "required_tier",
    "seccomp_program",
]

# (command list, extra file descriptors to pass, handle for _stop, cleanup callable)
_Command = tuple[list[str], tuple[int, ...], Any, Callable[[], None]]


class SandboxUnavailableError(Exception):
    """No sandbox can run here."""


# the former name, the same class
SandboxUnavailable = SandboxUnavailableError


# --- the policy: clear messages before anything runs (not the boundary) -------------


def check_script(code: object, allow_web: bool = False) -> list[str]:
    """Return the problems of a script as a list of messages (empty = acceptable)."""
    if not isinstance(code, str) or not code.strip():
        return ["the script is empty"]
    if len(code) > MAX_SCRIPT_CHARS:
        return [f"the script is longer than {MAX_SCRIPT_CHARS} characters"]
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        return [f"the script is not valid Python: {exc}"]
    return _tree_problems(tree, allow_web)


def _tree_problems(tree: ast.AST, allow_web: bool) -> list[str]:
    nodes = list(ast.walk(tree))
    if len(nodes) > MAX_SCRIPT_NODES:
        return ["the script is too complex"]
    problems: set[str] = set()
    for node in nodes:
        line = getattr(node, "lineno", "?")
        problems.update(_rule_problems(node, line, allow_web))
        problems.update(_input_problems(node, line))
    return sorted(problems, key=_by_line)[:MAX_PROBLEMS]


def _by_line(problem: str) -> tuple[int, str]:
    word = problem.split()[1].rstrip(":")
    return (int(word) if word.isdigit() else 0, problem)


def _allowed_import(module: str) -> bool:
    return module in ALLOWED_MODULES or module.partition(".")[0] in ALLOWED_MODULES


def _rule_problems(node: ast.AST, line: object, allow_web: bool) -> list[str]:
    found: list[str] = []
    if isinstance(node, ast.Import):
        found = [
            f"line {line}: importing '{alias.name}' is not allowed"
            for alias in node.names
            if not _allowed_import(alias.name)
        ]
    elif isinstance(node, ast.ImportFrom):
        if node.level or not _allowed_import(node.module or ""):
            found = [f"line {line}: importing from '{node.module}' is not allowed"]
    elif isinstance(node, ast.Name):
        found = _name_problems(node.id, line, allow_web)
    elif isinstance(node, ast.Attribute):
        if node.attr.startswith("__") or node.attr in FORBIDDEN_ATTRIBUTES:
            found = [f"line {line}: the attribute '{node.attr}' is not allowed"]
    elif isinstance(node, (ast.Global, ast.Nonlocal)):
        found = [f"line {line}: global and nonlocal are not allowed"]
    return found


def _name_problems(name: str, line: object, allow_web: bool) -> list[str]:
    if name in FORBIDDEN_NAMES or (name.startswith("__") and name.endswith("__")):
        return [f"line {line}: the name '{name}' is not allowed"]
    if name == "web" and not allow_web:
        return [f"line {line}: web access is not enabled for this script"]
    return []


def _input_problems(node: ast.AST, line: object) -> list[str]:
    """A store or delete whose root is the input (`data`, `web`)."""
    if not isinstance(node, (ast.Name, ast.Subscript, ast.Attribute)):
        return []
    if not isinstance(node.ctx, (ast.Store, ast.Del)):
        return []
    root: ast.expr = node
    while isinstance(root, (ast.Subscript, ast.Attribute)):
        root = root.value
    if isinstance(root, ast.Name) and root.id in READ_ONLY_NAMES:
        return [
            f"line {line}: `{root.id}` is the input and must not be reassigned or"
            " changed: read from it"
        ]
    return []


# --- the seccomp filter -------------------------------------------------------------


@dataclass(frozen=True)
class _Step:
    """One BPF instruction; jumps name labels that _assemble resolves."""

    code: int
    k: int = 0
    jt: str | None = None
    jf: str | None = None
    label: str | None = None


def seccomp_program() -> bytes | None:
    """Return the classic BPF program as bytes (struct sock_filter[]).

    None when this machine's architecture is not covered. Denied system calls return
    EPERM; clone is allowed only with CLONE_THREAD (threads yes, processes no); clone3
    returns ENOSYS so that the C library falls back to clone; a different architecture
    (32-bit calls on a 64-bit kernel) kills the process.
    """
    if platform.machine() != SECCOMP_MACHINE:
        return None
    return _assemble(_filter_steps())


def _filter_steps() -> list[_Step]:
    head = [
        _Step(BPF_LD, OFFSET_ARCH),
        _Step(BPF_JEQ, AUDIT_ARCH_X86_64, jt="ok_arch", jf="kill"),
        _Step(BPF_LD, OFFSET_NUMBER, label="ok_arch"),
    ]
    denied = [
        _Step(BPF_JEQ, number, jt="deny_perm")
        for number in sorted(DENIED_X86_64.values())
    ]
    tail = [
        _Step(BPF_JEQ, CLONE3, jt="deny_nosys"),
        _Step(BPF_JEQ, CLONE, jt="check_clone"),
        _Step(BPF_RET, RET_ALLOW),
        # flags: the low word of the first argument
        _Step(BPF_LD, OFFSET_FLAGS, label="check_clone"),
        _Step(BPF_JSET, CLONE_THREAD, jt="allow", jf="deny_perm"),
        _Step(BPF_RET, RET_ERRNO | EPERM, label="deny_perm"),
        _Step(BPF_RET, RET_ERRNO | ENOSYS, label="deny_nosys"),
        _Step(BPF_RET, RET_ALLOW, label="allow"),
        _Step(BPF_RET, RET_KILL_PROCESS, label="kill"),
    ]
    return head + denied + tail


def _assemble(steps: Sequence[_Step]) -> bytes:
    positions = {step.label: i for i, step in enumerate(steps) if step.label}

    def offset(here: int, label: str | None) -> int:
        if label is None:
            return 0
        distance = positions[label] - here - 1
        if not 0 <= distance <= MAX_JUMP:
            raise ValueError("jump too far")
        return distance

    return b"".join(
        struct.pack(BPF_FORMAT, s.code, offset(i, s.jt), offset(i, s.jf), s.k)
        for i, s in enumerate(steps)
    )


# --- running ------------------------------------------------------------------------


@dataclass(eq=False, repr=False)
class SandboxResult:
    """What a run gave.

    status: ok | error (the script failed or reported an error) | timeout | crashed
    (killed: memory, CPU, a forbidden system call) | rejected (policy) | unavailable.
    backend / tier / degraded tell where it ran (see SandboxRouter).
    """

    status: str
    result: Any = None
    stdout: str = ""
    stderr: str = ""
    error: dict[str, Any] | None = None
    seconds: float = 0.0
    exit_code: int | None = None
    truncated: bool = False
    problems: list[str] = field(default_factory=list[str])
    script_hash: str = ""
    backend: str = ""
    tier: str = ""
    degraded: bool = False

    def __post_init__(self) -> None:
        """A caller may hand None for no problems."""
        self.problems = self.problems or []

    @property
    def ok(self) -> bool:
        """Whether the script ran and reported no error."""
        return self.status == "ok"

    def as_dict(self) -> dict[str, Any]:
        """Return the result as JSON data (the exit code is left out)."""
        return {
            "status": self.status,
            "result": self.result,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "error": self.error,
            "seconds": round(self.seconds, SECONDS_DIGITS),
            "truncated": self.truncated,
            "problems": self.problems,
            "script_hash": self.script_hash,
            "backend": self.backend,
            "tier": self.tier,
            "degraded": self.degraded,
        }


def _script_hash(code: object) -> str:
    return hashlib.sha256(str(code).encode("utf-8", "replace")).hexdigest()[:HASH_CHARS]


class _Broker(Protocol):
    def handle_line(self, line: bytes) -> object: ...


@dataclass(frozen=True)
class _RunSettings:
    """The options of _Backend.run after `code` and `data`, in their order."""

    timeout: float = DEFAULT_TIMEOUT_S
    memory_mb: int = DEFAULT_MEMORY_MB
    cpu_seconds: float | None = None
    max_output: int = DEFAULT_MAX_OUTPUT
    fsize_mb: int = DEFAULT_FSIZE_MB
    tmp_mb: int = DEFAULT_TMP_MB
    broker: _Broker | None = None
    policy: bool = True
    raw: bool = False


@dataclass(frozen=True)
class _Job:
    """One accepted script, ready to run."""

    code: str
    payload: str
    settings: _RunSettings
    started: float
    digest: str

    def spec(self) -> dict[str, Any]:
        """Return what the runner inside the sandbox is told."""
        settings = self.settings
        return {
            "memory_mb": settings.memory_mb,
            "cpu_seconds": int(settings.cpu_seconds or settings.timeout) + 1,
            "fsize_mb": settings.fsize_mb,
            "max_output": settings.max_output,
            "raw": bool(settings.raw),
            "allowed_modules": list(ALLOWED_MODULES),
            "broker": settings.broker is not None,
        }

    def write_files(self, work: str) -> None:
        """Put the script, its input and the runner into the folder of the run."""
        for name, text in (("script.py", self.code), ("input.json", self.payload)):
            with open(os.path.join(work, name), "w", encoding="utf-8") as fp:
                fp.write(text)
        _write_runner(os.path.join(work, "runner.py"))


def _write_runner(path: str) -> None:
    """The runner with its constants as one file: Python runs a zip application."""
    with zipfile.ZipFile(path, "w") as bundle:
        bundle.writestr(zipfile.ZipInfo("__main__.py"), RUNNER_MAIN)
        bundle.writestr(zipfile.ZipInfo("inside/__init__.py"), "")
        for name in RUNNER_PARTS:
            with open(os.path.join(HERE, name), "rb") as fp:
                bundle.writestr(zipfile.ZipInfo("inside/" + name), fp.read())


@dataclass(frozen=True)
class _Ending:
    """How a process of the sandbox ended."""

    stdout: str
    timed_out: bool
    exit_code: int


class _Relay:
    """The standard output of a sandbox with web access, line by line."""

    def __init__(
        self, process: "subprocess.Popen[bytes]", broker: _Broker, limit: int
    ) -> None:
        self.process, self.broker, self.limit = process, broker, limit
        self.kept = bytearray()
        self.buffer = b""
        self.skipping = False

    def feed(self, chunk: bytes) -> None:
        """Take what arrived and handle every finished line."""
        self.buffer += chunk
        while (newline := self.buffer.find(b"\n")) >= 0:
            line, rest = self.buffer[:newline], newline + 1
            self.buffer = self.buffer[rest:]
            self._line(line)
        self._drop_endless()

    def _line(self, line: bytes) -> None:
        if self.skipping:
            self.skipping = False  # the end of the overlong line
        elif line.startswith(REQUEST):
            start = len(REQUEST)
            self._answer(self.broker.handle_line(line[start:]))
        elif len(self.kept) < self.limit:
            self.kept += line[: self.limit - len(self.kept)] + b"\n"

    def _drop_endless(self) -> None:
        # a line that never ends: whatever it was, it is not kept and not a request
        # that will be served
        if len(self.buffer) <= MAX_REQUEST_LINE:
            return
        if not self.skipping and self.buffer.startswith(REQUEST):
            self._answer({"error": REQUEST_TOO_LONG})
        self.skipping, self.buffer = True, b""

    def _answer(self, reply: object) -> None:
        stdin = cast(IO[bytes], self.process.stdin)
        with contextlib.suppress(BrokenPipeError, OSError, ValueError):
            text = json.dumps(reply, ensure_ascii=False)
            stdin.write(ANSWER + text.encode("utf-8") + b"\n")
            stdin.flush()


def _envelope(stdout: str) -> Any:
    """Return the runner's report, the last marked line, or None."""
    at = stdout.rfind(MARK)
    if at < 0:
        return None
    try:
        start = at + len(MARK)
        return json.loads(stdout[start:].strip().splitlines()[0])
    except (ValueError, IndexError):
        return None


class _Backend:
    """What all backends share.

    The policy, the files of a run, the runner protocol and the reading of its answer.
    A backend supplies the command that builds the wall (_command) and a way to stop a
    run that does not end (_stop).
    """

    name = ""

    def __init__(self, tmp_root: str | None = None) -> None:
        self.tmp_root = tmp_root
        self._available: bool | None = None
        self.reason = ""

    @property
    def available(self) -> bool:
        """Whether a test run works (tried once)."""
        if self._available is None:
            self._available = self._probe()
        return self._available

    def _check_installation(self) -> str:
        """A reason string when this backend cannot work on this machine, else ''."""
        raise NotImplementedError

    def _probe(self) -> bool:
        self.reason = self._check_installation() or self._test_run()
        return not self.reason

    def _test_run(self) -> str:
        # the test run goes through run(), which checks this flag
        self._available = True
        try:
            outcome = self.run(PROBE_SCRIPT, timeout=PROBE_TIMEOUT_S, policy=False)
        except OSError as exc:
            self._available = False
            return f"the test run could not start: {exc}"
        if outcome.ok and outcome.result == PROBE_RESULT:
            return ""
        self._available = False
        detail = outcome.stderr or json.dumps(outcome.error)
        return f"the test run failed: {outcome.status} {detail[:PROBE_DETAIL_CHARS]}"

    def info(self) -> dict[str, Any]:
        """Return what there is to know about this backend."""
        return {
            "backend": self.name,
            "available": self.available,
            "reason": self.reason,
            "arch": platform.machine(),
        }

    def run(
        self, code: str, data: object = None, *positional: Any, **options: Any
    ) -> SandboxResult:
        """Run `code` with `data` as input.

        Args:
            code: The script.
            data: Its input, JSON data.
            *positional: Options in the order of _RunSettings.
            **options: timeout, memory_mb, cpu_seconds, max_output, fsize_mb, tmp_mb,
                broker, policy, raw. policy=False skips the AST check and raw=True
                gives the script the full Python builtins: both are for testing the
                wall, never for model-written code.

        Returns:
            What the run gave.
        """
        settings = _RunSettings(*positional, **options)
        started = time.time()
        digest = _script_hash(code)
        refused = self._refusal(code, settings, digest)
        if refused is not None:
            return refused
        try:
            payload = json.dumps(data if data is not None else {})
        except (TypeError, ValueError):
            return SandboxResult(
                "rejected",
                problems=["the input data is not JSON"],
                script_hash=digest,
                backend=self.name,
            )
        return self._in_folders(_Job(code, payload, settings, started, digest))

    def _refusal(
        self, code: object, settings: _RunSettings, digest: str
    ) -> SandboxResult | None:
        if self._available is False:
            message = self.reason or "no sandbox on this machine"
            return SandboxResult(
                "unavailable",
                error={"message": message},
                script_hash=digest,
                backend=self.name,
            )
        if not settings.policy:
            return None
        problems = check_script(code, allow_web=settings.broker is not None)
        if not problems:
            return None
        return SandboxResult(
            "rejected",
            problems=problems,
            script_hash=digest,
            error={"message": "; ".join(problems[:PROBLEMS_IN_MESSAGE])},
            backend=self.name,
        )

    def _in_folders(self, job: _Job) -> SandboxResult:
        work = tempfile.mkdtemp(prefix=WORK_PREFIX, dir=self.tmp_root)
        # what the sandbox writes to stdout and stderr: not visible inside
        outputs = tempfile.mkdtemp(prefix=OUTPUT_PREFIX, dir=self.tmp_root)
        try:
            return self._run(job, work, outputs)
        finally:
            shutil.rmtree(work, ignore_errors=True)
            shutil.rmtree(outputs, ignore_errors=True)

    def _command(
        self,
        work: str,
        spec: dict[str, Any],
        memory_mb: int,
        tmp_mb: int,
        broker: object,
    ) -> _Command:
        """(command list, extra file descriptors, handle for _stop, cleanup)."""
        raise NotImplementedError

    def _stop(self, process: "subprocess.Popen[bytes]", handle: object) -> None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            process.kill()

    def _run(self, job: _Job, work: str, outputs: str) -> SandboxResult:
        job.write_files(work)
        settings = job.settings
        command = self._command(
            work, job.spec(), settings.memory_mb, settings.tmp_mb, settings.broker
        )
        err_path = os.path.join(outputs, "stderr.txt")
        try:
            with open(err_path, "wb") as err:
                if settings.broker is None:
                    ending = self._run_plain(command, job, outputs, err)
                else:
                    ending = self._run_served(command, job, settings.broker, err)
        finally:
            command[-1]()
        return self._outcome(job, ending, self._read(err_path, STDERR_LIMIT))

    def _run_plain(
        self, command: _Command, job: _Job, outputs: str, err: IO[bytes]
    ) -> _Ending:
        args, pass_fds, handle, _ = command
        timed_out = False
        out_path = os.path.join(outputs, "stdout.txt")
        with open(out_path, "wb") as out:
            process = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=err,
                pass_fds=pass_fds,
                start_new_session=True,
                cwd="/",
            )
            try:
                exit_code = process.wait(timeout=job.settings.timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                self._stop(process, handle)
                exit_code = process.wait()
        limit = job.settings.max_output * OUTPUT_FACTOR + ENVELOPE_ROOM
        return _Ending(self._read(out_path, limit), timed_out, exit_code)

    def _run_served(
        self, command: _Command, job: _Job, broker: _Broker, err: IO[bytes]
    ) -> _Ending:
        args, pass_fds, handle, _ = command
        process = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=err,
            pass_fds=pass_fds,
            start_new_session=True,
            cwd="/",
        )
        limit = job.settings.max_output * OUTPUT_FACTOR + ENVELOPE_ROOM
        deadline = job.started + job.settings.timeout
        captured, timed_out = self._serve(process, broker, deadline, limit)
        if timed_out:
            self._stop(process, handle)
        exit_code = process.wait()
        return _Ending(captured.decode("utf-8", errors="replace"), timed_out, exit_code)

    def _outcome(self, job: _Job, ending: _Ending, stderr: str) -> SandboxResult:
        stdout = ending.stdout
        common: dict[str, Any] = {
            "stderr": stderr,
            "seconds": time.time() - job.started,
            "exit_code": ending.exit_code,
            "script_hash": job.digest,
            "backend": self.name,
        }
        if ending.timed_out:
            message = f"the script did not finish within {job.settings.timeout} seconds"
            return SandboxResult(
                "timeout",
                stdout=stdout[:FAILED_STDOUT_CHARS],
                error={"type": "Timeout", "message": message, "line": None},
                **common,
            )
        envelope = _envelope(stdout)
        if envelope is None:
            message = (
                "the sandbox ended without an answer (exit code"
                f" {ending.exit_code}): memory, CPU time or a forbidden system call"
            )
            return SandboxResult(
                "crashed",
                stdout=stdout[:FAILED_STDOUT_CHARS],
                error={"type": "Crashed", "line": None, "message": message},
                **common,
            )
        return SandboxResult(
            envelope["status"],
            envelope.get("result"),
            envelope.get("stdout", ""),
            error=envelope.get("error"),
            truncated=envelope.get("truncated", False),
            **common,
        )

    @staticmethod
    def _serve(
        process: "subprocess.Popen[bytes]",
        broker: _Broker,
        deadline: float,
        limit: int,
    ) -> tuple[bytes, bool]:
        """Read the standard output of a sandbox that has web access.

        Request lines are answered by the broker on its standard input, everything else
        is kept (up to `limit`). Returns (what was kept, whether the deadline passed).
        """
        stdout = cast(IO[bytes], process.stdout)
        selector = selectors.DefaultSelector()
        selector.register(stdout, selectors.EVENT_READ)
        relay = _Relay(process, broker, limit)
        try:
            while (remaining := deadline - time.time()) > 0:
                if not selector.select(min(remaining, POLL_SECONDS)):
                    continue
                chunk = os.read(stdout.fileno(), READ_CHUNK)
                if not chunk:
                    return bytes(relay.kept), False
                relay.feed(chunk)
            return bytes(relay.kept), True
        finally:
            selector.close()

    @staticmethod
    def _read(path: str, limit: int) -> str:
        try:
            with open(path, "rb") as fp:
                return fp.read(limit).decode("utf-8", errors="replace")
        except OSError:
            return ""


class BubblewrapSandbox(_Backend):
    """Namespaces from bubblewrap, a seccomp filter, resource limits.

    About 65 ms per run, no image to keep, runs in the SELinux domain of the user.
    """

    name = "bubblewrap"

    def __init__(
        self,
        bwrap: str | None = None,
        python: str | None = None,
        tmp_root: str | None = None,
    ) -> None:
        """Take the programs to use; the defaults are the system's."""
        super().__init__(tmp_root)
        self.bwrap = bwrap or shutil.which("bwrap")
        python = python or shutil.which("python3") or sys.executable
        system = "/usr/bin/python3"
        self.python = os.path.realpath(system if os.path.exists(system) else python)

    def _check_installation(self) -> str:
        if not self.bwrap or not os.access(self.bwrap, os.X_OK):
            return "bubblewrap (bwrap) is not installed"
        if not os.path.exists(self.python):
            return f"no system Python at {self.python}"
        return ""

    def info(self) -> dict[str, Any]:
        """Return what there is to know about this backend."""
        return {
            **super().info(),
            "bwrap": self.bwrap,
            "python": self.python,
            "seccomp": seccomp_program() is not None,
        }

    def _command(
        self,
        work: str,
        spec: dict[str, Any],
        memory_mb: int,
        tmp_mb: int,
        broker: object,
    ) -> _Command:
        command = [
            cast(str, self.bwrap),
            *("--unshare-all", "--die-with-parent", "--new-session"),
            *("--cap-drop", "ALL", "--clearenv"),
            *("--setenv", "PATH", "/nonexistent"),
            *("--setenv", "LANG", "C.UTF-8"),
            *("--setenv", "PYTHONDONTWRITEBYTECODE", "1"),
            *("--setenv", "PYTHONHASHSEED", "0"),
            *("--ro-bind", "/usr/lib", "/usr/lib"),
            *("--ro-bind", "/usr/lib64", "/usr/lib64"),
            *("--ro-bind", self.python, self.python),
            *("--symlink", "usr/lib", "/lib"),
            *("--symlink", "usr/lib64", "/lib64"),
            *("--proc", "/proc", "--dev", "/dev"),
            *("--size", str(tmp_mb * BYTES_PER_MB), "--tmpfs", INSIDE_TMP),
            *("--ro-bind", work, INSIDE_DIR),
        ]
        # all mount points exist: now the root itself is read-only
        command += ["--remount-ro", "/", "--chdir", INSIDE_TMP]
        pass_fds: tuple[int, ...] = ()
        program = seccomp_program()
        if program is not None:
            read_end, write_end = os.pipe()
            os.write(write_end, program)
            os.close(write_end)
            command += ["--seccomp", str(read_end)]
            pass_fds = (read_end,)
        # -s -S -P: no user site, no site, no script directory on the path. (-I would
        # also ignore PYTHONHASHSEED, and the environment is empty anyway.)
        command += [self.python, "-s", "-S", "-P", INSIDE_RUNNER, json.dumps(spec)]

        def cleanup() -> None:
            for descriptor in pass_fds:
                os.close(descriptor)

        return command, pass_fds, None, cleanup


def podman_seccomp_profile(source: str | None = None) -> dict[str, Any] | None:
    """Return podman's own default profile, made stricter like the bubblewrap filter.

    The system calls of DENIED_X86_64 and fork/vfork/clone/clone3 lose their
    permission, and clone comes back only with CLONE_THREAD (threads yes, processes
    no). None when the default profile cannot be found.
    """
    profile = _default_profile(source)
    if profile is None:
        return None
    removed = set(DENIED_X86_64) | {"fork", "vfork", "clone", "clone3"}
    groups = _without_calls(profile.get("syscalls", []), removed)
    denied = [*sorted(DENIED_X86_64), "fork", "vfork"]
    groups += [
        {"names": ["clone"], "action": "SCMP_ACT_ALLOW", "args": [dict(THREAD_ONLY)]},
        {"names": ["clone3"], "action": "SCMP_ACT_ERRNO", "errnoRet": ENOSYS},
        {"names": denied, "action": "SCMP_ACT_ERRNO", "errnoRet": EPERM},
    ]
    profile["syscalls"] = groups
    return profile


def _default_profile(source: str | None) -> dict[str, Any] | None:
    for path in [source] if source else PODMAN_PROFILE_SOURCES:
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as fp:
                return json.load(fp)
    return None


def _without_calls(
    groups: list[dict[str, Any]], removed: set[str]
) -> list[dict[str, Any]]:
    """Take the removed calls out of the allowing groups; drop emptied groups."""
    kept: list[dict[str, Any]] = []
    for group in groups:
        if group.get("action") != "SCMP_ACT_ALLOW":
            kept.append(group)
            continue
        names = [n for n in group.get("names", []) if n not in removed]
        if names:
            kept.append({**group, "names": names})
    return kept


class PodmanSandbox(_Backend):
    """A rootless podman container per run.

    No network, read-only root, no capabilities, no-new-privileges, a stricter seccomp
    profile, hard cgroup limits (memory, processes, cpu) and SELinux confinement
    (container_t with its own category label). About 1 s per run and an image to build
    (tools/sandbox/build_image.sh). One container per run, never a pod: containers of a
    pod share one network namespace.
    """

    name = "podman"

    def __init__(
        self,
        podman: str | None = None,
        image: str = DEFAULT_IMAGE,
        tmp_root: str | None = None,
        profile_source: str | None = None,
    ) -> None:
        """Take the program, the image and where the default profile is."""
        super().__init__(tmp_root)
        self.podman = podman or shutil.which("podman")
        self.image = image
        self.profile_source = profile_source
        self._profile_dir: str | None = None

    def _check_installation(self) -> str:
        if not self.podman:
            return "podman is not installed"
        return self._image_problem() or self._profile_problem()

    def _image_problem(self) -> str:
        try:
            done = subprocess.run(
                [cast(str, self.podman), "image", "exists", self.image],
                capture_output=True,
                timeout=PODMAN_QUERY_TIMEOUT_S,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return "podman does not answer"
        if done.returncode != 0:
            return (
                f"the image {self.image} does not exist (build it with"
                " tools/sandbox/build_image.sh)"
            )
        return ""

    def _profile_problem(self) -> str:
        if podman_seccomp_profile(self.profile_source) is None:
            return (
                "podman's default seccomp profile was not found, so the stricter"
                " profile cannot be made"
            )
        return ""

    def info(self) -> dict[str, Any]:
        """Return what there is to know about this backend."""
        return {**super().info(), "podman": self.podman, "image": self.image}

    def _profile_path(self) -> str:
        if self._profile_dir is None:
            self._profile_dir = tempfile.mkdtemp(
                prefix=SECCOMP_PREFIX, dir=self.tmp_root
            )
            path = os.path.join(self._profile_dir, "profile.json")
            with open(path, "w", encoding="utf-8") as fp:
                json.dump(podman_seccomp_profile(self.profile_source), fp)
        return os.path.join(self._profile_dir, "profile.json")

    def _command(
        self,
        work: str,
        spec: dict[str, Any],
        memory_mb: int,
        tmp_mb: int,
        broker: object,
    ) -> _Command:
        name = CONTAINER_PREFIX + secrets.token_hex(CONTAINER_TOKEN_BYTES)
        memory = f"{int(memory_mb + CONTAINER_EXTRA_MB)}m"
        tmpfs = f"{INSIDE_TMP}:rw,size={int(tmp_mb)}m,noexec,nosuid,nodev"
        command = [
            cast(str, self.podman),
            *("run", "--rm", "--name", name, "--pull=never", "--network=none"),
            *("--read-only", "--cap-drop=all"),
            *("--security-opt", "no-new-privileges"),
            *("--security-opt", "seccomp=" + self._profile_path()),
            "--pids-limit=64",
            f"--memory={memory}",
            f"--memory-swap={memory}",
            "--cpus=1",
            *("--hostname", "sandbox", "--no-hosts", "--stop-timeout=0"),
            *("--tmpfs", tmpfs, "-v", f"{work}:{INSIDE_DIR}:ro,Z", "-w", INSIDE_TMP),
            *("--env", "LANG=C.UTF-8"),
            *("--env", "PYTHONDONTWRITEBYTECODE=1", "--env", "PYTHONHASHSEED=0"),
        ]
        if broker is not None:
            # the answers of the broker arrive on the standard input
            command.insert(2, "-i")
        command += [self.image, "python3", "-s", "-S", "-P", INSIDE_RUNNER]
        command.append(json.dumps(spec))
        return command, (), name, lambda: None

    def _stop(self, process: "subprocess.Popen[bytes]", handle: object) -> None:
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            subprocess.run(
                [cast(str, self.podman), "rm", "-f", "-t", "0", cast(str, handle)],
                capture_output=True,
                timeout=PODMAN_REMOVE_TIMEOUT_S,
                check=False,
            )
        super()._stop(process, handle)


Sandbox = BubblewrapSandbox  # the first backend under its old name


# --- which backend for which operation ----------------------------------------------


class Operation:
    """What is about to run, as far as it matters for the choice of the wall.

    kind:    compute (a pure calculation) | web_script (a script that gets web access
             through the broker) | parse (hostile documents)
    origin:  library (a pinned entry that is tested or trusted) | model (written by the
             model for this claim) | external (from outside: pasted, downloaded)
    tainted: the input comes from text of the web or of files nobody checked (prompt
             injection could have shaped the script)
    stakes:  normal | high
    """

    def __init__(
        self,
        kind: str = "compute",
        origin: str = "model",
        tainted: object = False,
        stakes: str = "normal",
    ) -> None:
        """Keep what is known about the operation."""
        self.kind, self.origin, self.stakes = kind, origin, stakes
        self.tainted = bool(tainted)

    def as_dict(self) -> dict[str, Any]:
        """Return the operation as JSON data."""
        return {
            "kind": self.kind,
            "origin": self.origin,
            "tainted": self.tainted,
            "stakes": self.stakes,
        }


def required_tier(operation: Operation) -> tuple[str, list[str]]:
    """Return ("standard" | "strong", [reasons]).

    The strong tier is for what is most exposed to hostile influence or matters most.
    """
    reasons: list[str] = []
    if operation.kind in ("web_script", "parse"):
        reasons.append(f"the {operation.kind} kind of operation reads outside data")
    if operation.tainted:
        reasons.append("its input comes from unchecked web or file text")
    if operation.origin == "external":
        reasons.append("the code comes from outside")
    if operation.stakes == "high":
        reasons.append("the stakes are high")
    return ("strong" if reasons else "standard"), reasons


class NoSandbox:
    """sandbox_backend 'none'.

    For a MIA that already runs inside a container, where bubblewrap and podman cannot
    work. Never available, so script checks stay switched off; the other hard checks
    are not affected.
    """

    name = "none"
    available = False
    reason = "sandbox_backend is none (this agent runs in a container)"

    def info(self) -> dict[str, Any]:
        """Return what there is to know: nothing runs."""
        return {"name": self.name, "available": False, "reason": self.reason}

    def run(self, code: str, data: object = None, **kwargs: Any) -> NoReturn:
        """Refuse.

        Raises:
            RuntimeError: Always.
        """
        raise RuntimeError(self.reason)


class _Choosable(Protocol):
    """What the router needs of a backend."""

    @property
    def name(self) -> str: ...

    @property
    def available(self) -> bool: ...

    @property
    def reason(self) -> str: ...

    def info(self) -> dict[str, Any]: ...

    def run(self, code: str, data: object = None, **kwargs: Any) -> SandboxResult: ...


class SandboxRouter:
    """Chooses the backend per operation.

    standard: bubblewrap (fast: many small checks), podman if bubblewrap is missing.
    strong: podman only (SELinux, cgroups, own image). If the strong backend is missing
    the operation is refused (status unavailable), unless degrade=True, which runs it
    on bubblewrap and marks the result degraded. force: use only this backend for
    everything ('bubblewrap' or 'podman').
    """

    def __init__(
        self,
        backends: Mapping[str, _Choosable],
        degrade: bool = False,
        force: str | None = None,
    ) -> None:
        """Take the backends by name."""
        self.backends = dict(backends)
        self.degrade, self.force = degrade, force

    def order(self, tier: str) -> list[str]:
        """Return the names of the backends to try for a tier, best first."""
        if self.force is not None and self.force in self.backends:
            return [self.force]
        if tier == "strong":
            return ["podman"] + (["bubblewrap"] if self.degrade else [])
        return ["bubblewrap", "podman"]

    def choose(
        self, operation: Operation | None = None
    ) -> tuple[_Choosable | None, str, list[str]]:
        """(backend or None, tier, reasons): the first available one of the tier."""
        operation = operation or Operation()
        tier, reasons = required_tier(operation)
        for name in self.order(tier):
            backend = self.backends.get(name)
            if backend is not None and backend.available:
                if tier == "strong" and name != "podman" and not self.force:
                    reasons = [
                        *reasons,
                        "degraded: the strong backend is not available",
                    ]
                return backend, tier, reasons
        return None, tier, reasons

    @property
    def available(self) -> bool:
        """Some backend works (used to switch the script checks on or off)."""
        return any(b.available for b in self.backends.values())

    def available_for(self, operation: Operation | None = None) -> bool:
        """Whether this operation would run."""
        return self.choose(operation)[0] is not None

    def info(self) -> dict[str, Any]:
        """Return what there is to know about the router and its backends."""
        return {
            "backends": {name: b.info() for name, b in self.backends.items()},
            "degrade": self.degrade,
            "force": self.force,
        }

    def run(
        self,
        code: str,
        data: object = None,
        operation: Operation | None = None,
        **kwargs: Any,
    ) -> SandboxResult:
        """Run on the backend chosen for the operation, or say why none may."""
        backend, tier, reasons = self.choose(operation)
        if backend is None:
            return self._unavailable(code, tier, reasons)
        result = backend.run(code, data, **kwargs)
        result.tier = tier
        result.degraded = (
            tier == "strong" and backend.name != "podman" and not self.force
        )
        return result

    def _unavailable(self, code: str, tier: str, reasons: list[str]) -> SandboxResult:
        detail = "; ".join(
            f"{n}: {self.backends[n].reason or 'not available'}"
            for n in self.order(tier)
            if n in self.backends
        )
        message = (
            f"no sandbox for a {tier} operation ({'; '.join(reasons) or 'standard'})."
            f" {detail or 'no backend configured'}"
        )
        return SandboxResult(
            "unavailable",
            error={"message": message},
            script_hash=_script_hash(code),
            tier=tier,
        )


def create_router(
    cfg: Mapping[str, Any] | None = None, tmp_root: str | None = None
) -> SandboxRouter:
    """A router from the configuration.

    sandbox_backend ('auto' | 'bubblewrap' | 'podman' | 'none'), sandbox_degrade
    (false), sandbox_image.
    """
    cfg = cfg or {}
    force = cfg.get("sandbox_backend", "auto")
    if force == "none":
        return SandboxRouter({"none": NoSandbox()}, degrade=False, force="none")
    image = cfg.get("sandbox_image", DEFAULT_IMAGE)
    return SandboxRouter(
        {
            "bubblewrap": BubblewrapSandbox(tmp_root=tmp_root),
            "podman": PodmanSandbox(image=image, tmp_root=tmp_root),
        },
        degrade=bool(cfg.get("sandbox_degrade", False)),
        force=force if force in ("bubblewrap", "podman") else None,
    )
