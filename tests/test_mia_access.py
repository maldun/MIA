"""MIA's AccessCheck (IF-410 v2, REQ-KOK-040, 041; G-V4.KOKORO T-06): one object with `account_of(request)` and `is_owner(account)`, built from her accounts and her
session service. It answers as her guard does: the account of the session cookie, None without one. Run with: python tests/test_mia_access.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "helpers", "mocks"))
sys.path.insert(0, os.path.join(HERE, "helpers"))

from flask import Flask                               # noqa: E402

import accounts                                       # noqa: E402
import accounts_api                                   # noqa: E402
import api_sessions                                   # noqa: E402
from if_102_storage import StorageMock                # noqa: E402


def seen_by(access, cookies=None):
    """what `access` says of a request that carries `cookies`"""
    with Flask(__name__).test_request_context("/", headers={"Cookie": "; ".join("%s=%s" % kv for kv in (cookies or {}).items())}):
        from flask import request
        return access.account_of(request)


class AccessCheckOfHerAccounts(unittest.TestCase):
    def setUp(self):
        self.store = StorageMock()
        accounts.create(self.store, "anna", "pw-anna-1", "setup")
        self.service = api_sessions.SessionService(self.store)
        self.cfg = {}
        self.access = accounts_api.AccessCheck(accounts.owner_check(self.cfg, self.store), lambda: self.service)

    def test_the_account_of_the_session_cookie_is_the_account_of_the_request(self):
        token = self.service.login("anna", "pw-anna-1")
        self.assertEqual(seen_by(self.access, {accounts_api.COOKIE: token}), "anna")

    def test_no_cookie_and_an_unknown_session_are_nobody(self):
        self.assertIsNone(seen_by(self.access))
        self.assertIsNone(seen_by(self.access, {accounts_api.COOKIE: "no-such-session"}))

    def test_without_a_session_service_nobody_is_logged_in(self):
        """the accounts switch of the web application is off: the guard sets no account either"""
        off = accounts_api.AccessCheck(accounts.owner_check(self.cfg, self.store), lambda: None)
        self.assertIsNone(seen_by(off, {accounts_api.COOKIE: "x"}))

    def test_the_owner_is_asked_at_each_call(self):
        accounts.create(self.store, "ben", "pw-ben-123", "setup")
        self.assertEqual((self.access.is_owner("anna"), self.access.is_owner("ben")), (True, False))
        self.cfg["owner_account"] = "ben"
        self.assertEqual((self.access.is_owner("anna"), self.access.is_owner("ben"), self.access.is_owner(None)), (False, True, False))

    def test_the_service_is_looked_up_at_each_call(self):
        """web_app builds the check before the accounts are installed"""
        holder = {"service": None}
        late = accounts_api.AccessCheck(lambda account: False, lambda: holder["service"])
        token = self.service.login("anna", "pw-anna-1")
        self.assertIsNone(seen_by(late, {accounts_api.COOKIE: token}))
        holder["service"] = self.service
        self.assertEqual(seen_by(late, {accounts_api.COOKIE: token}), "anna")


class WebAppHandsItIn(unittest.TestCase):
    def test_web_app_hands_make_services_her_access_check(self):
        """by syntax tree: the `access` of the make_services call is `_access`, which is an AccessCheck of accounts_api (not a stand-in object)"""
        import ast
        with open(os.path.join(os.path.dirname(HERE), "web_app.py"), encoding="utf-8") as fp:
            tree = ast.parse(fp.read())
        call = next(n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "make_services")
        self.assertEqual(ast.unparse(next(k.value for k in call.keywords if k.arg == "access")), "_access")
        made = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "_access")
        self.assertEqual(ast.unparse(made.value.func), "accounts_api.AccessCheck")

    def test_web_app_names_no_module_of_the_core_for_her_parts_and_tables(self):
        """K-mia is one AgentParts and one TableSet list, both from mia_registrations (REQ-KOK-040): web_app imports no registry module and no table definition itself"""
        with open(os.path.join(os.path.dirname(HERE), "web_app.py"), encoding="utf-8") as fp:
            text = fp.read()
        for name in ("agent_registry", "common_operations", "record_tables", "TableSet(", "AgentParts"):
            self.assertNotIn(name, text, name)
        for call in ("mia_registrations.registry()", "mia_registrations.tables()"):
            self.assertIn(call, text)


if __name__ == "__main__":
    unittest.main()
