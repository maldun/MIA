"""
Acceptance test of the code tool's entry at MIA's start (G-V4.GRAPHAPI.CODE, TC-CODE-022, REQ-CODE-022, D-747, A-422). MIA's real web_app runs from a copy of
the checkout in a separate process, started through `start_backend()` of `__main__` and asked through Flask's test client (the helper of TR-TRANSFER-009).
No model and no sandbox is used. That MIA starts while the live store does not answer is TC-API-063.
Run with: python tests/acceptance/test_code_tool_start.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path[:0] = [REPO, os.path.join(REPO, "tests", "helpers")]

from markers import mark                                       # noqa: E402
from web_app_probe import checkout_with, last_json, run_main   # noqa: E402

START = """
first = %r
if first:
    accounts.create(wa._account_store, "anna", "pw-anna-1", "code-tests")
main.start_backend()
web = wa.app.test_client()
out = {"login": web.post("/api/login", json={"user": "anna", "password": "pw-anna-1"}).status_code}
def listed():
    return [[e["id"], e["trust"]] for e in web.get("/api/v2/toolbox").get_json() if e["id"] == "code.python"]
out["at_start"] = listed()
if first:
    origin = {"Origin": sorted(wa.allowed_origins)[0]}
    out["trusted"] = web.post("/api/v2/toolbox/code.python/trust", json={}, headers=origin).status_code
out["at_end"] = listed()
print(json.dumps(out))
"""


class CodeToolAtStart(unittest.TestCase):
    def start(self, folder, first):
        done = run_main(folder, START % first)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        out = last_json(done)
        self.assertEqual(out["login"], 200, out)
        return out

    @mark.req("REQ-CODE-022")
    def test_the_entry_is_there_untrusted_and_a_later_start_keeps_the_trust(self):
        """TC-CODE-022: after the first start the toolbox has the code tool, untrusted; after the owner trusted it, the next start leaves it trusted.

        Example: start -> code.python untrusted; anna trusts it; start again -> code.python trusted.
        """
        # Given: MIA with an empty data folder
        folder = checkout_with({"accounts_enabled": True, "store": "files"}, drop=("store", "copy", "autosync"))
        # When: it starts for the first time
        first = self.start(folder, True)
        # Then: the entry exists once and is untrusted
        self.assertEqual(first["at_start"], [["code.python", "untrusted"]])
        # When: the owner trusts it and MIA starts again
        self.assertEqual((first["trusted"], first["at_end"]), (200, [["code.python", "trusted"]]))
        # Then: it is still trusted
        self.assertEqual(self.start(folder, False)["at_start"], [["code.python", "trusted"]])


if __name__ == "__main__":
    unittest.main()
