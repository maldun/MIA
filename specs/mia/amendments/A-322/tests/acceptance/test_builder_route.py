"""Acceptance tests of the build route (G-V4.BUILDER, A-293, protected after the plan gate): TC-API-090 to TC-API-095 on the real provider
`graph_api_v2.create_app` over the Flask test client, on a throw-away files store with the owner (made first) and a guest (as EDIT's checks).

The route's seam, fixed here: create_app(..., *, build=None) takes `build(name, data, graph_items, model) -> IF-107 record`; without it the
route runs the stored workflow (REQ-CGB-001). The route reads the document first (refusals of REQ-CGB-007, 008), then calls `build`, then
saves the accepted proposals as items marked proposed in one new version of the chosen context graph (IF-106 v0, saved form). These checks
give it a `build` that answers the fixed record of the IF-107 stub, so they check the route and not a model. The saved form needs the header
of IF-301 v6 (CONTEXT): the checks of the saved version run once CONTEXT is merged, as BUILDER's Implement does (DEP-6).
Run with: python tests/acceptance/test_builder_route.py"""
import io
import json
import time
import unittest
from unittest import mock

from builder_common import builder  # noqa: F401  (puts the paths in place)
from markers import mark
from if_107_builder_result import record, problems

ORIGIN = "http://127.0.0.1:5999"
DOC = b"Item 01 is named here.\n"
CONTEXT = {"id": "ctx.t", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "builder target", "nodes": [], "edges": []}


def fake_build(calls):
    def build(name, data, graph_items, model):
        calls.append((name, model))
        r = record("fixed")
        r["document"]["name"] = name
        r["model"] = "MP-full" if model == "full" else "MP-light"
        if model == "full":
            r["unmeasured"] = ["items and relations", "definitions and facts"]
        return r
    return build


class Route(unittest.TestCase):
    def setUp(self):
        import accounts
        import core_stores
        import graph_api_v2
        from graph_model import GraphModel
        from mia_agent import Storage
        self.backend = core_stores.fresh_backend("files", self)
        self.model = GraphModel(Storage(self.backend), "owner")
        self.model.save_graph(dict(CONTEXT))
        people = Storage(core_stores.fresh_backend("files", self))
        for name, made in (("owner", "2026-11-28T10:00:00Z"), ("guest", "2026-11-28T10:00:01Z")):
            with mock.patch("storage.utc_now", return_value=made):
                accounts.create(people, name, "pw-" + name, "builder-tests")
        self.calls = []
        self.app = graph_api_v2.create_app(self.backend, people, "files", allowed_origins=(ORIGIN,), build=fake_build(self.calls))

    def client(self, user=None):
        c = self.app.test_client()
        if user:
            answer = c.post("/api/login", json={"user": user, "password": "pw-" + user}, headers={"Origin": ORIGIN})
            self.assertEqual(answer.status_code, 200)
        return c

    def start(self, client, name="doc.md", data=DOC, graph="ctx.t", model="light"):
        answer = client.post("/api/builder/runs", data={"file": (io.BytesIO(data), name), "graph": graph, "model": model},
                             content_type="multipart/form-data", headers={"Origin": ORIGIN})
        return answer.status_code, answer.get_json(silent=True)

    def until_done(self, client, run):
        states = []
        for _ in range(100):
            answer = client.get("/api/builder/runs/%s" % run, headers={"Origin": ORIGIN})
            states.append(answer.get_json(silent=True))
            if states[-1] and states[-1].get("state") != "running":
                return states
            time.sleep(0.05)
        return states

    @mark.req("REQ-API-090", "REQ-API-091", "IF-106")
    def test_a_build_starts_and_answers_its_result(self):
        """TC-API-090, TC-API-091: the owner's start answers 202 with a run id; the state is running or done, and done carries the IF-107
        record, the graph and the new version 2.
        Example: start doc.md into ctx.t -> 202 {"run": ...}; finally {"state": "done", "graph": "ctx.t", "version": 2}."""
        # Given the owner's session and ctx.t at version 1
        owner = self.client("owner")
        # When the owner starts a build of doc.md
        status, body = self.start(owner)
        # Then 202 with a run id, and the build ends done with the record and version 2
        self.assertEqual(status, 202)
        last = self.until_done(owner, body["run"])[-1]
        self.assertEqual((last["state"], last["graph"], last["version"]), ("done", "ctx.t", 2))
        self.assertEqual(problems(last["result"]), [])
        self.assertEqual(self.calls, [("doc.md", "light")])

    @mark.req("REQ-API-092")
    def test_proposals_are_saved_as_items_marked_proposed(self):
        """TC-API-092: version 2 holds 31 steps and 6 connections, each with a source note "doc.md: ..." and the mark proposed naming the
        run, doc.md, its SHA-256 and the passages; version 1 is unchanged.
        Example: every step of version 2 has data.proposed.document == "doc.md"."""
        # Given a finished build of doc.md
        owner = self.client("owner")
        status, body = self.start(owner)
        self.assertEqual(status, 202, "the build route is not there")
        self.until_done(owner, body["run"])
        # When version 2 is read
        saved = self.model.read_graph("ctx.t", 2)
        import hashlib
        sha = hashlib.sha256(DOC).hexdigest()
        # Then 31 steps and 6 connections, each marked and with its source note
        self.assertEqual((len(saved["nodes"]), len(saved["edges"])), (31, 6))
        for part in saved["nodes"] + saved["edges"]:
            mark_ = part["data"]["proposed"]
            self.assertEqual((mark_["run"], mark_["document"], mark_["sha256"]), (body["run"], "doc.md", sha))
            self.assertTrue(part["data"]["source"].startswith("doc.md: "))
        # And version 1 is as it was
        self.assertEqual(self.model.read_graph("ctx.t", 1)["nodes"], [])

    @mark.req("REQ-API-093")
    def test_missing_categories_and_relations_are_added(self):
        """TC-API-093: the header of version 2 holds the categories item, definition and fact (each with the optional field proposed of
        input json) and the relation 'leads to' from item to item, and version 2 passes the rules of the context kind.
        Example: header categories ids == ["definition", "fact", "item"]."""
        # Given a finished build into ctx.t with an empty header
        owner = self.client("owner")
        status, body = self.start(owner)
        self.assertEqual(status, 202, "the build route is not there")
        self.until_done(owner, body["run"])
        # When the header of version 2 is read
        saved = self.model.read_graph("ctx.t", 2)
        # Then the three categories and the relation are there and no rule is broken
        self.assertEqual(sorted(c["id"] for c in saved["categories"]), ["definition", "fact", "item"])
        for c in saved["categories"]:
            self.assertIn({"name": "proposed", "input": "json"}, c["fields"])
        self.assertEqual(saved["relations"], [{"name": "leads to", "from": ["item"], "to": ["item"]}])
        import graph_rule_set
        self.assertEqual(graph_rule_set.rule_report(saved), [])

    @mark.req("REQ-API-090", "REQ-CGB-007", "REQ-CGB-008")
    def test_refused_documents_start_nothing(self):
        """TC-API-090 (refusals): unknown_format, no_text, not_utf8, unknown_graph and bad_model are 4xx with the code; build is never
        called and ctx.t stays at version 1.
        Example: notes.docx -> 422 {"error": "unknown_format"}."""
        # Given the owner's session
        owner = self.client("owner")
        # When five refused starts are sent; Then each answers its status and code
        for args, status, code in ((dict(name="notes.docx"), 422, "unknown_format"), (dict(data=b"  \n"), 422, "no_text"),
                                   (dict(name="latin.txt", data="ä".encode("latin-1")), 422, "not_utf8"),
                                   (dict(graph="ctx.none"), 404, "unknown_graph"), (dict(model="huge"), 422, "bad_model")):
            with self.subTest(code=code):
                got_status, body = self.start(owner, **args)
                self.assertEqual((got_status, (body or {}).get("error")), (status, code))
        # And nothing was built or saved
        self.assertEqual(self.calls, [])
        self.assertEqual([v["version"] for v in self.model.graph_versions("ctx.t")], [1])

    @mark.req("REQ-API-094")
    def test_there_is_no_route_for_manual_items(self):
        """TC-API-094: manual items are added in the editor; the builder has no route for them.
        Example: POST /api/builder/manual answers 404 or 405."""
        # Given the owner's session; When a manual item is posted to the builder
        answer = self.client("owner").post("/api/builder/manual", json={"name": "x", "source": "note"}, headers={"Origin": ORIGIN})
        # Then there is no such route
        self.assertIn(answer.status_code, (404, 405))

    @mark.req("REQ-API-095")
    def test_only_the_owner_builds(self):
        """TC-API-095: the guest's start answers 403, a start without a session 401; nothing is built.
        Example: guest -> 403."""
        # Given a guest and an anonymous client; When each starts a build
        guest_status, _ = self.start(self.client("guest"))
        anonymous_status, _ = self.start(self.client())
        # Then 403 and 401, and build was never called
        self.assertEqual((guest_status, anonymous_status), (403, 401))
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
