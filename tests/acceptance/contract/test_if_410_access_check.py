"""IF-410 access check of an agent (agent to the core's graph web part): the contract suite runs against the mock check (stage 1) and the real check of MIA's accounts
(stage 2, skipped until G-V4.KOKORO.SEAMS hands it to the web part). Protected after the Plan gate (A-321). Run with: python tests/acceptance/contract/test_if_410_access_check.py"""
import os
import sys
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider         # noqa: E402
from markers import mark                             # noqa: E402

from if_410_access_check import guard         # noqa: E402

IF = "IF-410"


@contract
class AccessCheckContract(unittest.TestCase):
    @mark.req("IF-410", "REQ-KOK-026")
    @each_provider(IF)
    def test_an_owner_writes_and_another_account_only_reads(self, check):
        """TC-IF-410-01 golden 1: the owner may change; a second logged-in account may read and not change.
        Example: anna (owner) write -> 200; ben read -> 200; ben write -> 403 not_owner."""
        self.assertEqual(guard(check, {"account": "anna"}, write=True), (200, None))
        self.assertEqual(guard(check, {"account": "ben"}, write=False), (200, None))
        self.assertEqual(guard(check, {"account": "ben"}, write=True), (403, "not_owner"))

    @mark.req("IF-410", "REQ-KOK-027", "REQ-KOK-030")
    @each_provider(IF)
    def test_no_account_is_not_logged_in(self, check):
        """TC-IF-410-02 golden 2: a request with no account is 401 not_logged_in, for a read and a write; a check that raises changes nothing (500).
        Example: {"account": None} read -> 401."""
        # Given: requests with no account, then a check that raises / When: the guard answers / Then: 401, 401, 500
        self.assertEqual(guard(check, {"account": None}, write=False), (401, "not_logged_in"))
        self.assertEqual(guard(check, {}, write=True), (401, "not_logged_in"))
        check.account_of = lambda request: 1 / 0
        self.assertEqual(guard(check, {"account": "anna"}, write=False), (500, "check_failed"))

    @mark.req("IF-410", "REQ-KOK-028")
    @each_provider(IF)
    def test_a_change_of_owner_takes_effect_on_the_next_request(self, check):
        """TC-IF-410-03 golden 3: the agent makes ben an owner while the page is open; his next write is allowed.
        Example: ben write -> 403, then owners += ben, ben write -> 200."""
        self.assertEqual(guard(check, {"account": "ben"}, write=True), (403, "not_owner"))
        check.owners.add("ben")
        self.assertEqual(guard(check, {"account": "ben"}, write=True), (200, None))


if __name__ == "__main__":
    unittest.main()
