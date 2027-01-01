"""
Acceptance tests of step trust while the graphs are read from a copy (G-V4.GRAPHAPI.CODE, TC-CODE-024, REQ-CODE-024, F-10, A-423). The real graph API
(`graph_api_v2.create_app` with `live`) on two file stores, asked over HTTP as the page asks; anna is the owner. No model, no sandbox.
Run with: python tests/acceptance/test_code_step_copy.py
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path[:0] = [REPO, os.path.join(REPO, "tests", "helpers")]

from markers import mark                       # noqa: E402
import accounts                                # noqa: E402
import graph_api_v2                            # noqa: E402
import graph_store_transfer as transfer        # noqa: E402
from graph_model import GraphModel             # noqa: E402
from mia_agent import Storage                  # noqa: E402
from storage_files import FileBackend          # noqa: E402

ORIGIN = "http://localhost"
GRAPH = {"id": "g1", "context_graph_id": "ctx", "testbench_id": "tb", "description": "one code step",
         "nodes": [{"id": "CODE", "data": {"type": "data", "value": "result = 1"}}, {"id": "C1", "data": {"type": "transform", "toolbox_id": "code.python"}}],
         "edges": [{"id": "e1", "from": "CODE", "to": "C1", "data": {"role": "code"}}]}


class TrustWithACopy(unittest.TestCase):
    def setUp(self):
        self.live, self.copy, people = (FileBackend(self.folder()) for _ in range(3))
        saved = GraphModel(Storage(self.live), author="anna").save_graph(GRAPH)
        self.assertTrue(saved.saved, saved)
        transfer.sync_store(self.live, self.copy)
        accounts.create(Storage(people), "anna", "pw-anna", "code-tests")
        app = graph_api_v2.create_app(self.copy, Storage(people), "files", (ORIGIN,), live=lambda: self.live, log=lambda line: None)
        self.web = app.test_client()
        self.assertEqual(self.web.post("/api/login", json={"user": "anna", "password": "pw-anna"}, headers={"Origin": ORIGIN}).status_code, 200)

    def folder(self):
        folder = tempfile.mkdtemp(prefix="code-copy-")
        self.addCleanup(shutil.rmtree, folder, True)
        return folder

    def ask(self, route):
        answer = self.web.post("/api/v2/graphs/g1/" + route, json={"step": "C1"}, headers={"Origin": ORIGIN})
        self.assertEqual(answer.status_code, 200, answer.get_json())
        return answer.get_json()

    def shown(self):
        return self.web.get("/api/v2/graphs/g1").get_json()["steps"]["C1"]["step_trust"]

    @mark.req("REQ-CODE-024")
    def test_the_page_shows_a_change_of_trust_at_once(self):
        """TC-CODE-024: with a copy set, trusting a step and taking it back each show in the next read, and the answer says `moved`.

        Example: trust-step -> copy "moved", the read shows the fingerprint by anna; untrust-step -> copy "moved", the read shows null.
        """
        # Given: the graph in both stores, the step not trusted
        self.assertIsNone(self.shown())
        # When: the owner trusts the step
        trusted = self.ask("trust-step")
        # Then: the answer says that the copy has it, and the read from the copy shows it
        self.assertEqual(trusted.get("copy"), "moved")
        self.assertEqual(self.shown(), {key: trusted[key] for key in ("fingerprint", "by", "time")})
        # When: the owner takes it back
        back = self.ask("untrust-step")
        # Then: the read shows no trust, and nothing is left for a sync
        self.assertEqual(back.get("copy"), "moved")
        self.assertIsNone(self.shown())
        self.assertEqual(transfer.lag(self.live, self.copy), {})

    @mark.req("REQ-CODE-024")
    def test_a_locked_copy_is_behind_until_the_next_sync(self):
        """TC-CODE-024: while the copy is locked the trust is kept in the live store and the answer says `behind`; the next sync carries it.

        Example: the lock held -> copy "behind", the read shows null; after sync_store the read shows the fingerprint.
        """
        # Given: a sync that holds the copy's lock
        with transfer.copy_lock(self.copy.root):
            # When: the owner trusts the step
            trusted = self.ask("trust-step")
        # Then: the trust is written, the copy does not have it yet
        self.assertEqual(trusted.get("copy"), "behind")
        self.assertIsNone(self.shown())
        # When: the next sync runs
        transfer.sync_store(self.live, self.copy)
        # Then: the read shows it
        self.assertEqual((self.shown() or {}).get("fingerprint"), trusted["fingerprint"])


if __name__ == "__main__":
    unittest.main()
