"""Documents stay on the host (G-V4.BUILDER, A-304, protected after install): TC-CGB-051 (HR-015, NFR-24; TR-BUILDER-010).

A builder run reads a document holding the marker M-7f3a on MP-light inside a throw-away container on the stack network, started by
tools/smoke_in_stack.sh. In the container every connection attempt is logged and every one but to the host name `ollama` is refused (a guard
on `socket`, installed before anything is imported that connects); every payload sent is searched for the marker and attributed to the
host it went to. Green: no attempt but to `ollama`, no refusal, and the marker went to `ollama` and nowhere else.

Two checks:
- HostGuard (always runs, no model, no container): the guard logs and refuses a connection to another host and attributes the marker; a
  run on a local stand-in for `ollama` shows the guard can fail (TR-BUILDER-009).
- TC-CGB-051 (real model, stage 3): only when MIA_BUILDER_NETCHECK=1 (the shared Ollama server; tell the running sessions first, CLAUDE.md),
  with podman, the image MIA_IMAGE, the network (MIA_PROJECT, default mia) and the model server named in MIA_BUILDER_OLLAMA (default
  http://ollama:11434, a name of the stack network). Skipped naming what is missing; the container run is bounded (TIMEOUT s).
Inside the container the file runs as `python tests/acceptance/test_builder_host_only.py --inside [--ollama URL]` and prints one JSON line.
Run with: MIA_BUILDER_NETCHECK=1 MIA_IMAGE=<image> /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_builder_host_only.py"""
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import unittest
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from builder_common import REPO  # noqa: E402
from markers import mark          # noqa: E402

MARKER = "M-7f3a"
ALLOWED = ("ollama",)
TIMEOUT = 900                      # s: one document on MP-light, with the model's loading; the container is stopped after it
DOCUMENT = ("Peer review checks a paper before it is published. The reference code is %s. A citation is a reference to a source.\n" % MARKER)


class HostGuard:
    """logs every connection attempt and every payload on `socket`; refuses a connection to a host not in `allowed`. `names` maps a host name
    to an address where the name does not resolve (a stand-in for `ollama` off the stack network)."""

    def __init__(self, allowed=ALLOWED, names=None, marker=MARKER):
        self.allowed, self.names, self.marker = set(allowed), dict(names or {}), marker.encode()
        self.attempts, self.refused, self.sent_to = [], [], set()
        self._known, self._to = {}, {}               # address -> host name from getaddrinfo; socket -> host name of its connect
        self._real = {}

    def install(self):
        real_getaddrinfo, guard = socket.getaddrinfo, self
        self._real = {k: getattr(socket.socket, k) for k in ("connect", "connect_ex", "send", "sendall")}

        def getaddrinfo(host, *args, **kwargs):
            if host in guard.names:
                host_ip = guard.names[host]
                found = real_getaddrinfo(host_ip, *args, **kwargs)
            else:
                found = real_getaddrinfo(host, *args, **kwargs)
            for item in found:
                guard._known[item[4][0]] = host
            return found

        def connect(sock, address, original):
            name = guard._known.get(address[0], address[0]) if isinstance(address, tuple) else str(address)
            guard.attempts.append(name)
            if name not in guard.allowed:
                guard.refused.append(name)
                raise ConnectionRefusedError("host-only guard: %s is not the model server" % name)
            guard._to[id(sock)] = name
            return original(sock, address)

        def sender(original):
            def send(sock, data, *args):
                if guard.marker in bytes(data):
                    guard.sent_to.add(guard._to.get(id(sock), "unknown"))
                return original(sock, data, *args)
            return send

        socket.getaddrinfo = getaddrinfo
        self._real_getaddrinfo = real_getaddrinfo
        for k in ("connect", "connect_ex"):
            original = self._real[k]
            setattr(socket.socket, k, (lambda original: lambda sock, address: connect(sock, address, original))(original))
        for k in ("send", "sendall"):
            setattr(socket.socket, k, sender(self._real[k]))
        return self

    def uninstall(self):
        socket.getaddrinfo = self._real_getaddrinfo
        for k, original in self._real.items():
            setattr(socket.socket, k, original)

    def log(self):
        return {"attempts": sorted(set(self.attempts)), "refused": sorted(set(self.refused)), "marker_sent_to": sorted(self.sent_to)}


def app_chat(ollama):
    """the app's own wiring of the builder's model (web_app.py): `context_builder.model_for` over `pipeline_model.OllamaModel`, whose profiles are the
    stack's configuration (deploy/setup_cfg.compose.json: version, version_light and their options) as the Communicator reads them"""
    import context_builder
    import ollama as ollama_package
    import pipeline_model
    with open(os.path.join(REPO, "deploy", "setup_cfg.compose.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    profiles = {"full": (cfg["version"], cfg.get("llm_options")), "light": (cfg["version_light"], cfg.get("llm_options_light"))}
    model = pipeline_model.OllamaModel(ollama_package.Client(host=ollama), profiles.get, lambda: profiles["full"])
    return context_builder.model_for(model)


def inside(ollama):
    """in the container: the guard on, one builder run on the document, the log printed as one JSON line; exit code 0 when the run ended"""
    guard = HostGuard().install()
    outcome = {}
    try:
        sys.path.insert(0, REPO)
        import context_builder
        record = context_builder.build("marker.md", DOCUMENT.encode(), app_chat(ollama), "light")
        outcome = {"run": "done", "proposals": len(record["proposals"]), "model": record["model"]}
    except Exception as err:
        outcome = {"run": "failed", "error": "%s: %s" % (type(err).__name__, err)}
    guard.uninstall()
    print(json.dumps(dict(outcome, **guard.log())))
    return 0 if outcome["run"] == "done" else 1


class HostGuardCheck(unittest.TestCase):
    @mark.req("HR-015")
    def test_the_guard_logs_refuses_and_attributes_the_marker(self):
        """HostGuard (the instrument of TC-CGB-051, TR-BUILDER-009): on a local stand-in for `ollama`, a payload with the marker to `ollama`
        is attributed to it, a connection to another host is refused and logged.
        Example: connect to ollama:PORT and send M-7f3a -> marker_sent_to ['ollama']; connect to 127.0.0.1:PORT -> refused ['127.0.0.1']."""
        # Given a local server and a guard that lets only `ollama` (resolved to the local server) through
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(2)
        port = server.getsockname()[1]
        threading.Thread(target=lambda: [server.accept() for _ in range(1)], daemon=True).start()
        guard = HostGuard(names={"ollama": "127.0.0.1"}).install()
        try:
            # When the marker is sent to ollama and a connection to another host is tried
            allowed = socket.create_connection(("ollama", port), timeout=5)
            allowed.sendall(("hello %s" % MARKER).encode())
            allowed.close()
            with self.assertRaises(ConnectionRefusedError):
                socket.create_connection(("127.0.0.1", port), timeout=5)
        finally:
            guard.uninstall()
            server.close()
        # Then the log holds both attempts, the refusal, and the marker only at ollama
        self.assertEqual(guard.log(), {"attempts": ["127.0.0.1", "ollama"], "refused": ["127.0.0.1"], "marker_sent_to": ["ollama"]})


def missing():
    """what the real check needs and the machine lacks, or None"""
    if os.environ.get("MIA_BUILDER_NETCHECK") != "1":
        return "stage 3: set MIA_BUILDER_NETCHECK=1 (it uses the shared Ollama server; tell the running sessions first)"
    if shutil.which("podman") is None:
        return "podman is not installed"
    image, network = os.environ.get("MIA_IMAGE"), "%s_default" % os.environ.get("MIA_PROJECT", "mia")
    if not image:
        return "MIA_IMAGE (a MIA image with the ollama package) is not set"
    if subprocess.run(["podman", "image", "exists", image], capture_output=True).returncode != 0:
        return "no image %s" % image
    if subprocess.run(["podman", "network", "exists", network], capture_output=True).returncode != 0:
        return "no network %s (start the stack: deploy/up.sh)" % network
    return None


class HostOnly(unittest.TestCase):
    @mark.req("HR-015")
    def test_TC_CGB_051_the_document_stays_on_the_host(self):
        """TC-CGB-051: a builder run on MP-light reads a document with the marker M-7f3a in a container on the stack network that may reach
        only `ollama`: no other connection is tried, and the marker is in requests to the model server only.
        Example: the log is {"attempts": ["ollama"], "refused": [], "marker_sent_to": ["ollama"], "run": "done"}."""
        reason = missing()
        if reason:
            self.skipTest(reason)
        # Given the throw-away container of tools/smoke_in_stack.sh on the stack network
        url = os.environ.get("MIA_BUILDER_OLLAMA", "http://ollama:11434")
        self.assertEqual(urlparse(url).hostname, "ollama", "the check names the model server by its stack name `ollama`")
        # When the run is made in it
        got = subprocess.run(["bash", os.path.join(REPO, "tools", "smoke_in_stack.sh"), "--image", os.environ["MIA_IMAGE"],
                              "tests/acceptance/test_builder_host_only.py", "--inside", "--ollama", url],
                             capture_output=True, text=True, timeout=TIMEOUT, cwd=REPO)
        if got.returncode == 2:
            self.skipTest("the container cannot run: " + got.stdout.strip())
        log = json.loads(got.stdout.strip().splitlines()[-1])
        # Then no connection but to ollama was tried, none was refused, and the marker went to ollama only
        self.assertEqual((log["run"], log["attempts"], log["refused"], log["marker_sent_to"]), ("done", ["ollama"], [], ["ollama"]), got.stdout)


if __name__ == "__main__":
    if "--inside" in sys.argv:
        sys.exit(inside(sys.argv[sys.argv.index("--ollama") + 1] if "--ollama" in sys.argv else "http://ollama:11434"))
    unittest.main()
