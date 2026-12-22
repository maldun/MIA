"""
Characterization of the sandbox (G-V4.KOKORO.FOLDER T-16 step 2, REQ-KOK-046 to 049).
The gate cleanup restructured sandbox.py and sandbox_runner.py; the behaviour must stay byte for byte. The pure functions, the command lines of the two
backends, the run protocol (with a stand-in command instead of a wall) and the runner (with its two files redirected) run over a fixed corpus here, and the
result is compared with a digest taken from the code before the cleanup. A digest that differs names the group whose output changed. No wall, no network,
no model, no clock: the walls themselves are tested by tests/test_sandbox.py.
Run with the MIA virtualenv: python tests/test_sandbox_characterization.py            (print the digests: ... --print)
"""
import builtins
import contextlib
import hashlib
import io
import itertools
import json
import os
import resource
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import sandbox as S                                   # noqa: E402
from mia_kokoro import sandbox_runner as R            # noqa: E402


def run(function, *args, **kwargs):
    """the result of a call, or the type and the text of the error it raises"""
    try:
        return ["ok", function(*args, **kwargs)]
    except Exception as exc:                                    # the corpus records every error as it is
        return ["error", type(exc).__name__, str(exc)]


def digest(value):
    text = json.dumps(value, sort_keys=True, default=repr, ensure_ascii=True)
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]


SCRIPTS = [
    None, 5, "", "  \n", "def (:", "x\0y", "x = " + "1+" * 3000 + "1", "a = 1\n" * 3000, "#" * 8001, "#" * 8000, "(" * 300 + ")" * 300,
    "import math\nresult = 1", "import os", "import os.path, urllib.parse, urllib.request, urllib", "from os import path", "from . import x", "from .math import x",
    "from urllib.parse import urlparse", "from urllib import request", "open('x')", "x = __name__", "x = __a", "web.get('u')", "web = 5", "x = ().__class__",
    "g.gi_frame", "global x", "def f():\n    nonlocal y", "data = 1", "data['a']['b'] += 1", "del data.x", "for data in r:\n    pass", "x = data['x']",
    "data.__dict__ = 1", "open.x = 1", "import os\n" * 30, "x = 1\n" * 8 + "eval(1)\nexec(2)\nopen(3)\n", "__builtins__ = 1", "web['a'] = 1",
    "class A:\n    def __init__(self):\n        pass", "[d for data in r]", "(data, web) = 1", "f().x = 1", "with a as data:\n    pass",
]


def scripts():
    return [[run(S.check_script, code, allow_web=web) for web in (False, True)] for code in SCRIPTS]


def constants():
    names = ["MARK", "REQUEST", "ANSWER", "MAX_REQUEST_LINE", "MAX_SCRIPT_CHARS", "ALLOWED_MODULES", "FORBIDDEN_NAMES", "READ_ONLY_NAMES", "FORBIDDEN_ATTRIBUTES", "SCRIPT_GUIDE",
             "AUDIT_ARCH_X86_64", "CLONE_THREAD", "RET_ALLOW", "RET_KILL_PROCESS", "EPERM", "ENOSYS", "DENIED_X86_64", "CLONE", "CLONE3", "DEFAULT_IMAGE",
             "PODMAN_PROFILE_SOURCES", "THREAD_ONLY"]
    out = {n: getattr(S, n) for n in names}
    out = {n: sorted(v) if isinstance(v, (set, frozenset)) else (dict(v) if hasattr(v, "keys") else v) for n, v in out.items()}
    out["here"] = os.path.relpath(S.HERE, REPO)
    out["alias"] = S.Sandbox is S.BubblewrapSandbox
    out["exception"] = [S.SandboxUnavailable.__name__, issubclass(S.SandboxUnavailable, Exception)]
    out["runner"] = [R.MARK, R.REQUEST, R.ANSWER, list(R.SAFE_BUILTINS)]
    return out


def seccomp():
    with mock.patch("platform.machine", return_value="x86_64"):
        program = S.seccomp_program()
    with mock.patch("platform.machine", return_value="aarch64"):
        other = S.seccomp_program()
    return [program.hex(), other]


def profile():
    source = {"defaultAction": "SCMP_ACT_ERRNO", "syscalls": [{"names": ["read", "fork", "clone", "mount"], "action": "SCMP_ACT_ALLOW"}, {"names": ["clone3"], "action": "SCMP_ACT_ALLOW"},
                                                              {"names": ["bpf"], "action": "SCMP_ACT_ERRNO"}, {"action": "SCMP_ACT_ALLOW"}]}
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "p.json")
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(source, fp)
        empty = os.path.join(folder, "e.json")
        with open(empty, "w", encoding="utf-8") as fp:
            fp.write("{}")
        return [S.podman_seccomp_profile(path), S.podman_seccomp_profile(empty), S.podman_seccomp_profile(os.path.join(folder, "none"))]


class Fake:
    def __init__(self, name, available, reason=""):
        self.name, self.available, self.reason = name, available, reason

    def info(self):
        return {"backend": self.name}

    def run(self, code, data=None, **kwargs):
        return S.SandboxResult("ok", result=[code, data, kwargs], backend=self.name)


def routing():
    out = []
    for kind, origin, tainted, stakes in itertools.product(("compute", "web_script", "parse"), ("library", "model", "external"), (False, 1), ("normal", "high")):
        op = S.Operation(kind, origin, tainted, stakes)
        out.append([op.as_dict(), S.required_tier(op)])
    for bw, pm, degrade, force in itertools.product((True, False), (True, False), (False, True), (None, "bubblewrap", "podman", "x")):
        router = S.SandboxRouter({"bubblewrap": Fake("bubblewrap", bw, "no bwrap"), "podman": Fake("podman", pm)}, degrade=degrade, force=force)
        row = [router.available, router.info()]
        for op in (None, S.Operation("parse", tainted=True)):
            backend, tier, reasons = router.choose(op)
            row.append([router.order(tier), backend and backend.name, tier, reasons, router.available_for(op)])
            row.append(shown(router.run("c", {"a": 1}, operation=op, timeout=3)))
        out.append(row)
    out.append(shown(S.SandboxRouter({}).run(5)))
    none = S.NoSandbox()
    out.append([none.name, none.available, none.reason, none.info(), run(none.run, "x", timeout=1)])
    for cfg in (None, {}, {"sandbox_backend": "none"}, {"sandbox_backend": "podman", "sandbox_degrade": 1, "sandbox_image": "x/y:2"}, {"sandbox_backend": "bubblewrap"}, {"sandbox_backend": "zzz"}):
        router = S.create_router(cfg, tmp_root="/nowhere")
        out.append([router.force, router.degrade, [[n, type(b).__name__, getattr(b, "tmp_root", None), getattr(b, "image", None)] for n, b in router.backends.items()]])
    return out


def shown(result):
    """a result without its clock"""
    return dict(result.as_dict(), seconds=None, exit_code=result.exit_code)


def results():
    return [S.SandboxResult("ok").as_dict(), S.SandboxResult("x", 1, "o", "e", {"a": 1}, 1.23456, 3, True, ["p"], "h", "b", "t", True).as_dict(),
            [S.SandboxResult("ok").ok, S.SandboxResult("error").ok, S.SandboxResult("ok", problems=None).problems]]


class Command(S._Backend):
    """runs a plain Python program instead of a wall, and keeps what it was given"""
    name = "stand-in"

    def __init__(self, program, tmp_root=None, installation=""):
        super().__init__(tmp_root)
        self.program, self.installation, self.seen = program, installation, []

    def _check_installation(self):
        return self.installation

    def _command(self, work, spec, memory_mb, tmp_mb, broker):
        files = {}
        for name in sorted(os.listdir(work)):
            with open(os.path.join(work, name), "rb") as fp:
                files[name] = hashlib.sha256(fp.read()).hexdigest()[:8] if name == "runner.py" else fp.read().decode()
        if "runner.py" in files:
            files["runner.py"] = "present"                              # the runner itself is what the cleanup changes
        self.seen.append([spec, memory_mb, tmp_mb, broker is not None, files])
        return [sys.executable, "-c", self.program], (), "handle", lambda: self.seen.append("cleanup")


class Lines:
    def handle_line(self, line):
        return {"got": line.decode("utf-8", "replace"), "text": "ü"}


def printing(envelope_text, noise="noise\n", code=0, err=""):
    return "import sys\nsys.stdout.write(%r)\nsys.stderr.write(%r)\nsys.exit(%d)" % (noise + envelope_text, err, code)


def envelope(**fields):
    return S.MARK + json.dumps(fields) + "\n"


BROKER_PROGRAM = """
import sys, json, time
out, mark, req = sys.stdout, %r, %r
def line(text):
    out.write(text + "\\n"); out.flush()
def endless(text):
    # the newline comes late, so the reader always sees the line unfinished and too long
    out.write(text); out.flush()
    time.sleep(0.5)
    line("")
line("plain")
line(req + "one")
first = sys.stdin.readline()
endless(req + "x" * 20000)
second = sys.stdin.readline()
endless("y" * 20000)
line("z" * 3000)
line("w" * 3000)
line(mark + json.dumps({"status": "ok", "result": [first, second]}))
""" % (S.MARK, S.REQUEST.decode())


def protocol():
    out = []
    with tempfile.TemporaryDirectory() as root:
        cases = [printing(envelope(status="ok", result={"a": 1}, stdout="hi", truncated=True, error=None), err="warn"), printing(envelope(status="error", error={"type": "E"})),
                 printing("", noise="x" * 3000, code=3), printing(S.MARK + "not json\n"), printing(S.MARK), printing(envelope(status="ok") + envelope(status="error", result=2)),
                 printing(envelope(status="ok", result=1), noise="x" * 9000), printing("", noise="", err="e" * 5000)]
        for program in cases:
            backend = Command(program, root)
            out.append([shown(backend.run("result = 1", {"n": 1}, policy=False)), backend.seen])
        backend = Command(printing(envelope(status="ok")), root)
        out.append([shown(backend.run("result = 1", None, 7, 100, 3, 10, 1, 2)), shown(backend.run("result = 1", [1], timeout=2.5, cpu_seconds=0, raw=1)), backend.seen])
        out.append([shown(backend.run("import os")), shown(backend.run("import os", broker=Lines(), data=object())), shown(backend.run("result = 1", object())),
                    run(backend.run, "x", nonsense=1)[:2], run(backend.run, "x", None, timeout=1, memory=2)[:2], run(backend.run, "x", None, 1, timeout=1)[:2], run(backend.run, 5, policy=False)[0]])
        slow = Command("import time\nprint('started', flush=True)\ntime.sleep(30)", root)
        out.append(shown(slow.run("result = 1", timeout=1)))
        out.append(shown(slow.run("result = 1", timeout=1, broker=Lines())))
        serving = Command(BROKER_PROGRAM, root)
        out.append([shown(serving.run("result = 1", broker=Lines(), max_output=16, timeout=20)), serving.seen[0][0]])
        # room for everything that is kept: the envelope and with it the broker's two answers
        out.append(shown(serving.run("result = 1", broker=Lines(), max_output=20000, timeout=20)))
        out.append(sorted(os.listdir(root)))
        for program, installation in ((printing(envelope(status="ok", result=42)), ""), (printing(envelope(status="ok", result=1), err="why"), ""), (printing(envelope(status="error", error={"m": 1})), ""),
                                      (printing(envelope(status="ok", result=42)), "not here")):
            probed = Command(program, root, installation)
            out.append([probed.available, probed.reason, probed.available, probed.info()["available"], sorted(probed.info()), shown(probed.run("result = 1"))["status"]])
        broken = Command("", os.path.join(root, "missing"))
        out.append([broken.available, broken.reason.replace(root, "R").split("'")[0]])
    return out


def bubblewrap():
    spec = {"a": 1}
    box = S.BubblewrapSandbox(bwrap="/x/bwrap")
    box.python = "/usr/bin/pythonX"
    out = []
    for machine in ("x86_64", "aarch64"):
        with mock.patch("platform.machine", return_value=machine):
            command, pass_fds, handle, cleanup = box._command("/w", spec, 1, 16, None)
            program = os.read(pass_fds[0], 100000).hex() if pass_fds else None
            if pass_fds:
                command[command.index("--seccomp") + 1] = "FD"
            cleanup()
            out.append([command, len(pass_fds), handle, program])
    with mock.patch("os.access", return_value=False):
        out.append(box._check_installation())
    with mock.patch("os.access", return_value=True), mock.patch("os.path.exists", return_value=False):
        out.append(box._check_installation())
    with mock.patch("os.access", return_value=True), mock.patch("os.path.exists", return_value=True):
        out.append(box._check_installation())
    with mock.patch("shutil.which", return_value=None):
        out.append(S.BubblewrapSandbox()._check_installation())
    with mock.patch("os.path.exists", return_value=False):
        out.append(S.BubblewrapSandbox(bwrap="b", python="/opt/py").python)
    info = box.info.__func__
    box._available, box.reason = False, "r"
    out.append(sorted(info(box).items()))
    return out


def podman():
    out, calls = [], []

    def fake_run(command, **kwargs):
        calls.append([command, sorted((k, v) for k, v in kwargs.items() if k != "check")])
        outcome = answers.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return subprocess.CompletedProcess(command, outcome)

    with tempfile.TemporaryDirectory() as root:
        source = os.path.join(root, "p.json")
        with open(source, "w", encoding="utf-8") as fp:
            json.dump({"syscalls": []}, fp)
        box = S.PodmanSandbox(podman="/x/podman", image="i:1", tmp_root=root, profile_source=source)
        with mock.patch("secrets.token_hex", side_effect=lambda n: "ab" * n):
            for broker in (None, object()):
                command, pass_fds, handle, cleanup = box._command("/w", {"a": 1}, 512, 16, broker)
                profile_dir = os.path.dirname(box._profile_path())
                out.append([[c.replace(profile_dir, "P") for c in command], list(pass_fds), handle, cleanup(), os.path.basename(profile_dir)[:8]])
        with open(box._profile_path(), encoding="utf-8") as fp:
            out.append([fp.read(), len([n for n in os.listdir(root) if n.startswith("seccomp-")])])
        answers = [1, OSError("x"), subprocess.TimeoutExpired("p", 1), 0, 0]
        with mock.patch("subprocess.run", side_effect=fake_run):
            out.append([box._check_installation() for _ in range(4)])
            box.profile_source = os.path.join(root, "none")
            out.append(box._check_installation())
            answers = [0, OSError("x"), subprocess.TimeoutExpired("p", 1)]
            for _ in range(3):
                process = mock.Mock(pid=999999999)
                with mock.patch("os.killpg") as kill:
                    box._stop(process, "h")
                    out.append([kill.call_args.args[1], process.kill.called])
                with mock.patch("os.killpg", side_effect=PermissionError()):
                    answers.insert(0, 0)
                    box._stop(process, "h")
                    out.append(process.kill.called)
        with mock.patch("shutil.which", return_value=None):
            missing = S.PodmanSandbox()
            out.append([missing._check_installation(), missing.image, missing.tmp_root, missing.profile_source])
        box._available, box.reason = False, "r"
        info = box.info()
        out.append([info, calls])
    return out


def runner_parts():
    capped = R.Capped(5)
    out = [capped.writable(), [capped.write(t) for t in ("abc", "defg", "h", 12345, "")], capped.value(), capped.size, capped.dropped]
    negative = R.Capped(-1)
    out.append([negative.write("ab"), negative.value(), negative.dropped])
    for reply in (R.ANSWER + '{"text": "t"}\n', "nothing\n", "", R.ANSWER + "{bad\n", R.ANSWER + '{"error": "no"}\n'):
        sent = io.StringIO()
        web = R.Web(sent)
        with mock.patch("sys.stdin", io.StringIO(reply * 2)):
            out.append([run(web.get, 5, mode="raw"), run(web.search, "q", "3"), sent.getvalue()])
    with mock.patch("sys.stdin", mock.Mock(readline=mock.Mock(side_effect=OSError("gone")))):
        out.append(run(R.Web(io.StringIO()).get, "u"))
    limits = []
    with mock.patch("resource.setrlimit", side_effect=lambda which, value: limits.append([which, value])):
        R.set_limits({"memory_mb": "2", "cpu_seconds": 3.9, "fsize_mb": 4})
    out.append([limits, resource.RLIMIT_AS])
    for raw, broker in ((False, False), (True, True)):
        sink = R.Capped(1000)
        space = R.build_namespace({"raw": raw, "allowed_modules": ["math"], "broker": broker}, {"d": 1}, sink, io.StringIO())
        names = space["__builtins__"]
        out.append([sorted(space), space["__name__"], space["data"], sorted(names) if isinstance(names, dict) else names is builtins])
        if not raw:
            names["print"]("a", 1, sep="-", end="!", flush=True)
            out.append([sink.value(), run(names["__import__"], "os"), run(names["__import__"], "math", level=1), names["__import__"]("math").__name__])
    return out


RUNS = [
    "result = data['n'] * 2\nprint('hi', data)", "raise ValueError('x' * 900)", "def f():\n    1 / 0\nf()", "raise SystemExit(3)", "result = {1, 2}", "x = (", "import os", "open('x')",
    "print('a' * 50)\nresult = 'ü'", "class A:\n    pass\nresult = 1", "result = web.get('u')",
]


def runner_runs():
    out = []
    real_open = builtins.open
    with tempfile.TemporaryDirectory() as folder:
        def redirected(path, *args, **kwargs):
            return real_open(path.replace("/sandbox", folder), *args, **kwargs)

        with real_open(os.path.join(folder, "input.json"), "w", encoding="utf-8") as fp:
            fp.write('{"n": 4}')
        for code in RUNS + [None]:
            path = os.path.join(folder, "script.py")
            if code is None:
                os.remove(path)
            else:
                with real_open(path, "w", encoding="utf-8") as fp:
                    fp.write(code)
            sink = io.StringIO()
            spec = {"max_output": 20, "allowed_modules": ["math"], "raw": False, "broker": False, "memory_mb": 1, "cpu_seconds": 1, "fsize_mb": 1}
            with mock.patch.object(R, "open", redirected, create=True), mock.patch.object(R, "set_limits"), contextlib.redirect_stdout(sink):
                R.run(spec)
                restored = sys.stdout is sink
            out.append([sink.getvalue().replace(folder, "F"), restored])
    return out


GROUPS = {f.__name__: f for f in (scripts, constants, seccomp, profile, routing, results, protocol, bubblewrap, podman, runner_parts, runner_runs)}

# taken from the code before the cleanup (HEAD 4fd8a8a3)
EXPECTED = {
    "scripts": "8da4a140d066c08d",
    "constants": "f8090f3d179cdb04",
    "seccomp": "f7756d27c455ca87",
    "profile": "759f783c9526bfc9",
    "routing": "30222f95daf76f50",
    "results": "0694f589018ba2fa",
    "protocol": "950fa78b5a2cfcab",
    "bubblewrap": "04c06db28d47d095",
    "podman": "bb5bfe804f7346a1",
    "runner_parts": "dc09d028b5c27d60",
    "runner_runs": "134b63dddcabf9d3",
}


class Characterization(unittest.TestCase):
    def test_every_group_gives_what_it_gave_before(self):
        """Example: check_script over the corpus -> the digest taken before the cleanup."""
        self.assertEqual(sorted(GROUPS), sorted(EXPECTED))
        for name, group in GROUPS.items():
            with self.subTest(name):
                self.assertEqual(digest(group()), EXPECTED[name], name)


if __name__ == "__main__":
    if "--print" in sys.argv:
        for name, group in GROUPS.items():
            print('    "%s": "%s",' % (name, digest(group())))
    else:
        unittest.main()
