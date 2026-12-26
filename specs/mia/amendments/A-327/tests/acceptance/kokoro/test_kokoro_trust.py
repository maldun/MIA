"""TC-KOK-012: the trust rules hold for an agent other than MIA, and an agent can switch trusted code off (G-V4.KOKORO, A-327; owner 2026-12-19: today's rules).
Today's rules: an untrusted transform does not run (`untrusted`); code that MIA did not write runs only in the sandbox, without network and within its time budget;
a trusted transform runs in the agent's process. With the setting `trusted_code: False` (IF-406 v2) the trusted transform is refused (`trusted_code_off`).
Red until SEAMS T-02 (the set-up and its setting). Protected after the Plan gate. Run with: python tests/acceptance/kokoro/test_kokoro_trust.py"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402

OWNER = "owner"
DOUBLE = "def run(args):\n    return args['x'] * 2\n"


def transform(tid, code=DOUBLE):
    """the exchange form of a transform (REQ-WFM-055); every import is untrusted"""
    return json.dumps({"id": tid, "version": 1, "inputs": {"type": "object"}, "outputs": {"type": "number"}, "code": code})


def hello_toolbox(test, **settings):
    """the hello agent's toolbox with two transforms: hello.trusted (marked trusted by the owner) and hello.untrusted (as imported)"""
    services = kc.build(test, tempfile.mkdtemp(prefix="kok-trust-"), is_owner=lambda account: account == OWNER, **settings)
    box = kc.need(test, getattr(services, "toolbox", None), "the toolbox of the core's services (IF-406)", "SEAMS T-02")
    box.import_transform(transform("hello.trusted"), OWNER)
    box.set_trust("hello.trusted", "trusted", OWNER)
    box.import_transform(transform("hello.untrusted"), OWNER)
    return box


def refusal(box, tid):
    """the code of the toolbox's refusal of a run, or None when it ran"""
    toolbox = kc.module("toolbox")
    try:
        box.run(tid, {"x": 21})
    except toolbox.ToolboxError as refused:
        return refused.code
    return None


class TrustRules(unittest.TestCase):
    @mark.req("REQ-KOK-042", "REQ-KOK-045")
    def test_trusted_code_runs_and_can_be_switched_off(self):
        """TC-KOK-012 (REQ-KOK-042, REQ-KOK-045, IF-406 v2): the hello agent's trusted transform runs and its untrusted one is refused; with trusted_code False
        the trusted one is refused too and the untrusted one keeps its refusal.
        Example: hello.trusted with x=21 gives 42; hello.untrusted is `untrusted`; with trusted_code False hello.trusted is `trusted_code_off`."""
        # Given: the hello agent with a trusted and an untrusted transform, trusted code on (the default)
        box = hello_toolbox(self)
        # When: both run / Then: the trusted one runs in the agent's process, the untrusted one is refused
        self.assertEqual(box.run("hello.trusted", {"x": 21}), 42)
        self.assertEqual(refusal(box, "hello.untrusted"), "untrusted")
        # Given: the same agent with trusted code switched off
        box = hello_toolbox(self, trusted_code=False)
        # When: both run again / Then: both are refused, each for its own reason
        self.assertEqual((refusal(box, "hello.trusted"), refusal(box, "hello.untrusted")), ("trusted_code_off", "untrusted"))

    @mark.req("REQ-KOK-042")
    def test_code_the_agent_did_not_write_has_no_network_and_keeps_its_budget(self):
        """TC-KOK-012 (REQ-KOK-042): code that the hello agent did not write runs in the core's sandbox, in the agent's process without MIA: it reaches no address,
        not even this machine, and a script that does not end is stopped at its time budget. Skipped where this machine has no sandbox.
        Example: connections to 1.1.1.1:443 and 127.0.0.1:11434 both fail with OSError; `while True: pass` with a budget of 2 s ends as `timeout`."""
        # Given: the hello agent built on the core, and the core's sandbox
        kc.build(self, tempfile.mkdtemp(prefix="kok-sandbox-"))
        sandbox = kc.need(self, kc.module("sandbox"), "the core's sandbox", "FOLDER T-16")
        router = sandbox.create_router({})
        if not router.available:
            self.skipTest("no sandbox on this machine (bubblewrap or podman)")
        # When: a script tries to reach the internet and this machine, and a script never ends (wall only: no policy, full builtins)
        reach = router.run("import socket\nout = {}\nfor name, address in (('internet', ('1.1.1.1', 443)), ('local', ('127.0.0.1', 11434))):\n"
                           "    try:\n        socket.create_connection(address, timeout=2)\n        out[name] = 'REACHED'\n"
                           "    except OSError as e:\n        out[name] = 'OSError'\nresult = out", policy=False, raw=True, timeout=10)
        endless = router.run("while True:\n    pass\n", timeout=2)
        # Then: nothing was reached, and the endless script was stopped at its budget
        self.assertEqual((reach.status, reach.result), ("ok", {"internet": "OSError", "local": "OSError"}))
        self.assertEqual(endless.status, "timeout")


if __name__ == "__main__":
    unittest.main()
