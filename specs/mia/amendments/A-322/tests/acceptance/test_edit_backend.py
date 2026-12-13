"""
Acceptance tests of G-V4.EDIT's backend part (N-2.1 API and accounts, N-2.3 Workflow management): TC-API-071 to 080 and TC-WFM-192 of
specs/mia/goals/G-V4.EDIT/test-spec.md, under TR-EDIT-001, 002, 003, 006.
They run the real provider graph_api_v2.create_app(backend, accounts_store, store, allowed_origins) over the Flask test client, on a throw-away
files store (TC-WFM-192 also on a throw-away PostgreSQL 16 store) and an accounts store with `owner` (made first, the owner) and `guest`
(TR-EDIT-003). Until EDIT builds the v3 routes, the guard and `change_header`, the cases fail by assertion (red).
Changed by A-230 (G-V4.CONTEXT, D-655): context graphs are editable after CONTEXT's merge, so TC-API-073 no longer fixes the context entry (that is
CONTEXT's TC-API-069) and TC-API-075 shows `not_editable` on `demo.one`, a graph of a kind the registry has without a profile (REQ-API-071).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_edit_backend.py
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
import core_stores                # noqa: E402
import edit_fixtures as fx        # noqa: E402
import graph_view_data as data    # noqa: E402

ORIGIN = "http://localhost"
NO_PROFILE = "The editor has no description of this kind of graph."          # REQ-API-071
# the workflow entry of golden 9 as TR-EDIT-001 lists it (labels of graph_profiles_proto.py at prototype/g-v4 4e9b9777, the master tool message corrected)
TOOL = {"name": "toolbox_id", "label": "tool (toolbox entry)", "input": "choice", "list": "toolbox", "required": True, "keep_unknown": True}
WORKFLOW_PROFILE = {
    "editable": True,
    "node_types": [
        {"type": "data", "name": "data step", "start": {"type": "data"}, "closed": True,
         "fields": [{"name": "value", "label": "value (JSON)", "input": "json"},
                    {"name": "parameters", "label": "parameters (JSON object)", "input": "json", "object": True}]},
        {"type": "transform", "name": "processing step", "start": {"type": "transform", "toolbox_id": ""}, "closed": True,
         "fields": [dict(TOOL, filter={"controller": False}, message="A processing step needs a tool.")]},
        {"type": "master", "name": "loop-controlling step", "start": {"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}}, "closed": True,
         "fields": [dict(TOOL, filter={"controller": True}, message="A loop-controlling step needs a tool."),
                    {"name": "stop.max_repetitions", "label": "stop after repetitions", "input": "number", "above": 0, "whole": True},
                    {"name": "stop.max_seconds", "label": "stop after seconds", "input": "number", "above": 0},
                    {"name": "task", "label": "task (JSON object)", "input": "json", "object": True}],
         "need_one_of": [{"fields": ["stop.max_repetitions", "stop.max_seconds"],
                          "message": "A loop-controlling step needs a limit: repetitions or seconds."}]},
    ],
    "connection_fields": [{"name": "role", "label": "role", "input": "choice", "options": ["", "settings", "order", "code"]},
                          {"name": "as", "label": "name", "input": "text"}],
}


def tearDownModule():
    core_stores.stop_database()


# --- the real provider over HTTP ------------------------------------------------------------------------------------------------------

class Provider:
    """graph_api_v2.create_app on `backend`, accounts owner (first, the owner) and guest (TR-EDIT-003); one test client per login"""

    def __init__(self, test, backend):
        import accounts
        import graph_api_v2
        from mia_agent import Storage
        self.backend = backend
        self.accounts_store = Storage(core_stores.fresh_backend("files", test))
        # the owner is the account made first, and a tie in the same second goes to the smaller name ("guest" < "owner", accounts.first_account):
        # the two accounts get times one second apart, so `owner` is made first whatever the clock does
        for name, made in (("owner", "2026-11-28T10:00:00Z"), ("guest", "2026-11-28T10:00:01Z")):
            with mock.patch("storage.utc_now", return_value=made):
                accounts.create(self.accounts_store, name, "pw-" + name, "edit-tests")
        self.app = graph_api_v2.create_app(backend, self.accounts_store, "files", allowed_origins=(ORIGIN,))

    def login(self, user):
        """a test client with the session of `user`"""
        client = self.app.test_client()
        answer = client.post("/api/login", json={"user": user, "password": "pw-" + user}, headers={"Origin": ORIGIN})
        assert answer.status_code == 200, (user, answer.status_code)
        return client

    def anonymous(self):
        """a test client without a session"""
        return self.app.test_client()


def call(client, method, path, body=None):
    """(status, JSON body) of one request; an exception inside the provider is answered as (500, its text), so a missing guard fails by assertion"""
    try:
        answer = client.open(path, method=method, json=body, headers={"Origin": ORIGIN})
    except Exception as err:      # the provider raised instead of answering (e.g. KeyError of an unknown kind): a failed check, not an error
        return 500, {"raised": "%s: %s" % (type(err).__name__, err)}
    return answer.status_code, answer.get_json(silent=True)


def body_of(graph):
    """the graph body of check and save: description, steps, connections"""
    return {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}


def graph_versions(backend, graph_id):
    """the number of stored versions of a graph"""
    return len(backend.versions("graphs", graph_id))


def change_records(backend):
    """{record ID: number of versions} of every record of changes"""
    return {i: len(backend.versions("graph_changes", i)) for i in backend.ids("graph_changes")}


class Switchable:
    """the backend, except that every call raises while `down` is set: a store that cannot be reached (edge input of TC-API-074)"""

    def __init__(self, backend):
        self.backend, self.down = backend, False

    def __getattr__(self, name):
        if self.down:
            raise OSError("the store cannot be reached (TC-API-074)")
        return getattr(self.backend, name)


def seeded(test, ids=("cp2.multi",)):
    """a fresh files store holding the fixture graphs named in `ids` (cp2.multi: versions 1 to 4)"""
    backend = core_stores.fresh_backend("files", test)
    data.seed(backend, ids=set(ids))
    return backend


def golden(test):
    """a fresh files store holding the golden store of IF-104 v3 (TR-EDIT-002)"""
    return fx.golden_store(core_stores.fresh_backend("files", test))


# --- route 12 kinds ------------------------------------------------------------------------------------------------------------------

class Kinds(unittest.TestCase):

    @mark.req("REQ-API-069")
    def test_TC_API_071_the_kinds_answer_for_every_session(self):
        """TC-API-071: every logged-in account gets the same kinds answer: one entry per kind of IF-301 with its rules and runs, and the unknown_reason.
        Example: owner and guest -> keys exactly workflow, context; workflow rules = the eight of kinds(); no session -> 401 unauthenticated."""
        import graph_rule_set
        # Given the v3 backend on a fresh files store; the owner, the second account, and a client without a session
        api = Provider(self, core_stores.fresh_backend("files", self))
        registry = graph_rule_set.kinds()
        # When each asks route 12
        owner = call(api.login("owner"), "GET", "/api/v2/kinds")
        guest = call(api.login("guest"), "GET", "/api/v2/kinds")
        nobody = call(api.anonymous(), "GET", "/api/v2/kinds")
        # Then the owner gets 200 with the kinds workflow and context, rules and runs as IF-301 kinds(), and a sentence for an unknown kind
        self.assertEqual(owner[0], 200, owner[1])
        answer = owner[1]
        self.assertEqual(sorted(answer["kinds"]), ["context", "workflow"])
        for kind in ("workflow", "context"):
            self.assertEqual((answer["kinds"][kind]["rules"], answer["kinds"][kind]["runs"]), (registry[kind]["rules"], registry[kind]["runs"]), kind)
        self.assertIsInstance(answer["unknown_reason"], str)
        self.assertTrue(answer["unknown_reason"].strip(), "unknown_reason is empty")
        # And the second account gets the same answer; without a session the answer is 401 unauthenticated
        self.assertEqual(guest, owner)
        self.assertEqual((nobody[0], (nobody[1] or {}).get("error")), (401, "unauthenticated"))

    @mark.req("REQ-API-070")
    def test_TC_API_072_the_profile_of_the_workflow_kind(self):
        """TC-API-072: the workflow entry is editable with the closed types data, transform and master as golden 9 (TR-EDIT-001's table).
        Example: transform's toolbox_id a choice from toolbox with filter controller false; each type's start content as a one-step graph -> no step_kind, no stop_limit."""
        import graph_rule_set
        # Given the kinds answer of TC-API-071
        api = Provider(self, core_stores.fresh_backend("files", self))
        status, answer = call(api.login("guest"), "GET", "/api/v2/kinds")
        self.assertEqual(status, 200, answer)
        # When the workflow entry is read
        entry = answer["kinds"]["workflow"]
        profile = {k: v for k, v in entry.items() if k not in ("rules", "runs")}
        # Then it is the profile of golden 9 exactly: three closed types, their fields, the tool filters, the need_one_of group of master
        self.assertEqual(profile, WORKFLOW_PROFILE)
        # And no start content breaks a rule of a step on its own (IF-301 rule_report on a one-step graph per type)
        for node_type in entry["node_types"]:
            report = graph_rule_set.rule_report({"nodes": [{"id": "s", "data": node_type["start"]}], "edges": []})
            self.assertEqual([i for i in report if i["rule"] in ("step_kind", "stop_limit")], [], node_type["type"])

    @mark.req("REQ-API-071", "REQ-API-072")
    def test_TC_API_073_kinds_the_editor_cannot_change_are_described_as_such(self):
        """TC-API-073: a registry kind without a profile is not editable with the sentence of REQ-API-071 (the context entry is CONTEXT's TC-API-069, A-230).
        Example: a registry with demo added -> demo {editable false, reason "The editor has no description of this kind of graph.", node_types [], connection_fields []}."""
        import graph_rule_set
        # Given the v3 backend with today's registry of IF-301
        api = Provider(self, core_stores.fresh_backend("files", self))
        guest = api.login("guest")
        # When the registry has a third kind demo without a profile
        demo = {"rules": ["step_identity", "connection_endpoints"], "runs": False}
        with mock.patch.dict(graph_rule_set.KINDS, {"demo": demo}):
            status, answer = call(guest, "GET", "/api/v2/kinds")
        # Then demo is not editable, with the reason of REQ-API-071 and empty lists
        self.assertEqual(status, 200, answer)
        self.assertEqual(answer["kinds"]["demo"], {"rules": demo["rules"], "runs": False, "editable": False, "reason": NO_PROFILE,
                                                   "node_types": [], "connection_fields": []})
        # And a registry with no kind at all gives kinds {} and the unknown_reason, no exception (edge input)
        with mock.patch.dict(graph_rule_set.KINDS, {}, clear=True):
            status, answer = call(guest, "GET", "/api/v2/kinds")
        self.assertEqual(status, 200, answer)
        self.assertEqual(answer["kinds"], {})
        self.assertTrue(isinstance(answer.get("unknown_reason"), str) and answer["unknown_reason"].strip(), answer)


# --- route 13 toolbox ----------------------------------------------------------------------------------------------------------------

class ToolboxRoute(unittest.TestCase):

    @mark.req("REQ-API-073")
    def test_TC_API_074_the_toolbox_answer(self):
        """TC-API-074: the toolbox entries that are not retired, sorted by ID, with trust, lifecycle and the controller flag.
        Example: a.one, b.two (retired), control.loop, control.wait, z.last -> a.one, control.loop, control.wait, z.last; controller true for the control. IDs."""
        # Given a store whose toolbox holds the five entries of edit_fixtures.TOOLBOX (b.two retired; control.loop and control.wait loop controllers)
        backend = Switchable(core_stores.fresh_backend("files", self))
        fx.put_toolbox(backend.backend)
        api = Provider(self, backend)
        # When the second account asks route 13
        status, answer = call(api.login("guest"), "GET", "/api/v2/toolbox")
        # Then the four entries that are not retired come back sorted by ID, each with its trust and lifecycle as stored
        self.assertEqual(status, 200, answer)
        self.assertEqual(answer, [{"id": "a.one", "trust": "trusted", "lifecycle": "tested", "controller": False},
                                  {"id": "control.loop", "trust": "trusted", "lifecycle": "tested", "controller": True},
                                  {"id": "control.wait", "trust": "untrusted", "lifecycle": "draft", "controller": True},
                                  {"id": "z.last", "trust": "untrusted", "lifecycle": "draft", "controller": False}])
        # And without a session the answer is 401 unauthenticated
        status, answer = call(api.anonymous(), "GET", "/api/v2/toolbox")
        self.assertEqual((status, (answer or {}).get("error")), (401, "unauthenticated"))
        # And with the store not reachable route 13 is 503 store_unreachable while route 12 still answers (edge input)
        owner = api.login("owner")
        backend.down = True
        toolbox, kinds = call(owner, "GET", "/api/v2/toolbox"), call(owner, "GET", "/api/v2/kinds")
        backend.down = False
        self.assertEqual((toolbox[0], (toolbox[1] or {}).get("error")), (503, "store_unreachable"))
        self.assertEqual(kinds[0], 200, kinds[1])


# --- the guard of kinds the editor cannot change, header fields, change_header --------------------------------------------------------

class KindGuard(unittest.TestCase):

    @mark.req("REQ-API-074", "REQ-API-075")
    def test_TC_API_075_kinds_the_editor_cannot_change_cannot_be_kept_or_restored(self):
        """TC-API-075: save and restore of demo.one (kind demo, in the registry without a profile) are 422 not_editable, of odd.plan 422 unknown_kind,
        whatever else is wrong; read, check, arrangement stay open (A-230: context graphs are editable after CONTEXT's merge, so demo.one stands for a
        kind the editor cannot change).
        Example: odd.plan with expected_version 99 -> 422 {"error": "unknown_kind", "kind": "plan"}; demo.one restore of 1 -> 422 not_editable, kind demo, the reason."""
        import graph_rule_set
        # Given the golden store with odd.plan (kind plan, two versions) and demo.one (kind demo, two versions, written as put_unknown writes),
        # the registry with demo added without a profile (as TC-API-073), and the owner
        backend = golden(self)
        fx.put_unknown(backend, "demo.one", "demo", 2)
        self.enterContext(mock.patch.dict(graph_rule_set.KINDS, {"demo": {"rules": ["step_identity", "connection_endpoints"], "runs": False}}))
        api = Provider(self, backend)
        owner = api.login("owner")
        refusals = {"odd.plan": {"error": "unknown_kind", "kind": "plan"},
                    "demo.one": {"error": "not_editable", "kind": "demo", "reason": NO_PROFILE}}
        demo = fx.odd_plan(2)
        demo.update(id="demo.one", kind="demo")
        stored = {"odd.plan": fx.odd_plan(2), "demo.one": demo}      # the bodies are built from the fixtures: a read may fail before EDIT
        for gid, refusal in refusals.items():
            with self.subTest(graph=gid):
                before = (graph_versions(backend, gid), change_records(backend))
                changed = body_of(stored[gid])
                changed["nodes"][0]["data"]["text"] = "changed"
                # When the owner sends a save with a broken body, a save with a wrong expected version, and a restore of version 1
                answers = [call(owner, "PUT", "/api/v2/graphs/%s" % gid, {"graph": "not a graph"}),
                           call(owner, "PUT", "/api/v2/graphs/%s" % gid, {"graph": changed, "expected_version": 99}),
                           call(owner, "POST", "/api/v2/graphs/%s/restore" % gid, {"version": 1})]
                # Then each is refused with the kind named (and for demo.one its reason), three times
                self.assertEqual(answers, [(422, refusal)] * 3)
                # And reading, checking and saving the arrangement still answer 200
                self.assertEqual(call(owner, "GET", "/api/v2/graphs/%s" % gid)[0], 200, "read")
                self.assertEqual(call(owner, "POST", "/api/v2/graphs/%s/check" % gid, {"graph": body_of(stored[gid])})[0], 200, "check")
                self.assertEqual(call(owner, "PUT", "/api/v2/graphs/%s/arrangement" % gid, {"positions": {"n1": {"x": 1, "y": 2}}})[0], 200, "arrangement")
                # And no version and no record of changes was written
                self.assertEqual((graph_versions(backend, gid), change_records(backend)), before)
        # And a save of odd.plan from the second account is 403 not_owner: the owner is checked before the kind (edge input, A-210 order)
        status, answer = call(api.login("guest"), "PUT", "/api/v2/graphs/odd.plan", {"graph": body_of(fx.odd_plan(2))})
        self.assertEqual((status, answer), (403, {"error": "not_owner"}))

    @mark.req("REQ-API-076")
    def test_TC_API_076_header_fields_of_a_workflow_graph_are_refused(self):
        """TC-API-076: a check or save of a workflow graph carrying categories, relations or budget is 400 bad_request naming the field; nothing is written.
        Example: cp2.multi saved with categories -> 400 {"error": "bad_request", "field": "categories"}; still 4 versions."""
        # Given the workflow graph cp2.multi at version 4; the owner
        backend = seeded(self)
        owner = Provider(self, backend).login("owner")
        header = (("categories", [{"name": "claim", "fields": []}]), ("relations", [{"name": "supports", "from": ["claim"], "to": ["claim"]}]),
                  ("budget", {"steps": 10}))
        for field, value in header:
            with self.subTest(field=field):
                graph = dict(body_of(data.graph("cp2.multi")), **{field: value})
                # When the owner sends a check and a save carrying the field
                checked = call(owner, "POST", "/api/v2/graphs/cp2.multi/check", {"graph": graph})
                saved = call(owner, "PUT", "/api/v2/graphs/cp2.multi", {"graph": graph})
                # Then each is refused as a bad request naming the field
                self.assertEqual([checked, saved], [(400, {"error": "bad_request", "field": field})] * 2)
                # And no version is written
                self.assertEqual(graph_versions(backend, "cp2.multi"), 4)

    @mark.req("REQ-API-077")
    def test_TC_API_077_a_changed_description_gets_its_entry(self):
        """TC-API-077: a save without entries that changes the description gets one change_header entry for it, after the step entries.
        Example: only a new description -> [change_header n 1 target description, before "a small workflow"]; with step.write t4 -> t9 too -> change_step n 1, change_header n 2."""
        old, new = "a small workflow", "a small workflow, described anew"      # old: the description of cp2.multi version 4 (fixture)
        step_before = {"type": "transform", "toolbox_id": "t4"}                 # step.write in cp2.multi version 4 (fixture)
        step_after = {"type": "transform", "toolbox_id": "t9"}
        description_entry = {"op": "change_header", "target": "description", "before": old, "after": new, "reason": None}
        cases = [("only the description", False, [dict(description_entry, n=1)]),
                 ("a step and the description", True,
                  [{"n": 1, "op": "change_step", "target": "step.write", "before": step_before, "after": step_after, "reason": None}, dict(description_entry, n=2)])]
        for label, change_step, expected in cases:
            with self.subTest(case=label):
                # Given cp2.multi at version 4; the owner
                backend = seeded(self)
                owner = Provider(self, backend).login("owner")
                graph = body_of(data.graph("cp2.multi"))
                graph["description"] = new
                if change_step:
                    graph["nodes"][1]["data"] = dict(step_after)
                # When the owner saves it without sending entries
                status, saved = call(owner, "PUT", "/api/v2/graphs/cp2.multi", {"graph": graph})
                self.assertEqual((status, saved.get("version"), saved.get("changed")), (200, 5, True), saved)
                # Then the record of version 5 is derived and holds exactly the expected entries in this order
                status, items = call(owner, "GET", "/api/v2/graphs/cp2.multi/changes")
                self.assertEqual(status, 200, items)
                self.assertEqual((items[-1]["version"], items[-1]["kind"], items[-1]["entries"]), (5, "derived", expected))
                # And the save answer counts them
                self.assertEqual(saved.get("entries"), len(expected))

    @mark.req("REQ-API-078")
    def test_TC_API_078_the_editors_entries_must_explain_the_description(self):
        """TC-API-078: an editor's entry list that does not give the sent description is 422 changes_do_not_match; with the change_header entry it is kept.
        Example: new description with changes [] -> 422, still 4 versions; with [change_header description] -> {"version": 5, "changed": true, "logged": true, "entries": 1}."""
        old, new = "a small workflow", "a small workflow, described anew"      # old: the description of cp2.multi version 4 (fixture)
        header_entry = {"op": "change_header", "target": "description", "before": old, "after": new, "reason": None}
        # Given cp2.multi at version 4; the owner
        backend = seeded(self)
        owner = Provider(self, backend).login("owner")
        graph = body_of(data.graph("cp2.multi"))
        graph["description"] = new
        # When the owner saves the new description with an entry list that lacks the header entry
        refused = call(owner, "PUT", "/api/v2/graphs/cp2.multi", {"graph": graph, "changes": []})
        # Then it is refused because the entries do not match, and no version is written
        self.assertEqual(refused, (422, {"error": "changes_do_not_match"}))
        self.assertEqual(graph_versions(backend, "cp2.multi"), 4)
        # And with the header entry it is kept as version 5 with its record written
        kept = call(owner, "PUT", "/api/v2/graphs/cp2.multi", {"graph": graph, "changes": [header_entry]})
        self.assertEqual(kept, (200, {"version": 5, "changed": True, "logged": True, "entries": 1}))
        status, items = call(owner, "GET", "/api/v2/graphs/cp2.multi/changes")
        self.assertEqual((items[-1]["version"], items[-1]["kind"], items[-1]["entries"]), (5, "editor", [dict(header_entry, n=1)]))


# --- HR-008, HR-009 through the v3 backend --------------------------------------------------------------------------------------------

class OwnerAndRules(unittest.TestCase):

    @mark.req("HR-009")
    def test_TC_API_079_another_account_changes_nothing_through_the_v3_backend(self):
        """TC-API-079: check, save, restore and arrangement save of cp2.multi by the second account are each 403 not_owner; nothing is written.
        Example: guest saves cp2.multi with a changed tool -> 403 {"error": "not_owner"}; still 4 versions, no arrangement."""
        # Given the v3 backend with cp2.multi at version 4; the second account
        backend = seeded(self)
        guest = Provider(self, backend).login("guest")
        graph = body_of(data.graph("cp2.multi"))
        changed = copy.deepcopy(graph)
        changed["nodes"][1]["data"]["toolbox_id"] = "t9"
        # When it calls routes 8, 9, 10 and 11 with valid bodies
        answers = [call(guest, "POST", "/api/v2/graphs/cp2.multi/check", {"graph": graph}),
                   call(guest, "PUT", "/api/v2/graphs/cp2.multi", {"graph": changed, "expected_version": 4}),
                   call(guest, "POST", "/api/v2/graphs/cp2.multi/restore", {"version": 1}),
                   call(guest, "PUT", "/api/v2/graphs/cp2.multi/arrangement", {"positions": {"var.in": {"x": 1, "y": 1}}})]
        # Then each is refused "not the owner"
        self.assertEqual(answers, [(403, {"error": "not_owner"})] * 4)
        # And no version, no record of changes and no arrangement is written
        self.assertEqual(graph_versions(backend, "cp2.multi"), 4)
        self.assertEqual(change_records(backend), {})
        self.assertEqual(backend.ids("arrangements"), [])

    @mark.req("HR-008")
    def test_TC_API_080_check_keep_and_restore_name_the_same_rules(self):
        """TC-API-080: per workflow rule, a graph breaking only it gets the same rule items from check, a refused save and a refused restore.
        Example: cycle d1 -> t1 -> d1 -> check rules = save rules_broken = restore rules_broken = [cycle ["d1", "t1", "d1"]]; 0 differences."""
        # Given one workflow graph per rule of IF-301's workflow list (edit_fixtures.rule_cases), stored as version 1, a sound version 2 on top
        backend = core_stores.fresh_backend("files", self)
        owner = Provider(self, backend).login("owner")
        differences = []
        for rule, broken, parts in fx.rule_cases():
            with self.subTest(rule=rule):
                gid = "rule." + rule
                broken = dict(broken, id=gid)
                self.assertEqual(fx.put_raw_version(backend, broken), 1)
                self.assertEqual(fx.put_raw_version(backend, fx.sound_graph(gid)), 2)
                # When it is checked, saved, and version 1 is restored
                checked = call(owner, "POST", "/api/v2/graphs/%s/check" % gid, {"graph": body_of(broken)})
                saved = call(owner, "PUT", "/api/v2/graphs/%s" % gid, {"graph": body_of(broken)})
                restored = call(owner, "POST", "/api/v2/graphs/%s/restore" % gid, {"version": 1})
                self.assertEqual((checked[0], saved[0], (saved[1] or {}).get("error"), restored[0], (restored[1] or {}).get("error")),
                                 (200, 422, "rules_broken", 422, "rules_broken"), (checked, saved, restored))
                # Then the three answers name the same rules in the same order, and they name this rule with its parts
                reports = (checked[1]["rules"], saved[1]["rules"], restored[1]["rules"])
                if not reports[0] == reports[1] == reports[2]:
                    differences.append((rule, reports))
                self.assertEqual([(i["rule"], i["parts"]) for i in reports[0]], [(rule, parts)])
                # And none of the refused calls wrote a version
                self.assertEqual(graph_versions(backend, gid), 2)
        self.assertEqual(differences, [])      # 0 differences (test spec limit)


# --- REQ-WFM-172: a graph of an unknown kind can be read ------------------------------------------------------------------------------

class UnknownKindRead(unittest.TestCase):

    @mark.req("REQ-WFM-172")
    def test_TC_WFM_192_a_graph_of_an_unknown_kind_can_be_read(self):
        """TC-WFM-192: odd.plan (kind plan, two versions, written as a newer program would) is listed with its kind and each version is read without an error.
        Example: read_graph("odd.plan", 2) -> kind plan, steps n1 and n2, no connections; on files and on PostgreSQL 16."""
        import graph_api_v2
        import graph_model
        from mia_agent import Storage
        for kind in core_stores.KINDS:
            with self.subTest(store=kind):
                # Given odd.plan written around the Storage layer into a fresh store (PostgreSQL skips with its reason where it cannot run, TR-EDIT-003)
                backend = core_stores.fresh_backend(kind, self)
                fx.put_unknown(backend, fx.ODD, "plan", 2)
                # When the graphs are listed (route 3's reader over the Storage layer)
                listed = [g for g in graph_api_v2.GraphReader(backend).list_graphs() if g["id"] == fx.ODD]
                # Then the list names it with kind plan at version 2
                self.assertEqual(listed, [{"id": fx.ODD, "kind": "plan", "version": 2, "author": "newer", "time": "2026-11-27T12:00:02Z",
                                           "description": "a kind from a newer program", "steps": 2, "connections": 0}])
                # When each version is read through the Workflow management
                model = graph_model.GraphModel(Storage(backend))
                for version in (1, 2):
                    read, raised = None, None
                    try:
                        read = model.read_graph(fx.ODD, version)
                    except Exception as err:      # REQ-WFM-172: no exception; a raise is the defect this check finds (round 05 finding 7)
                        raised = "%s: %s" % (type(err).__name__, err)
                    self.assertIsNone(raised, "read_graph(%r, %d) on %s raised" % (fx.ODD, version, kind))
                    # Then it comes back with its header, steps, connections and kind plan
                    self.assertEqual(read, fx.odd_plan(version))
                # And a graph of kind plan whose step record is in no known member table is answered or refused with a reason, never a KeyError (edge input)
                fx.put_lost_member(backend)
                crash, refusal = None, None
                try:
                    model.read_graph("odd.lost", 1)
                except (KeyError, IndexError, TypeError, AttributeError) as err:
                    crash = "%s: %s" % (type(err).__name__, err)
                except Exception as err:      # a refusal: it must say why
                    refusal = str(err)
                self.assertIsNone(crash, "read_graph of odd.lost on %s crashed" % kind)
                self.assertNotEqual((refusal or "reason").strip(), "", "a refusal without a reason")


if __name__ == "__main__":
    unittest.main()
