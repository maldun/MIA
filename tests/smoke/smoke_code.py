"""
Smoke check SMOKE-CODE-001 of G-V4.GRAPHAPI.CODE (REQ-CODE-011, REQ-CODE-012; TR-CODE-003): a code step runs in the real sandbox, and only with the owner's trust.

On the owner's host (Deploy): the graph routes of the web app answer on a free local port, on a throw-away files store; Core runs the same store with
the host's bubblewrap. The skill verify_claim has one code step C1 added to its stored graph; its model steps are scripted, so no model server is used.
  1. C1 doubles its input 21. Before any trust the run is refused naming C1 and the sandbox is not called;
  2. the owner logs in and trusts the code tool and C1 over HTTP (IF-104 routes 18 and 16): the run is done and the sandbox gave 42;
  3. C1 is changed to read /etc/passwd, and the owner trusts it again: the run ends failed naming C1 (Core's status is `error`, as in
     TC-CODE-012), and nothing of the file is in the run record. The sandbox's check of the code text stops it before the contained space does (D-741).
MIA's own stores, accounts and run logs are never touched: everything lives in temporary folders that are removed afterwards. The stack in containers has
no sandbox (TD-24): there a code step is refused (REQ-CODE-009), which this check does not test. Protected: change only through a plan amendment.
Run with the MIA virtualenv, outside a container:
  python tests/smoke/smoke_code.py        (exit 0 = green, 1 = red, 2 = cannot run)
"""
import json
import logging
import os
import shutil
import socket
import sys
import tempfile
import threading
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
for path in (os.path.join(REPO, "tests", "acceptance"), os.path.join(REPO, "tests", "helpers", "mocks"), os.path.join(REPO, "tests", "helpers"), REPO):
    sys.path.insert(0, path)

OWNER, PASSWORD = "anna", "smoke-code-throw-away"
DOUBLE, PASSWD = "result = data['D1'] * 2", "result = open('/etc/passwd').read()"


class Watched:
    """the real sandbox; what it answered is kept"""

    def __init__(self, sandbox):
        self.sandbox, self.answers = sandbox, []

    def run(self, code, data=None, **options):
        self.answers.append(self.sandbox.run(code, data, **options))
        return self.answers[-1]

    def __getattr__(self, name):
        return getattr(self.sandbox, name)


class Owner:
    """the owner in the browser: a login, then posts with the session's cookie and the page's own origin"""

    def __init__(self, url):
        self.url, self.cookie = url, ""
        with self._open("/api/login", {"user": OWNER, "password": PASSWORD}) as answer:
            self.cookie = answer.headers["Set-Cookie"].split(";")[0]

    def _open(self, path, body):
        headers = {"Content-Type": "application/json", "Origin": self.url, "Cookie": self.cookie}
        return urllib.request.urlopen(urllib.request.Request(self.url + path, json.dumps(body).encode(), headers), timeout=10)

    def post(self, path, body):
        with self._open(path, body) as answer:
            return json.load(answer)


def serve(store_folder, people_folder):
    """the web app's graph routes on a free local port; returns (server, url)"""
    import accounts
    import graph_api_v2
    from mia_agent import Storage
    from storage_files import FileBackend
    from werkzeug.serving import make_server
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    people = Storage(FileBackend(people_folder))
    accounts.create(people, OWNER, PASSWORD, "smoke")
    with socket.create_server(("127.0.0.1", 0)) as free:
        port = free.getsockname()[1]
    url = "http://127.0.0.1:%d" % port
    server = make_server("127.0.0.1", port, graph_api_v2.create_app(FileBackend(store_folder), people, "files", (url,)), threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, url


def main():
    from sandbox import BubblewrapSandbox
    sandbox = Watched(BubblewrapSandbox())
    if not sandbox.available:
        print("cannot run: no sandbox on this host (bubblewrap)")
        return 2
    from call_recording import Recording, RecordingModel, ScriptedModel
    from core import Core
    from library import Library
    from run_store import INPUTS, LIBRARY, SKILLS, ThrowAwayStore, run_record, scripted_tools
    from test_code_step_record import GRAPH, SKILL, with_code_step

    store, people, runs = ThrowAwayStore(), tempfile.mkdtemp(prefix="smoke-code-"), tempfile.mkdtemp(prefix="smoke-code-")
    server, results = None, []

    def run():
        rec = Recording()
        core = Core(SKILLS, Library(LIBRARY), runs, model=RecordingModel(ScriptedModel(), rec), tools=scripted_tools(rec), graph_store=store, sandbox=sandbox)
        result = core.run(SKILL, INPUTS[SKILL], started_by="command")
        return result, run_record(core, result)

    try:
        store.save(with_code_step(DOUBLE))
        result, _ = run()
        results.append(("refused untrusted", result.status == "refused" and "C1" in str(result.error) and not sandbox.answers, "%s: %s" % (result.status, result.error)))

        server, url = serve(store.folder, people)
        owner = Owner(url)
        tool = owner.post("/api/v2/toolbox/code.python/trust", {})
        step = owner.post("/api/v2/graphs/%s/trust-step" % GRAPH, {"step": "C1"})
        results.append(("trusted over HTTP", tool["trust"] == "trusted" and step["trusted"] is True, "the tool and C1, by %s" % step["by"]))
        result, _ = run()
        gave = [(a.status, a.result) for a in sandbox.answers]
        results.append(("doubled", result.status == "done" and gave == [("ok", 42)], "%s, the sandbox gave %s" % (result.status, gave)))

        store.save(with_code_step(PASSWD))
        owner.post("/api/v2/graphs/%s/trust-step" % GRAPH, {"step": "C1"})
        result, record = run()
        answer = sandbox.answers[-1]
        with open("/etc/passwd", encoding="utf-8") as f:
            leaked = f.readline().strip() in json.dumps(record, ensure_ascii=False) or answer.result is not None
        results.append(("passwd contained", result.status == "error" and "failed ['C1']" in str(result.error) and len(sandbox.answers) == 2 and not leaked,
                        "%s: %s (the sandbox said %s)" % (result.status, str(result.error)[:120], answer.status)))
    except Exception as err:            # a part that raises is red with its reason
        results.append(("run", False, "%s: %s" % (type(err).__name__, str(err)[:160])))
    finally:
        if server:
            server.shutdown()
        store.close()
        for folder in (people, runs):
            shutil.rmtree(folder, ignore_errors=True)
    results.append(("stores removed", not any(os.path.exists(f) for f in (store.folder, people, runs)), store.folder))

    for name, ok, detail in results:
        print("%-20s %s  %s" % (name, "ok" if ok else "FAILED", detail))
    failed = sum(not ok for _, ok, _ in results)
    print("SMOKE-CODE-001:", "green" if not failed else "red (%d of %d parts failed)" % (failed, len(results)))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
