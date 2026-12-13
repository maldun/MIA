"""
Acceptance tests of G-V4.CONTEXT's API part (N-2.1 API and accounts): TC-API-069 and TC-API-070 of specs/mia/goals/G-V4.CONTEXT/test-spec.md,
under TR-CONTEXT-001 (exact values), 002 (ctx.lookup of round 06) and 004 (a throw-away files store through the real Storage layer and the real
Workflow management). Written in Plan step 4 part 2 (amendment A-230), in the style of G-V4.EDIT's tests/acceptance/test_edit_backend.py: the real
provider graph_api_v2.create_app(backend, accounts_store, store, allowed_origins) over the Flask test client, accounts `owner` (made first, the
owner) and `guest`. TC-API-070 also carries TD-120's target (D-656): route 8 names the record check's refusal when no rule is broken.
Until T-04 builds the context entry, the editable context kind and the refusal in route 8, the cases fail by assertion (red).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_context_api.py
"""
import copy
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path[:0] = [REPO, os.path.join(TESTS, "helpers"), TESTS]

from markers import mark          # noqa: E402
import context_graphs as ctx      # noqa: E402
import core_stores                # noqa: E402
import edit_fixtures as fx        # noqa: E402

ORIGIN = "http://localhost"
# the context entry of the kinds answer (REQ-API-067): labels and messages of prototype round 06 (graph_profiles_proto._CONTEXT at 079eb7e9)
SOURCE = {"name": "source", "label": "source note (where this comes from)", "input": "text", "required": True, "message": "Every item needs a source note."}
RELATION = {"name": "relation", "label": "relation", "input": "choice", "list": "relations", "required": True, "message": "A connection needs a relation."}
CONTEXT_ENTRY = {"rules": ctx.CONTEXT_RULES, "runs": False, "editable": True, "types_from": "header", "node_types": [],
                 "node_fields": [SOURCE], "connection_fields": [RELATION, SOURCE]}
CITES = {"name": "cites", "from": ["source"], "to": ["source"]}       # the new relation of TC-API-070 (sources citing sources)


def tearDownModule():
    core_stores.stop_database()


class Provider:
    """graph_api_v2.create_app on `backend`, accounts owner (first, the owner) and guest; one test client per login (as test_edit_backend.py)"""

    def __init__(self, test, backend):
        import accounts
        import graph_api_v2
        from mia_agent import Storage
        self.accounts_store = Storage(core_stores.fresh_backend("files", test))
        for name, made in (("owner", "2026-11-28T10:00:00Z"), ("guest", "2026-11-28T10:00:01Z")):
            with mock.patch("storage.utc_now", return_value=made):        # owner first, whatever the clock does
                accounts.create(self.accounts_store, name, "pw-" + name, "context-tests")
        self.app = graph_api_v2.create_app(backend, self.accounts_store, "files", allowed_origins=(ORIGIN,))

    def login(self, user):
        client = self.app.test_client()
        answer = client.post("/api/login", json={"user": user, "password": "pw-" + user}, headers={"Origin": ORIGIN})
        assert answer.status_code == 200, (user, answer.status_code)
        return client


def call(client, method, path, body=None):
    """(status, JSON body) of one request; an exception inside the provider is answered as (500, its text), so a missing part fails by assertion"""
    try:
        answer = client.open(path, method=method, json=body, headers={"Origin": ORIGIN})
    except Exception as err:
        return 500, {"raised": "%s: %s" % (type(err).__name__, err)}
    return answer.status_code, answer.get_json(silent=True)


def body_of(graph, header=False):
    """the graph body of check and save: description, steps, connections; with `header` also categories, relations and budget"""
    out = {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}
    if header:
        out.update({k: copy.deepcopy(graph[k]) for k in ("categories", "relations", "budget") if k in graph})
    return out


def lookup_store(test):
    """a fresh files store holding ctx.lookup at version 1, saved through the real Workflow management (TR-CONTEXT-004)"""
    backend = core_stores.fresh_backend("files", test)
    fx.save_graph(backend, ctx.lookup())
    return backend


class ContextEntry(unittest.TestCase):

    @mark.req("REQ-API-067")
    def test_TC_API_069_the_editor_profile_of_the_context_kind(self):
        """TC-API-069: the kinds answer describes context as editable, with step types from the header, a required source note per item and a
        required relation from the header; its rules are the eight of REQ-GTB-035.
        Example: guest -> kinds.context = {rules: the eight, runs: false, editable: true, types_from: "header", node_types: [], node_fields: [source],
        connection_fields: [relation, source]}."""
        import graph_rule_set
        # Given the backend on a throw-away files store, and the second account
        api = Provider(self, core_stores.fresh_backend("files", self))
        guest = api.login("guest")
        # When it asks the kinds route
        status, answer = call(guest, "GET", "/api/v2/kinds")
        # Then the entry context is exactly CONTEXT's profile: editable, types from the header, the source note, the relation from the header
        self.assertEqual(status, 200, answer)
        self.assertEqual(answer["kinds"]["context"], CONTEXT_ENTRY)
        # And its rules are the eight of REQ-GTB-035, as the registry of IF-301 lists them
        self.assertEqual(answer["kinds"]["context"]["rules"], graph_rule_set.kinds()["context"]["rules"])


class HeaderInTheBody(unittest.TestCase):

    @mark.req("REQ-API-068", "HR-008")
    def test_TC_API_070_the_header_in_the_graph_body(self):
        """TC-API-070: a check of ctx.lookup with budget 0 reports budget; a save with a new relation makes a version that holds it; a save without
        the three header fields keeps the stored ones. With TD-120's target (D-656): with no rule broken, the check names the record check's
        refusal as the save does; a context step without a required field is named by the rule category alone.
        Example: budget 0 -> {"rules": [budget ["budget"]]}; relations + cites -> version 2 with three relations; no header fields -> version 3,
        budget 800; plan.b with step.b's tool "" -> {"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}."""
        # Given ctx.lookup at version 1 (budget 800, relations supports and about) in a throw-away files store, and the owner
        backend = lookup_store(self)
        owner = Provider(self, backend).login("owner")
        stored = ctx.lookup()
        # When the owner checks it with the budget 0
        status, checked = call(owner, "POST", "/api/v2/graphs/ctx.lookup/check", {"graph": dict(body_of(stored, header=True), budget=0)})
        # Then the report is exactly the rule budget naming budget
        self.assertEqual((status, checked), (200, {"rules": [ctx.item("budget", ["budget"])]}))
        # When the owner saves it with the new relation cites and nothing else changed
        with_cites = dict(body_of(stored, header=True), relations=ctx.RELATIONS + [CITES])
        status, saved = call(owner, "PUT", "/api/v2/graphs/ctx.lookup", {"graph": with_cites, "expected_version": 1})
        # Then version 2 is written, and reading it shows the three relations, the categories and the budget at the top of the graph
        self.assertEqual((status, saved), (200, {"version": 2, "changed": True, "logged": True, "entries": 1}))
        status, read = call(owner, "GET", "/api/v2/graphs/ctx.lookup")
        self.assertEqual(status, 200, read)
        self.assertEqual((read["version"], read["graph"]["relations"], read["graph"]["categories"], read["graph"]["budget"]),
                         (2, ctx.RELATIONS + [CITES], ctx.CATEGORIES, 800))
        # When the owner saves a changed claim text without sending categories, relations or budget
        changed = body_of(stored)
        changed["nodes"][1]["data"]["text"] = "water freezes at 0 C at sea level"
        status, saved = call(owner, "PUT", "/api/v2/graphs/ctx.lookup", {"graph": changed, "expected_version": 2})
        # Then version 3 is written and keeps the stored categories, the three relations and the budget
        self.assertEqual((status, saved.get("version"), saved.get("changed")), (200, 3, True), saved)
        status, read = call(owner, "GET", "/api/v2/graphs/ctx.lookup")
        self.assertEqual((read["version"], read["graph"]["categories"], read["graph"]["relations"], read["graph"]["budget"]),
                         (3, ctx.CATEGORIES, ctx.RELATIONS + [CITES], 800))
        # When the owner checks ctx.lookup with a topic step that has a source note but no title (a record check would refuse it too)
        untitled = body_of(stored)
        untitled["nodes"].append({"id": "t.ice", "data": {"type": "topic", "source": "owner"}})
        status, named = call(owner, "POST", "/api/v2/graphs/ctx.lookup/check", {"graph": untitled})
        # Then only the rule category names it: no refusal beside a broken rule (one cause, one item; Keep refuses with the rules first)
        self.assertEqual((status, named), (200, {"rules": [ctx.item("category", ["t.ice"])]}))
        # Given plan.b, a workflow graph, in the same store (TD-120's target)
        fx.save_graph(backend, fx.plan_b())
        no_tool = body_of(fx.plan_b())
        no_tool["nodes"][1]["data"]["toolbox_id"] = ""
        # When the owner checks it with its processing step's tool emptied, and saves it so
        status, checked = call(owner, "POST", "/api/v2/graphs/plan.b/check", {"graph": no_tool})
        refused = call(owner, "PUT", "/api/v2/graphs/plan.b", {"graph": no_tool})
        # Then the check names the record check's refusal beside an empty rule report, as the save refuses it
        self.assertEqual((status, checked), (200, {"rules": [], "refused": {"rule": "schema_break", "detail": "toolbox_id"}}))
        self.assertEqual(refused, (422, {"error": "refused", "rule": "schema_break", "detail": "toolbox_id"}))
        # And nothing was written for plan.b, and ctx.lookup has its three versions
        self.assertEqual((len(backend.versions("graphs", "plan.b")), len(backend.versions("graphs", "ctx.lookup"))), (1, 3))


if __name__ == "__main__":
    unittest.main()
