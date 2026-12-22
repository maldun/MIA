"""TC-KOK-003: the graph web part keeps no accounts; it asks the agent's access check (IF-410 v2, one object `access`) for every request (G-V4.KOKORO, A-327).
Red until FOLDER T-17 (the web part takes `access` in place of `is_owner` and MIA's session lookup) and SEAMS T-02 (the set-up). Protected after the Plan gate.
Run with: python tests/acceptance/kokoro/test_kokoro_web_part.py"""
import glob
import inspect
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402

ORIGIN = "http://localhost"
# MIA's modules for accounts, logins and sessions (reuse map, T-06): the web part may import none of them
ACCOUNT_MODULES = {"accounts", "accounts_api", "api_sessions", "internal_auth", "first_account"}
STORED_WORDS = ("account", "session", "password")


class DenyAll:
    """an agent's check (IF-410 v2) that logs nobody in; it counts how often the web part asks"""

    def __init__(self):
        self.asked = 0

    def account_of(self, request):
        self.asked += 1
        return None

    def is_owner(self, account):
        return False


class WebPart(unittest.TestCase):
    @mark.req("REQ-KOK-029")
    def test_the_graph_web_part_keeps_no_accounts(self):
        """TC-KOK-003 (REQ-KOK-029, IF-410 v2): with a check that denies everybody, every request of three accounts is refused, the part asks the check each time,
        stores no account, password or session, sets no cookie and imports no module of MIA's accounts.
        Example: anna, ben and cleo each send GET /api/v2/graphs and PUT /api/v2/graphs/g1 with a MIA session cookie -> six times 401, the check asked six times."""
        # Given: the graph web part built with the agent's access object, on the store of a fresh agent that has no accounts
        web = kc.need(self, kc.module("graph_api_v2"), "the graph web part (graph_api_v2)", "FOLDER T-17")
        kc.need(self, "access" in inspect.signature(web.create_graph_v2_blueprint).parameters,
                "the graph web part that takes the agent's access object (IF-410 v2)", "FOLDER T-17")
        from flask import Flask
        work = tempfile.mkdtemp(prefix="kok-web-")
        services = kc.build(self, work)
        access = DenyAll()
        app = Flask("kokoro-web-part")
        app.register_blueprint(web.create_graph_v2_blueprint(services.backend, "files", access, lambda: [ORIGIN]))
        client = app.test_client()
        # When: three accounts send a read and a write each, carrying what MIA's login would carry
        answers = []
        for account in ("anna", "ben", "cleo"):
            client.set_cookie("session", "mia-session-of-" + account)
            headers = {"Origin": ORIGIN, "X-Account": account}
            answers.append(client.get("/api/v2/graphs", headers=headers))
            answers.append(client.put("/api/v2/graphs/g1", json={"id": "g1"}, headers=headers))
        # Then: all six are refused as not logged in, the check was asked for each, and the part keeps nothing of an account
        self.assertEqual([a.status_code for a in answers], [401] * 6)
        self.assertEqual(access.asked, 6)
        self.assertEqual([a.headers.get("Set-Cookie") for a in answers], [None] * 6)
        stored = [os.path.join(folder, name) for folder, dirs, files in os.walk(work) for name in dirs + files
                  if any(word in name.lower() for word in STORED_WORDS)]
        self.assertEqual(stored, [])
        # every file of the web part, not only the module of the v2 routes (A-365: the part is the folder mia_kokoro/web)
        part = glob.glob(os.path.join(os.path.dirname(web.__file__), "*.py"))
        self.assertTrue({"access.py", "graph_api_v2.py"} <= {os.path.basename(path) for path in part}, part)
        self.assertEqual(sorted(set().union(*(kc.imports_of(path) for path in part)) & ACCOUNT_MODULES), [])


if __name__ == "__main__":
    unittest.main()
