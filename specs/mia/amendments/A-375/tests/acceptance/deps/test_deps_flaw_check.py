"""TC-DEPS-007 to 010: the flaw check `tools/flaw_check.py` (G-V4.DEPS, A-380), against a stand-in of the service on the loopback address
that answers with recorded replies (data/osv_replies.json, TR-DEPS-002). The tool's interface these checks read: `--root DIR` (the tree whose
parts are checked), `--service URL`, `--json` (one object: `parts` with name, version, ecosystem, status clean | flawed | not_checked and
`flaws` with `ids` and `fixed`; `not_checked` with name and reason). Without `--json` it prints a text report.
Protected after the Plan gate. Run with: python tests/acceptance/deps/test_deps_flaw_check.py"""
import ast
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from test_deps_files import CORE, REPO, lock, norm, read, table_rows      # noqa: E402  (also puts tests/helpers on the path)
from markers import mark                                             # noqa: E402

TOOL = os.path.join(REPO, "tools", "flaw_check.py")
with open(os.path.join(HERE, "data", "osv_replies.json"), encoding="utf-8") as f:
    RECORDED = json.load(f)


class Service:
    """the stand-in. mode: recorded | clean | error | cut | shape | first_only (answers the first request only)"""

    def __init__(self, mode="recorded"):
        service = self
        self.mode, self.requests, self.count = mode, [], 0

        def known(query):
            package = query["package"]
            key = f"{package['ecosystem']}|{norm(package['name']) if package['ecosystem'] == 'PyPI' else package['name']}|{query['version']}"
            return [] if service.mode == "clean" else RECORDED["queries"].get(key, [])

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def answer(self, value):
                service.count += 1
                if service.mode == "error" or (service.mode == "first_only" and service.count > 1):
                    self.send_response(500)
                    self.end_headers()
                    return
                body = json.dumps({"unexpected": True} if service.mode == "shape" else value).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body[:len(body) // 2] if service.mode == "cut" else body)

            def do_POST(self):
                request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                service.requests.append((self.path, request))
                if self.path == "/v1/query":
                    ids = known(request)
                    self.answer({"vulns": [RECORDED["vulns"][i] for i in ids]} if ids else {})
                else:                                   # /v1/querybatch
                    self.answer({"results": [{"vulns": [{"id": i} for i in known(q)]} if known(q) else {} for q in request["queries"]]})

            def do_GET(self):
                service.requests.append((self.path, None))
                self.answer(RECORDED["vulns"].get(self.path.rsplit("/", 1)[-1], {}))

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


LOCK = """flask==3.1.0 \\
    --hash=sha256:{h}
ecdsa==0.19.0 \\
    --hash=sha256:{h}
idna==3.20 \\
    --hash=sha256:{h}
""".format(h="0" * 64)
RECORD = """| Library | Version | License | File here | From the package | SHA-256 of the file | SHA-256 of the package |
|---|---|---|---|---|---|---|
| socket.io-client | 4.7.5 | MIT | `socket.io.esm.min.js` | `dist/x` | `{h}` | `{h}` |

| File | Library | Version | Evidence |
|---|---|---|---|
| `socket.io.esm.min.js` | socket.io-parser | 4.2.4 | fixture |
""".format(h="0" * 64)
GRAPH = """| File | Library | Version | Licence | Size (bytes) | sha256 |
|---|---|---|---|---|---|
| `vis-network.min.js` | vis-network, standalone | 10.1.2 (released 2026-08-19) | MIT | 1 | `{h}` |
""".format(h="0" * 64)
LISTS = {"requirements.lock": LOCK, "deploy/Containerfile": "FROM x\nRUN pip install pip==26.2.2\n",
         "templates/static/vendor/VENDOR.md": RECORD, "graph_app/vendor/README.md": GRAPH}


class Tree(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="deps-flaw-")
        self.addCleanup(shutil.rmtree, self.root)
        for path, text in LISTS.items():
            self.write(path, text)

    def write(self, path, text):
        target = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(text)

    def run_tool(self, mode="recorded", root=None, url=None):
        service = Service(mode)
        self.addCleanup(service.close)
        done = subprocess.run([sys.executable, TOOL, "--root", root or self.root, "--service", url or service.url, "--json"],
                              capture_output=True, text=True, timeout=120)
        report = json.loads(done.stdout) if done.stdout.strip().startswith("{") else None
        return done, report, service

    def parts(self, report):
        self.assertIsNotNone(report, "the tool printed no report")
        return {(p["ecosystem"], norm(p["name"])): p for p in report["parts"]}


class Parts(Tree):
    @mark.req("REQ-DEPS-014", "REQ-DEPS-015")
    def test_every_delivered_part_is_named(self):
        """TC-DEPS-007 (REQ-DEPS-014, REQ-DEPS-015): on the repository the parts are the lock, the image's pip and the vendored libraries with what
        is built into them.
        Example: socket.io-parser appears as an npm part; vis-network's inner parts, the interpreter and the system packages are not checked."""
        # Given: the repository and a stand-in that knows no flaw
        done, report, _ = self.run_tool("clean", root=REPO)
        self.assertEqual(done.returncode, 0, done.stderr)
        # When: the expected parts are read from the lock, the Containerfile and the two records
        expected = {("PyPI", n): v for n, (v, _) in lock().items() if n != CORE}          # MIA's own core is in no database (A-375)
        expected[("PyPI", "pip")] = re.search(r"pip==([\d.]+)", read("deploy", "Containerfile")).group(1)
        vendor = read("templates", "static", "vendor", "VENDOR.md")
        for row in table_rows(vendor, "Library"):
            expected[("npm", norm(row["Library"]))] = row["Version"]
        for row in table_rows(vendor, "File"):
            if row["Library"] != "none":
                expected[("npm", norm(row["Library"]))] = row["Version"]
        for row in table_rows(read("graph_app", "vendor", "README.md"), "File"):
            expected[("npm", "vis-network")] = row["Version"].split()[0]
        # Then: the report names exactly these, and what it did not check
        self.assertEqual({k: p["version"] for k, p in self.parts(report).items()}, expected)
        unchecked = " ".join(e["name"].lower() for e in report["not_checked"])
        for word in ("vis-network", "python", "operating system"):
            self.assertIn(word, unchecked)
        self.assertTrue(all(e["reason"] for e in report["not_checked"]))


class Flaws(Tree):
    @mark.req("REQ-DEPS-017", "REQ-DEPS-018")
    def test_a_flaw_is_reported_once_with_its_fix(self):
        """TC-DEPS-008 (REQ-DEPS-017, REQ-DEPS-018): flask 3.1.0 has two flaws under four ids, ecdsa 0.19.0 two, one of them without a fix.
        Example: one entry with ids GHSA-68rp-wp8r-4726 and PYSEC-2026-2151, fixed 3.1.3."""
        # Given: the fixture tree
        # When: the tool runs
        done, report, _ = self.run_tool()
        parts = self.parts(report)
        flask, ecdsa = parts[("PyPI", "flask")], parts[("PyPI", "ecdsa")]
        # Then: each flaw once, with all its ids and the fixing version
        self.assertEqual((flask["status"], flask["version"], len(flask["flaws"])), ("flawed", "3.1.0", 2))
        by_id = {i: f for f in flask["flaws"] + ecdsa["flaws"] for i in f["ids"]}
        self.assertEqual(by_id["GHSA-68rp-wp8r-4726"], by_id["PYSEC-2026-2151"])
        self.assertEqual(by_id["PYSEC-2026-2151"]["fixed"], "3.1.3")
        self.assertEqual(by_id["GHSA-wj6h-64fc-37mp"]["fixed"], None)
        self.assertEqual(len(ecdsa["flaws"]), 2)
        self.assertEqual(parts[("npm", "socket-io-parser")]["status"], "flawed")
        self.assertEqual(parts[("PyPI", "idna")]["status"], "clean")

    @mark.req("REQ-DEPS-017")
    def test_the_text_report_says_the_same(self):
        """TC-DEPS-008 (REQ-DEPS-017): without --json the report names part, version, id and fix.
        Example: the lines for ecdsa hold `0.19.0` and `no fixed version`."""
        # Given: the stand-in with its recorded replies
        service = Service()
        self.addCleanup(service.close)
        # When: the tool runs without --json
        done = subprocess.run([sys.executable, TOOL, "--root", self.root, "--service", service.url], capture_output=True, text=True, timeout=120)
        # Then: the words a person needs are there
        for word in ("flask", "3.1.0", "PYSEC-2026-2151", "3.1.3", "ecdsa", "0.19.0", "no fixed version", "socket.io-parser", "not checked"):
            self.assertIn(word.lower(), done.stdout.lower())

    @mark.req("REQ-DEPS-016")
    def test_only_name_version_and_ecosystem_are_sent(self):
        """TC-DEPS-008 (REQ-DEPS-016): every request body holds packages and versions only, every other request a recorded flaw id.
        Example: `{"package": {"name": "flask", "ecosystem": "PyPI"}, "version": "3.1.0"}`."""
        # Given: a stand-in that records
        _, _, service = self.run_tool()
        self.assertTrue(service.requests)
        # When: every request is read
        for path, body in service.requests:
            if body is None:
                self.assertIn(path.rsplit("/", 1)[-1], RECORDED["vulns"])
                continue
            queries = body["queries"] if path == "/v1/querybatch" else [body]
            # Then: nothing but name, ecosystem and version
            for query in queries:
                self.assertEqual(set(query), {"package", "version"})
                self.assertEqual(set(query["package"]), {"name", "ecosystem"})

    @mark.req("REQ-DEPS-021")
    def test_the_exit_status(self):
        """TC-DEPS-008 (REQ-DEPS-021): 1 with a flaw, 0 without, 2 when a part was not asked.
        Example: an unreachable address gives 2."""
        # Given/When: the three cases
        flawed = self.run_tool("recorded")[0].returncode
        clean = self.run_tool("clean")[0].returncode
        silent = self.run_tool("error")[0].returncode
        # Then
        self.assertEqual((flawed, clean, silent), (1, 0, 2))


class Failures(Tree):
    @mark.req("REQ-DEPS-019")
    def test_an_unanswered_part_is_never_clean(self):
        """TC-DEPS-009 (REQ-DEPS-019): HTTP 500, a cut reply, a reply of the wrong shape and no listener leave every part not checked.
        Example: flask under `error` has status not_checked."""
        for case in ("error", "cut", "shape", "no listener"):
            with self.subTest(case=case):
                # Given: a service that does not answer
                url = None
                if case == "no listener":
                    gone = Service()
                    gone.close()
                    url = gone.url
                # When: the tool runs
                done, report, _ = self.run_tool("recorded" if url else case, url=url)
                # Then: nothing is called clean
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertEqual({p["status"] for p in self.parts(report).values()}, {"not_checked"})

    @mark.req("REQ-DEPS-019", "REQ-DEPS-021")
    def test_a_service_that_stops_half_way(self):
        """TC-DEPS-009 (REQ-DEPS-019): only the first request is answered; no part it did not answer for is clean, and the status is not 0.
        Example: with one query per part, the first part is answered and the rest are not_checked."""
        # Given: a service that answers once
        done, report, _ = self.run_tool("first_only")
        # When: the report is read
        statuses = [p["status"] for p in self.parts(report).values()]
        # Then: something is not checked and the run is not clean
        self.assertIn("not_checked", statuses)
        self.assertNotEqual(done.returncode, 0)

    @mark.req("REQ-DEPS-020")
    def test_an_unreadable_list_stops_the_check(self):
        """TC-DEPS-009 (REQ-DEPS-020): a missing or empty list is named and no report follows.
        Example: without requirements.lock: status 2, the message names it."""
        for path in LISTS:
            for case in ("missing", "empty"):
                with self.subTest(path=path, case=case):
                    # Given: the tree with one bad list
                    for name, text in LISTS.items():
                        self.write(name, text)
                    if case == "missing":
                        os.remove(os.path.join(self.root, path))
                    else:
                        self.write(path, "\n")
                    # When: the tool runs
                    done, report, _ = self.run_tool()
                    # Then: it stops and names the file
                    self.assertEqual(done.returncode, 2)
                    self.assertIn(os.path.basename(path), done.stderr + done.stdout)
                    self.assertIsNone(report)


class Alone(unittest.TestCase):
    @mark.req("REQ-DEPS-023")
    def test_the_standard_library_only(self):
        """TC-DEPS-010 (REQ-DEPS-023): every import of the tool is a standard library module.
        Example: `import urllib.request` passes, `import requests` is a finding."""
        # Given: the tool's source
        self.assertTrue(os.path.exists(TOOL), "tools/flaw_check.py does not exist")
        tree = ast.parse(read("tools", "flaw_check.py"))
        # When: its imports are listed
        names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        names |= {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        # Then: all from the standard library
        self.assertEqual(sorted(names - set(sys.stdlib_module_names)), [])

    @mark.req("REQ-DEPS-022")
    def test_nothing_calls_the_service_by_itself(self):
        """TC-DEPS-010 (REQ-DEPS-022): no gate or stage runs the tool, and no other code names the public service.
        Example: a `check flaws python3 tools/flaw_check.py` line in the quality gate is a finding."""
        # Given: the gates, the stages, the product modules, the tools and the unit tests
        self.assertTrue(os.path.exists(TOOL))
        gates = ["tools/quality_gate.sh", "tools/run_merge_gate.sh", "tools/regress.sh", "stages.yaml"]
        core = os.path.dirname(importlib.util.find_spec("mia_kokoro").origin)          # the installed core (A-375)
        code = [os.path.relpath(p, REPO) for pattern in ("*.py", "tools/*.py", "tools/*.sh", os.path.join(core, "**", "*.py"), "graph_app/**/*.js", "tests/*.py")
                for p in glob.glob(os.path.join(REPO, pattern), recursive=True)]
        self.assertTrue(any(os.path.basename(p) == "web_tools.py" for p in code if "site-packages" in p), "the core is not searched")
        # When: they are searched
        runs = [p for p in gates if os.path.exists(os.path.join(REPO, p)) and "flaw_check" in read(p)]
        names = [p for p in code if p != os.path.join("tools", "flaw_check.py") and "api.osv.dev" in read(p)]
        # Then: none
        self.assertEqual(runs, [])
        self.assertEqual(names, [])


if __name__ == "__main__":
    unittest.main()
