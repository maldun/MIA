"""
Acceptance tests of G-V4.CTXQUALITY slice S1b, backend part (N-2.1 API and accounts): TC-API-104 and TC-API-105 of
specs/mia/goals/G-V4.CTXQUALITY/test-spec.md, under TR-CTQ-019 (exact values), TR-CTQ-020 (real backend, throw-away store) and TR-CTQ-023 (options only
through setup_cfg.json). Written in the red-test step as amendment A-406; IF-104 v4 is A-400.
TC-API-104 runs the real provider graph_api_v2.create_app(backend, accounts_store, store, allowed_origins) over the Flask test client on a throw-away files
store (the golden store of IF-104 v3, as the v4 contract suite uses it) and an accounts store with `owner` (made first) and `guest`, as EDIT's backend checks do.
TC-API-105's kinds run the same way; its options run MIA's real web_app from a copy of the checkout whose `setup_cfg.json` holds the option (the configuration
loader of production, as VIEW's TC-API-018 does), in a separate process, with the accounts `anna` (the owner: first by name in a tie) and `ben`.
Until S1b builds route 15, the options and the key `limits`, every case fails by assertion (405 for the missing route, the missing key), never by import.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_create_backend.py
"""
import json
import os
import sys
import threading
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path[:0] = [REPO, os.path.join(TESTS, "helpers"), TESTS]

from markers import mark          # noqa: E402
import core_stores                # noqa: E402
import edit_fixtures as fx        # noqa: E402
import web_app_probe as probe     # noqa: E402

ORIGIN = "http://localhost"
FOREIGN = "https://evil.example"
LABEL_OPTION, ID_OPTION = "char_limit_ctx_name", "graph_id_max_chars"


def tearDownModule():
    core_stores.stop_database()


class Provider:
    """graph_api_v2.create_app on `backend`, accounts owner (made first) and guest; one test client per login (as EDIT's backend checks, TR-CTQ-020)"""

    def __init__(self, test, backend):
        import accounts
        import graph_api_v2
        from mia_agent import Storage
        self.backend = backend
        self.accounts_store = Storage(core_stores.fresh_backend("files", test))
        for name, made in (("owner", "2026-12-29T10:00:00Z"), ("guest", "2026-12-29T10:00:01Z")):
            with mock.patch("storage.utc_now", return_value=made):
                accounts.create(self.accounts_store, name, "pw-" + name, "ctxquality-tests")
        self.app = graph_api_v2.create_app(backend, self.accounts_store, "files", allowed_origins=(ORIGIN,))

    def login(self, user):
        client = self.app.test_client()
        answer = client.post("/api/login", json={"user": user, "password": "pw-" + user}, headers={"Origin": ORIGIN})
        assert answer.status_code == 200, (user, answer.status_code)
        return client

    def anonymous(self):
        return self.app.test_client()


def call(client, method, path, body=None, origin=ORIGIN):
    """(status, JSON body) of one request; an exception inside the provider is answered as (500, its text), so a missing guard fails by assertion"""
    try:
        answer = client.open(path, method=method, json=body, headers={"Origin": origin})
    except Exception as err:
        return 500, {"raised": "%s: %s" % (type(err).__name__, err)}
    return answer.status_code, answer.get_json(silent=True)


def golden(test):
    """a fresh files store holding the golden store of IF-104 v3 (cp2.multi, ctx.one, plan.b, odd.plan), the fixture of S1b"""
    return fx.golden_store(core_stores.fresh_backend("files", test))


def create(client, graph_id, kind, **more):
    return call(client, "POST", "/api/v2/graphs", dict({"id": graph_id, "kind": kind}, **more))


def stored_ids(client):
    status, listed = call(client, "GET", "/api/v2/graphs")
    assert status == 200, (status, listed)
    return sorted(g["id"] for g in listed)


def error_of(answer):
    """(status, error code, detail) of an error answer"""
    status, body = answer
    body = body or {}
    return status, body.get("error"), body.get("detail")


class CreateGraph(unittest.TestCase):

    @mark.req("REQ-API-105", "REQ-API-106", "REQ-API-107", "REQ-API-108", "REQ-API-110")
    def test_TC_API_104_create_a_graph_refuse_what_must_be_refused_record_it(self):
        """TC-API-104: the owner creates an empty graph, an ID in use and a bad ID are refused and write nothing, a guest, no session and a foreign Origin are refused.
        Example: {"id": "tester1", "kind": "context"} -> 200 {"graph": "tester1", "kind": "context", "version": 1}; again -> 409 graph_exists;
        a 65-character ID -> 422 invalid, detail id; a 64-character ID and "a..b" -> 200; two posts of race1 at once -> one 200, one 409."""
        # Given the real backend on the golden store with default options, and the sessions owner and guest
        backend = golden(self)
        api = Provider(self, backend)
        owner, guest = api.login("owner"), api.login("guest")
        before = stored_ids(owner)
        # When the owner posts tester1 of kind context
        first = create(owner, "tester1", "context")
        # Then the answer is 200 with graph, kind and version 1
        self.assertEqual(first, (200, {"graph": "tester1", "kind": "context", "version": 1}))
        # And the graph reads with no steps, no connections and the empty header
        status, shown = call(owner, "GET", "/api/v2/graphs/tester1")
        self.assertEqual(status, 200, shown)
        graph = shown["graph"]
        self.assertEqual([shown["version"], graph["kind"], graph["nodes"], graph["edges"], graph["categories"], graph["relations"]], [1, "context", [], [], [], []])
        # And the list names it with kind context, 0 steps and 0 connections
        listed = [g for g in call(owner, "GET", "/api/v2/graphs")[1] if g["id"] == "tester1"]
        self.assertEqual([(g["kind"], g["version"], g["steps"], g["connections"]) for g in listed], [("context", 1, 0, 0)])
        # And route 7 lists one item: version 1, kind editor, author owner, no entries
        status, items = call(owner, "GET", "/api/v2/graphs/tester1/changes")
        self.assertEqual(status, 200, items)
        self.assertEqual([(i["version"], i["kind"], i["author"], i["entries"]) for i in items], [(1, "editor", "owner", [])])
        # When the owner posts tester1 again
        again = create(owner, "tester1", "context")
        # Then it is 409 graph_exists and tester1 keeps version 1 and its content
        self.assertEqual(error_of(again)[:2], (409, "graph_exists"))
        self.assertEqual(call(owner, "GET", "/api/v2/graphs/tester1")[1], shown)
        # When the owner posts the IDs that cannot be kept: empty, with a slash, "..", "x/..", 65 characters, and (A-408, D-1084) outside the safe
        # character set: a space, non-ASCII, a NUL and a lone surrogate (the test client sends it as the JSON escape)
        bad = ["", "a/b", "..", "x/..", "a" * 65, "a b", "\u00e4", "a\x00b", "\ud800", "\u00e4" * 64]
        refused = [error_of(create(owner, g, "context")) for g in bad]
        # Then each is 422 invalid with detail id, and nothing was written
        self.assertEqual(refused, [(422, "invalid", "id")] * len(bad))
        self.assertEqual(stored_ids(owner), sorted(before + ["tester1"]))
        # When the owner posts a 64-character ID of letters, digits, dots and dashes, "a..b", "a_b" and "a:b"
        edge_id = ("ab1.-" * 13)[:64]
        self.assertEqual((len(edge_id), ".." in edge_id), (64, False))
        allowed = [edge_id, "a..b", "a_b", "a:b"]
        edge = [create(owner, g, "context") for g in allowed]
        # Then all are created as version 1 (64 characters is not longer than the limit 64; "a..b" holds no part "..")
        self.assertEqual(edge, [(200, {"graph": g, "kind": "context", "version": 1}) for g in allowed])
        # When tester1 is saved with expected_version 1 and posted a third time
        body = {"description": "now with text", "nodes": [], "edges": []}
        status, saved = call(owner, "PUT", "/api/v2/graphs/tester1", {"graph": body, "expected_version": 1})
        third = create(owner, "tester1", "context")
        # Then the save made version 2, the third post is still 409 and the version stays 2
        self.assertEqual((status, saved.get("version")), (200, 2), saved)
        self.assertEqual(error_of(third)[:2], (409, "graph_exists"))
        self.assertEqual(call(owner, "GET", "/api/v2/graphs/tester1")[1]["version"], 2)
        # When two posts of race1 start together (two clients, one barrier)
        racers, results = [api.login("owner"), api.login("owner")], []
        barrier = threading.Barrier(2)

        def post(client):
            barrier.wait(10)
            results.append(create(client, "race1", "context"))
        threads = [threading.Thread(target=post, args=(c,)) for c in racers]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        # Then one is 200 and one is 409, and race1 has version 1
        self.assertEqual(sorted(s for s, _ in results), [200, 409], results)
        self.assertEqual(call(owner, "GET", "/api/v2/graphs/race1")[1]["version"], 1)
        # When the guest, a request without a session and one with a foreign Origin post g1
        guest_answer = error_of(create(guest, "g1", "context"))
        nobody = error_of(create(api.anonymous(), "g1", "context"))
        foreign = error_of(call(owner, "POST", "/api/v2/graphs", {"id": "g1", "kind": "context"}, origin=FOREIGN))
        # Then 403 not_owner, 401 unauthenticated and 403 bad_origin, and g1 does not exist
        self.assertEqual([guest_answer[:2], nobody[:2], foreign[:2]], [(403, "not_owner"), (401, "unauthenticated"), (403, "bad_origin")])
        self.assertNotIn("g1", stored_ids(owner))


def strict_kind():
    """patches that add the test kind `strict` (editable, rule `needs_a_step` fails on an empty graph) to the registry, the rules, their texts and the profiles
    the backend reads: the real registry has no kind whose empty graph breaks a rule (A-400 note)"""
    import graph_profiles
    import graph_rule_set
    texts = dict(graph_rule_set.TEXTS, needs_a_step="A graph of this kind needs a step.")
    rules = dict(graph_rule_set.RULES, needs_a_step=lambda view: [] if view["steps"] else ["graph"])
    kinds = dict(graph_rule_set.KINDS, strict={"rules": ["needs_a_step"], "runs": False})
    profiles = dict(graph_profiles.PROFILES, strict={"editable": True, "node_types": [], "connection_fields": []})
    return [mock.patch.object(graph_rule_set, "TEXTS", texts), mock.patch.object(graph_rule_set, "RULES", rules),
            mock.patch.object(graph_rule_set, "KINDS", kinds), mock.patch.object(graph_profiles, "PROFILES", profiles)]


def checkout(**options):
    """a copy of the checkout whose setup_cfg.json holds the options (TR-CTQ-023: the file is the only way in), accounts on, the files store"""
    return probe.checkout_with(dict({"accounts_enabled": True, "store": "files"}, **options))


ACCOUNTS = """
accounts.create(wa._account_store, "anna", "pw-anna-1", "setup")
accounts.create(wa._account_store, "ben", "pw-ben-1", "setup")
ORIGIN = sorted(wa.allowed_origins)[0]
def login(user):
    web = wa.app.test_client()
    assert web.post("/api/login", json={"user": user, "password": "pw-%s-1" % user}, headers={"Origin": ORIGIN}).status_code == 200
    return web
"""


def run(folder, script):
    """the script after ACCOUNTS in the real web_app of `folder`, in a process of its own; the JSON line it printed, or the failed run"""
    done = probe.WebAppProbe.run(folder, ACCOUNTS + script)
    return done, (probe.last_json(done) if done.returncode == 0 and done.stdout.strip() else None)


ME = "print(json.dumps({u: login(u).get('/api/v2/me').get_json() for u in ('anna', 'ben')}))"
MAKE = """
web = login("anna")
out = {}
for gid in IDS:
    answer = web.post("/api/v2/graphs", json={"id": gid, "kind": "context"}, headers={"Origin": ORIGIN})
    out[gid] = [answer.status_code, (answer.get_json(silent=True) or {}).get("error"), (answer.get_json(silent=True) or {}).get("detail")]
print(json.dumps(out))
"""


class KindsRulesAndOptions(unittest.TestCase):

    @mark.req("REQ-API-109")
    def test_TC_API_105_kinds_and_rules(self):
        """TC-API-105 (kinds): an unknown kind and a kind whose empty graph breaks a rule are refused and leave no graph; workflow and context are created.
        Example: kind plan and nonsense -> 422 unknown_kind with the kind; kind strict -> 422 rules_broken with the rule needs_a_step; workflow and context -> 200."""
        # Given the real backend on the golden store, the test kind strict in the registry, and the owner
        backend = golden(self)
        api = Provider(self, backend)
        owner = api.login("owner")
        before = stored_ids(owner)
        for patch in strict_kind():
            self.enterContext(patch)
        # When the owner creates graphs of the kinds plan, nonsense, strict, workflow and context
        answers = {kind: create(owner, "k.%s" % kind, kind) for kind in ("plan", "nonsense", "strict", "workflow", "context")}
        # Then plan and nonsense are 422 unknown_kind naming the kind
        for kind in ("plan", "nonsense"):
            status, body = answers[kind][0], answers[kind][1] or {}
            self.assertEqual((status, body.get("error"), body.get("kind")), (422, "unknown_kind", kind), body)
        # And strict is 422 rules_broken with the rule needs_a_step
        status, body = answers["strict"][0], answers["strict"][1] or {}
        self.assertEqual((status, body.get("error"), [r["rule"] for r in body.get("rules", [])]), (422, "rules_broken", ["needs_a_step"]), body)
        # And workflow and context are 200 (the rules hold on no steps)
        self.assertEqual(answers["workflow"], (200, {"graph": "k.workflow", "kind": "workflow", "version": 1}))
        self.assertEqual(answers["context"], (200, {"graph": "k.context", "kind": "context", "version": 1}))
        # And none of the refused ones left a graph
        self.assertEqual(stored_ids(owner), sorted(before + ["k.workflow", "k.context"]))

    @mark.req("REQ-API-111", "REQ-API-112")
    def test_TC_API_105_the_label_limit_reaches_route_1_from_setup_cfg(self):
        """TC-API-105 (label limit): route 1 answers limits.label_chars 50 without the option and 20 with char_limit_ctx_name 20, for the owner and the guest.
        Example: no option -> {"user": "anna", "owner": true, "limits": {"label_chars": 50}}; option 20 -> 20; ben gets the same key."""
        for options, expected in (({}, 50), ({LABEL_OPTION: 20}, 20)):
            with self.subTest(options=options):
                # Given the real web_app started from a setup_cfg.json with (or without) the option
                done, out = run(checkout(**options), ME)
                self.assertIsNotNone(out, done.stderr[-1500:])
                # Then the owner and the guest are told the limit
                self.assertEqual(out["anna"], {"user": "anna", "owner": True, "limits": {"label_chars": expected}})
                self.assertEqual(out["ben"], {"user": "ben", "owner": False, "limits": {"label_chars": expected}})

    @mark.req("REQ-API-111", "REQ-API-107")
    def test_TC_API_105_the_id_limit_is_an_option(self):
        """TC-API-105 (ID limit): with graph_id_max_chars 20 a 20-character ID is created and a 21-character one is 422 invalid, detail id.
        Example: "a" x 20 -> 200; "a" x 21 -> [422, "invalid", "id"]; without the option 64 is allowed and 65 is not."""
        for options, allowed in (({ID_OPTION: 20}, 20), ({}, 64)):
            with self.subTest(options=options):
                # Given the real web_app started from a setup_cfg.json with (or without) the option
                ids = ["a" * allowed, "b" * (allowed + 1)]
                done, out = run(checkout(**options), "IDS = %r\n%s" % (ids, MAKE))
                self.assertIsNotNone(out, done.stderr[-1500:])
                # Then the ID at the limit is created and the one above it is refused
                self.assertEqual(out[ids[0]][0], 200, out)
                self.assertEqual(out[ids[1]], [422, "invalid", "id"])

    @mark.req("REQ-API-111")
    def test_TC_API_105_a_wrong_option_stops_the_start_and_names_the_option(self):
        """TC-API-105 (start): a label limit of 5, 9, 0, -1 or "many" and an ID limit of 9 or 81 stop the start, the message names the option; 10 starts, and 80 for the ID limit.
        Example: char_limit_ctx_name 9 -> the start fails with a message naming char_limit_ctx_name; 10 -> started."""
        refused = [(LABEL_OPTION, v) for v in (5, 9, 0, -1, "many")] + [(ID_OPTION, v) for v in (9, 81)]
        for option, value in refused:
            with self.subTest(option=option, value=value):
                # Given a setup_cfg.json with the wrong value, when the web application is started (imported)
                done = probe.WebAppProbe.run(checkout(**{option: value}), "print('started')")
                # Then the start is refused and the message names the option
                self.assertNotEqual(done.returncode, 0, "the start was not refused for %s=%r" % (option, value))
                self.assertIn(option, done.stderr)
        for option, value in ((LABEL_OPTION, 10), (ID_OPTION, 10), (ID_OPTION, 80)):
            with self.subTest(option=option, value=value):
                # And the smallest allowed value, 10, starts, as does the largest ID limit, 80
                done = probe.WebAppProbe.run(checkout(**{option: value}), "print('started')")
                self.assertEqual(done.returncode, 0, done.stderr[-1500:])


if __name__ == "__main__":
    unittest.main()
