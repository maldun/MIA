"""The graph web part asks the agent's access object for every request (IF-410 v2; G-V4.KOKORO.FOLDER T-17, REQ-KOK-026 to 030, 036). Files backend in a fresh
folder per test. Run with: python tests/test_graph_web_access.py"""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "helpers"))

from flask import Flask                                   # noqa: E402

from markers import mark                                  # noqa: E402
from mia_kokoro.web import graph_api, graph_api_v2        # noqa: E402
from storage import Storage                               # noqa: E402
from storage_files import FileBackend                     # noqa: E402
from workflow_library import WorkflowLibrary              # noqa: E402

ORIGIN = "http://localhost"
HEADERS = {"Origin": ORIGIN}
GRAPH_ROUTES = (("get", "/api/v2/me"), ("get", "/api/v2/graphs"), ("put", "/api/v2/graphs/g"), ("get", "/api/builder/runs/x"), ("post", "/api/builder/runs"),
                ("get", "/api/workflows"), ("put", "/api/workflows/w"))


class Agent:
    """an agent's check: the header X-Account is the login; `owners` may be changed while the page is open"""

    def __init__(self, owners=("anna",)):
        self.owners, self.asked = set(owners), 0

    def account_of(self, request):
        self.asked += 1
        return request.headers.get("X-Account")

    def is_owner(self, account):
        return account in self.owners


class Broken(Agent):
    def __init__(self, fails):
        super().__init__()
        self.fails = fails

    def account_of(self, request):
        if self.fails == "account_of":
            raise RuntimeError("the login is down")
        return super().account_of(request)

    def is_owner(self, account):
        raise RuntimeError("the owner rule is down")


class Web(unittest.TestCase):
    def setUp(self):
        root = tempfile.mkdtemp(prefix="access-")
        self.addCleanup(shutil.rmtree, root, True)
        self.backend = FileBackend(root)

    def client(self, access):
        app = Flask("web-access")
        app.register_blueprint(graph_api_v2.create_graph_v2_blueprint(self.backend, "files", access, lambda: [ORIGIN]))
        app.register_blueprint(graph_api_v2.create_builder_blueprint(self.backend, access, lambda: [ORIGIN]))
        app.register_blueprint(graph_api.create_graph_blueprint(WorkflowLibrary(Storage(self.backend)), access))
        return app.test_client()

    def send(self, web, method, path, account=None):
        headers = dict(HEADERS, **({"X-Account": account} if account else {}))
        answer = web.open(path, method=method.upper(), json={"doc": {"nodes": [], "edges": []}}, headers=headers)
        return answer.status_code, (answer.get_json() or {}).get("error") if isinstance(answer.get_json(), dict) else None


class NoAccount(Web):
    @mark.req("REQ-KOK-027", "REQ-KOK-029")
    def test_every_route_asks_and_answers_not_logged_in(self):
        """Example: a request without a login -> 401 not_logged_in on each route, and the check is asked once per request."""
        access = Agent()
        web = self.client(access)
        self.assertEqual([self.send(web, m, p) for m, p in GRAPH_ROUTES], [(401, "not_logged_in")] * len(GRAPH_ROUTES))
        self.assertEqual(access.asked, len(GRAPH_ROUTES))


class Owners(Web):
    @mark.req("REQ-KOK-026")
    def test_another_account_reads_and_does_not_write(self):
        """Example: ben lists the graphs (200) and is refused 403 not_owner on a save in the stored and in the document form; nothing is stored."""
        web = self.client(Agent())
        self.assertEqual(self.send(web, "get", "/api/v2/graphs", "ben")[0], 200)
        self.assertEqual(self.send(web, "get", "/api/workflows", "ben")[0], 200)
        self.assertEqual(self.send(web, "put", "/api/v2/graphs/g", "ben"), (403, "not_owner"))
        self.assertEqual(self.send(web, "put", "/api/workflows/w", "ben"), (403, "not_owner"))
        self.assertEqual(self.backend.ids("workflows"), [])

    @mark.req("REQ-KOK-028")
    def test_a_new_owner_writes_at_once(self):
        """Example: ben save -> 403; the agent adds ben to the owners; the next save -> 200."""
        access = Agent()
        web = self.client(access)
        self.assertEqual(self.send(web, "put", "/api/workflows/w", "ben")[0], 403)
        access.owners.add("ben")
        self.assertEqual(self.send(web, "put", "/api/workflows/w", "ben")[0], 200)

    @mark.req("REQ-KOK-029")
    def test_me_says_what_the_agent_says(self):
        """Example: anna -> {"user": "anna", "owner": true}; ben -> owner false."""
        web = self.client(Agent())
        answers = [web.get("/api/v2/me", headers={"X-Account": name}).get_json() for name in ("anna", "ben")]
        self.assertEqual(answers, [{"user": "anna", "owner": True}, {"user": "ben", "owner": False}])


class FailingCheck(Web):
    @mark.req("REQ-KOK-030")
    def test_a_failing_account_of_answers_check_failed_on_every_route(self):
        """Example: account_of raises -> 500 check_failed on each route, nothing stored."""
        web = self.client(Broken("account_of"))
        with self.assertLogs("mia_kokoro.web.access", "ERROR"):
            answers = [self.send(web, m, p, "anna") for m, p in GRAPH_ROUTES]
        self.assertEqual(answers, [(500, "check_failed")] * len(GRAPH_ROUTES))
        self.assertEqual(self.backend.ids("workflows"), [])

    @mark.req("REQ-KOK-030")
    def test_a_failing_owner_rule_changes_nothing(self):
        """Example: is_owner raises -> 500 check_failed on a write, on /me and on the build route; nothing stored."""
        web = self.client(Broken("is_owner"))
        with self.assertLogs("mia_kokoro.web.access", "ERROR"):
            answers = [self.send(web, m, p, "anna") for m, p in (("put", "/api/workflows/w"), ("put", "/api/v2/graphs/g"), ("get", "/api/v2/me"),
                                                                 ("get", "/api/builder/runs/x"))]
        self.assertEqual(answers, [(500, "check_failed")] * 4)
        self.assertEqual(self.backend.ids("workflows"), [])


class ReadCopy(Web):
    @mark.req("REQ-KOK-029")
    def test_a_read_copy_needs_what_keeps_it_in_step(self):
        """Example: live= without transfer= -> ValueError; an unknown setting -> TypeError."""
        with self.assertRaises(ValueError):
            graph_api_v2.create_graph_v2_blueprint(self.backend, "files", Agent(), lambda: [], live=lambda: self.backend)
        with self.assertRaises(TypeError):
            graph_api_v2.create_graph_v2_blueprint(self.backend, "files", Agent(), lambda: [], lives=None)


if __name__ == "__main__":
    unittest.main()
