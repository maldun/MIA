"""
Acceptance tests of G-V4.EDITPLUS's backend part (N-2.1 API and accounts): TC-API-096 to 103 of specs/mia/goals/G-V4.EDITPLUS/test-spec.md,
under TR-EDITPLUS-001, 004, 005 (amendment A-270).
- Route 14 `copy-step` (TC-API-096 to 100): the real provider graph_api_v2.create_app over the Flask test client on the golden store of IF-104 v3
  (tests/helpers/edit_fixtures.py) with the graphs EDITPLUS adds (tests/helpers/editplus_stores.py: demo.one, demo.two, odd.plan2, bad.step),
  on a throw-away files store (TC-API-096 also on a throw-away PostgreSQL 16 database, skipped with the reason where it cannot run), accounts
  `owner` (made first, the owner) and `guest` (TR-EDIT-003).
- Writes while a copy is set (TC-API-101 to 103): MIA's real web_app from a copy of the checkout, started through `start_backend()` of MIA's
  `__main__` module as TRANSFER's checks do (TR-TRANSFER-009, tests/helpers/web_app_probe.py), on AC-006 of transfer_stores plus plan.b; the
  copy's lock held by a second process (TR-TRANSFER-006). A files live store whose folder is missing cannot be set up in the real start (the
  accounts share that folder), so that case runs the same blueprint through create_app(copy, ..., live=...) (see the A-270 note).
Until EDITPLUS builds route 14 and the move of a written graph into the copy, the cases fail by assertion (red).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_editplus_backend.py
"""
import copy
import json
import os
import shutil
import socket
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
import editplus_stores as es      # noqa: E402
import transfer_stores as ts      # noqa: E402
from web_app_probe import checkout_with, data_folder, run_main, last_json   # noqa: E402

ORIGIN = "http://localhost"
MULTI = "/api/v2/graphs/cp2.multi"
BOTH_KINDS = {"from_kind": "workflow", "to_kind": "context"}


def tearDownModule():
    core_stores.stop_database()


class Provider:
    """graph_api_v2.create_app on `backend` (optionally reading it as a copy of `live`), accounts owner (first, the owner) and guest"""

    def __init__(self, test, backend, store="files", live=None):
        import accounts
        import graph_api_v2
        from mia_agent import Storage
        self.backend = backend
        self.accounts_store = Storage(core_stores.fresh_backend("files", test))
        for name, made in (("owner", "2026-11-28T10:00:00Z"), ("guest", "2026-11-28T10:00:01Z")):
            with mock.patch("storage.utc_now", return_value=made):
                accounts.create(self.accounts_store, name, "pw-" + name, "editplus-tests")
        self.app = graph_api_v2.create_app(backend, self.accounts_store, store, allowed_origins=(ORIGIN,), live=live)

    def login(self, user):
        client = self.app.test_client()
        answer = client.post("/api/login", json={"user": user, "password": "pw-" + user}, headers={"Origin": ORIGIN})
        assert answer.status_code == 200, (user, answer.status_code)
        return client


def call(client, method, path, body=None):
    """(status, JSON body) of one request; a route that is not there (Flask's own 404 page) and an exception are answers too, so they fail by assertion"""
    try:
        answer = client.open(path, method=method, json=body, headers={"Origin": ORIGIN})
    except Exception as err:
        return 500, {"raised": "%s: %s" % (type(err).__name__, err)}
    data = answer.get_json(silent=True)
    if answer.status_code == 404 and not isinstance(data, dict):
        return 404, {"missing": "no route %s %s (IF-104 v3 route 14, G-V4.EDITPLUS)" % (method, path)}
    return answer.status_code, data


def copy_step(client, source, step, target, name=None, version=None):
    body = {"step": step, "target": target}
    if name is not None:
        body["name"] = name
    if version is not None:
        body["version"] = version
    return call(client, "POST", "/api/v2/graphs/%s/copy-step" % source, body)


def counts(backend):
    """{graph ID: number of versions} of every graph"""
    return {g: len(backend.versions("graphs", g)) for g in backend.ids("graphs")}


def graph_body(graph):
    return {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}


# --- route 14 copy-step ---------------------------------------------------------------------------------------------------------------

class CopyStep(unittest.TestCase):

    def golden(self, kind="files"):
        backend = core_stores.fresh_backend(kind, self)
        es.golden_with_extras(backend)
        return backend, Provider(self, backend, "files" if kind == "files" else "database")

    def check_096(self, kind):
        # Given the golden store; cp2.multi version 2 names the tool t2
        backend, api = self.golden(kind)
        owner = api.login("owner")
        status, v2 = call(owner, "GET", MULTI + "?version=2")
        self.assertEqual(status, 200, v2)
        data = next(n for n in v2["graph"]["nodes"] if n["id"] == "step.write")["data"]
        self.assertEqual(data, {"type": "transform", "toolbox_id": "t2"})
        before = counts(backend)
        # When the owner copies step.write of cp2.multi version 2 into plan.b as step.copy
        status, answer = copy_step(owner, "cp2.multi", "step.write", "plan.b", name="step.copy", version=2)
        # Then plan.b's new version holds step.copy with version 2's data and no connection, authored by the owner
        self.assertEqual(status, 200, answer)
        self.assertEqual(answer, {"graph": "plan.b", "step": "step.copy", "version": before["plan.b"] + 1, "changed": True})
        status, plan = call(owner, "GET", "/api/v2/graphs/plan.b")
        self.assertEqual((status, plan["version"], plan["author"]), (200, before["plan.b"] + 1, "owner"))
        self.assertEqual(next(n for n in plan["graph"]["nodes"] if n["id"] == "step.copy")["data"], data)
        self.assertEqual([e for e in plan["graph"]["edges"] if "step.copy" in (e["from"], e["to"])], [])
        # And cp2.multi has no new version
        self.assertEqual(counts(backend)["cp2.multi"], before["cp2.multi"])

    @mark.req("REQ-API-096")
    def test_TC_API_096_an_earlier_version_copied_under_another_name_files(self):
        """TC-API-096 (files): step.write of cp2.multi version 2 copied into plan.b as step.copy: its data of version 2 (t2), no connection, by the owner; cp2.multi unchanged.
        Example: copy {step: step.write, target: plan.b, name: step.copy, version: 2} -> plan.b version 2 with step.copy {type: transform, toolbox_id: t2}."""
        self.check_096("files")

    @mark.req("REQ-API-096")
    def test_TC_API_096_an_earlier_version_copied_under_another_name_postgres(self):
        """TC-API-096 (PostgreSQL 16): as the files variant, on a throw-away database (skipped with the reason where it cannot run).
        Example: as above."""
        self.check_096("postgres")

    @mark.req("REQ-API-097")
    def test_TC_API_097_one_add_step_entry_in_the_targets_record(self):
        """TC-API-097: after golden 11's copy, plan.b's new record is an editor's record from version 1 with exactly one add_step entry; cp2.multi's records unchanged.
        Example: entries == [{"n": 1, "op": "add_step", "target": "step.write", "before": null, "after": {type: transform, toolbox_id: t4}, "reason": null}]."""
        # Given the golden store and the records of cp2.multi
        backend, api = self.golden()
        owner = api.login("owner")
        multi_before = call(owner, "GET", MULTI + "/changes")[1]
        after = next(n for n in call(owner, "GET", MULTI)[1]["graph"]["nodes"] if n["id"] == "step.write")["data"]
        # When the owner copies step.write into plan.b (golden 11) and the records are read
        status, answer = copy_step(owner, "cp2.multi", "step.write", "plan.b")
        self.assertEqual(status, 200, answer)
        last = call(owner, "GET", "/api/v2/graphs/plan.b/changes")[1][-1]
        # Then the new record is an editor's record from version 1 with exactly one add_step entry
        self.assertEqual((last["kind"], last["from_version"]), ("editor", 1))
        self.assertEqual(last["entries"], [{"n": 1, "op": "add_step", "target": "step.write", "before": None, "after": after, "reason": None}])
        # And cp2.multi's records are unchanged
        self.assertEqual(call(owner, "GET", MULTI + "/changes")[1], multi_before)

    @mark.req("REQ-API-098")
    def test_TC_API_098_two_kinds_refused_first(self):
        """TC-API-098: copying into the context graph ctx.one is refused kinds_differ with both kinds, also with an empty name, a name with a slash and an unknown step.
        Example: name "" / "a/b" / step nope -> each 422 {"error": "kinds_differ", "from_kind": "workflow", "to_kind": "context"}; no version written."""
        # Given the golden store
        backend, api = self.golden()
        owner = api.login("owner")
        before = counts(backend)
        # When the owner copies into ctx.one with an empty name, a name holding a slash, and an unknown step
        answers = [copy_step(owner, "cp2.multi", "step.write", "ctx.one", name=""), copy_step(owner, "cp2.multi", "step.write", "ctx.one", name="a/b"),
                   copy_step(owner, "cp2.multi", "nope", "ctx.one")]
        # Then each is refused as two kinds, naming both
        for status, answer in answers:
            self.assertEqual((status, answer), (422, dict(BOTH_KINDS, error="kinds_differ")))
        # And no version is written
        self.assertEqual(counts(backend), before)

    @mark.req("REQ-API-099")
    def test_TC_API_099_the_other_refusals_of_a_copy(self):
        """TC-API-099: not_editable, unknown_kind, invalid name, step not found, invalid step and target, not_owner: each the row's status and fields; 0 versions written.
        Example: demo.two n1 -> demo.one: 422 not_editable {kind: demo, reason}; odd.plan2 n1 -> odd.plan: 422 unknown_kind {kind: plan}; name a/b: 422 invalid
        {detail: name}; step nope: 404 not_found {detail: step}; step 5: 422 invalid {detail: "step and target"}; guest: 403 not_owner."""
        import graph_rule_set
        # Given the golden store with demo.one and demo.two (kind demo in the registry, no profile) and odd.plan2 (kind plan)
        with mock.patch.dict(graph_rule_set.KINDS, es.DEMO_KIND):
            backend, api = self.golden()
            owner, guest = api.login("owner"), api.login("guest")
            before = counts(backend)
            # When the owner makes one copy per row, and the second account one
            rows = [
                (copy_step(owner, "demo.two", "n1", "demo.one"), (422, {"error": "not_editable", "kind": "demo", "reason": es.NO_PROFILE})),
                (copy_step(owner, es.ODD_PLAN2, "n1", "odd.plan"), (422, {"error": "unknown_kind", "kind": "plan"})),
                (copy_step(owner, "cp2.multi", "step.write", "plan.b", name="a/b"), (422, {"error": "invalid", "detail": "name"})),
                (copy_step(owner, "cp2.multi", "nope", "plan.b"), (404, {"error": "not_found", "detail": "step"})),
                (copy_step(owner, "cp2.multi", 5, "plan.b"), (422, {"error": "invalid", "detail": "step and target"})),
                (copy_step(guest, "cp2.multi", "step.write", "plan.b"), (403, {"error": "not_owner"})),
            ]
        # Then each answer is the row's status and fields
        for got, wanted in rows:
            self.assertEqual(got, wanted)
        # And no version is written
        self.assertEqual(counts(backend), before)

    @mark.req("REQ-API-100")
    def test_TC_API_100_the_rules_as_on_route_9(self):
        """TC-API-100: a step the record check refuses, copied into plan.b, is answered as route 9 answers plan.b with that step; plan.b keeps its versions.
        Example: step.bad {type: transform, toolbox_id: 5} of bad.step -> route 14's status and body == route 9's (422 refused, rule schema_break, D-905)."""
        # Given the golden store plus bad.step, written around the Storage layer
        backend, api = self.golden()
        owner = api.login("owner")
        plan = call(owner, "GET", "/api/v2/graphs/plan.b")[1]["graph"]
        bad = next(n for n in es.BAD_STEP["nodes"] if n["id"] == "step.bad")
        with_bad = graph_body(plan)
        with_bad["nodes"].append(copy.deepcopy(bad))
        # (route 9 refuses plan.b with step.bad by the record check, 422 refused with rule schema_break: the setup the check stands on,
        # TR-EDITPLUS-004 as changed by D-905; a failure here is red, never a skip)
        status9, answer9 = call(owner, "PUT", "/api/v2/graphs/plan.b", {"graph": with_bad})
        self.assertEqual((status9, (answer9 or {}).get("error"), (answer9 or {}).get("rule")), (422, "refused", "schema_break"), answer9)
        before = counts(backend)
        # When the owner copies step.bad into plan.b
        status14, answer14 = copy_step(owner, "bad.step", "step.bad", "plan.b")
        # Then route 14's status and body equal route 9's
        self.assertEqual((status14, answer14), (status9, answer9))
        # And plan.b keeps its versions
        self.assertEqual(counts(backend), before)


# --- writes while a copy is set ---------------------------------------------------------------------------------------------------------

KEYS = ("store", "copy", "autosync")
COMMON = """
import transfer_stores as ts
import editplus_stores as es
from storage_files import FileBackend
LIVE, COPY = %r, %r
accounts.create(wa._account_store, "anna", "pw-anna-1", "editplus-tests")
web = wa.app.test_client()
out = {"login": web.post("/api/login", json={"user": "anna", "password": "pw-anna-1"}).status_code}
H = {"Origin": wa.allowed_origins[0]}
def send(method, path, body=None):
    answer = web.open(path, method=method, json=body, headers=H)
    return [answer.status_code, answer.get_json(silent=True)]
def ask(path):
    return send("GET", path)
def live():
    if LIVE.startswith("postgresql://"):
        from MIA.storage_postgres import PostgresBackend
        return PostgresBackend(LIVE)
    return FileBackend(LIVE)
def changed_multi():
    graph = ask("/api/v2/graphs/cp2.multi")[1]["graph"]
    next(n for n in graph["nodes"] if n["id"] == "var.in")["data"]["value"] = "written %%d" %% len(out)
    return {"description": graph["description"], "nodes": graph["nodes"], "edges": graph["edges"]}
def write(name, gid, method, path, body):
    others = es.records(FileBackend(COPY), gid, keep=False)
    answer = send(method, path, body)
    store = live()
    out[name] = {"answer": answer, "copy_version": len(FileBackend(COPY).versions("graphs", gid)),
                 "same_as_live": es.records(FileBackend(COPY), gid) == es.records(store, gid),
                 "others_unchanged": es.records(FileBackend(COPY), gid, keep=False) == others}
    if hasattr(store, "close"):
        store.close()
"""
FOUR_WRITES = """
write("save", "cp2.multi", "PUT", "/api/v2/graphs/cp2.multi", {"graph": changed_multi(), "expected_version": 6})
write("restore", "cp2.multi", "POST", "/api/v2/graphs/cp2.multi/restore", {"version": 2})
write("arrangement", "cp2.multi", "PUT", "/api/v2/graphs/cp2.multi/arrangement", {"positions": {"var.in": {"x": 10, "y": 20}}})
write("copy", "plan.b", "POST", "/api/v2/graphs/cp2.multi/copy-step", {"step": "step.write", "target": "plan.b"})
out["store"] = ask("/api/v2/store")
"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def mia_with_copy(test, settings, live, copy_folder):
    """a checkout copy of MIA whose configuration has `settings` and `copy` (none of the other keys of KEYS); its data folder holds the accounts.
    With `store: files` the data folder is the live store, filled from `live` (a filled folder)."""
    folder = checkout_with(dict(settings, copy=copy_folder), drop=KEYS)
    data = data_folder(folder)
    if settings.get("store") == "files":
        shutil.rmtree(data, True)
        shutil.copytree(live, data)
    else:
        os.makedirs(data, exist_ok=True)
    return folder, data


def started(test, folder, live, copy_folder, script, env=None):
    done = run_main(folder, COMMON % (live, copy_folder) + "main.start_backend()\n" + script + "\nprint(json.dumps(out))\n", env=env)
    test.assertEqual(done.returncode, 0, "the backend did not start, run and stop through __main__ (TR-TRANSFER-009): " + done.stderr[-2000:])
    out = last_json(done)
    test.assertEqual(out.get("login"), 200, out)
    return out


class WritesWithACopy(unittest.TestCase):

    def check_moved(self, out):
        for name in ("save", "restore", "arrangement", "copy"):
            status, answer = out[name]["answer"]
            # Then each write answers 200 with copy "moved" ...
            self.assertEqual(status, 200, "%s: %s" % (name, answer))
            self.assertEqual(answer.get("copy"), "moved", "%s: %s" % (name, answer))
            # ... its version is the copy's current version of that graph (the arrangement answers its own version, not the graph's)
            if name != "arrangement":
                self.assertEqual(answer["version"], out[name]["copy_version"], name)
            # ... the copy holds that graph's versions, record of changes and arrangement as the live store does, and nothing else changed
            self.assertTrue(out[name]["same_as_live"], "%s: the copy's records of the graph differ from the live store's" % name)
            self.assertTrue(out[name]["others_unchanged"], "%s: another graph of the copy changed" % name)
        # And the copy lags by no graph
        self.assertEqual(out["store"][1]["lag"], {"graphs": 0, "since": None}, out["store"])

    @mark.req("REQ-API-102", "REQ-API-066")
    def test_TC_API_101_the_written_graph_moved_into_the_copy_files(self):
        """TC-API-101 (files live store): a save, a restore, an arrangement save and a copy each answer copy "moved"; the copy holds the written graph as the live store does.
        Example: AC-006 + plan.b; save on 6 -> 7 moved, copy at 7; restore 2 -> 8 moved; arrangement -> moved; copy into plan.b -> moved; store lag {0, null}."""
        # Given copy set, no AutoSync; a files live store and a files copy from AC-006, with plan.b in both
        live, copy_folder = es.copy_store(self)
        folder, data = mia_with_copy(self, {"accounts_enabled": True, "store": "files"}, live, copy_folder)
        # When the owner saves cp2.multi, restores its version 2, saves an arrangement and copies step.write into plan.b
        out = started(self, folder, data, copy_folder, FOUR_WRITES)
        self.check_moved(out)

    @mark.req("REQ-API-102", "REQ-API-066")
    def test_TC_API_101_the_written_graph_moved_into_the_copy_postgres(self):
        """TC-API-101 (PostgreSQL 16 live store): as the files variant with a throw-away postgres:16 database as the live store (skipped with the reason where it cannot run).
        Example: as above."""
        from storage_files import FileBackend
        # Given copy set, no AutoSync; a postgres:16 live store and a files copy from AC-006, with plan.b in both
        database, url = es.fresh_database(self)
        copy_folder = es.new_folder(self, "editplus-copy-")
        ts.ac006(database, FileBackend(copy_folder))
        fx.save_graph(database, fx.plan_b())
        es.copy_graph(database, FileBackend(copy_folder), "plan.b")
        folder, data = mia_with_copy(self, {"accounts_enabled": True, "store": "database"}, None, copy_folder)
        # When the owner makes the four writes
        out = started(self, folder, url, copy_folder, FOUR_WRITES, env={"MIA_DATABASE_URL": url})
        self.check_moved(out)

    @mark.req("REQ-API-103")
    def test_TC_API_102_a_move_that_does_not_run_is_said(self):
        """TC-API-102: with the copy's lock held by a sync in another process, a save answers its version with copy "behind"; the live store holds it, the copy not;
        after a sync the copy holds it; without the lock "moved"; without a copy no copy key.
        Example: synced copy; lock held -> 200 {version: 7, copy: behind}, lag.graphs 1, one log line naming cp2.multi and the lock; released, synced -> copy 7;
        next save -> moved; a MIA without copy -> no copy key."""
        # Given copy set, no AutoSync; AC-006 with plan.b, the copy synced first (so the lag after the save is the save's alone)
        live, copy_folder = es.copy_store(self, synced=True)
        folder, data = mia_with_copy(self, {"accounts_enabled": True, "store": "files"}, live, copy_folder)
        # When the copy's lock is held by a second process and the owner saves cp2.multi; then the lock is released and a sync runs; then the save again
        out = started(self, folder, data, copy_folder, """
holder = ts.hold_lock(COPY)
out["held"] = send("PUT", "/api/v2/graphs/cp2.multi", {"graph": changed_multi(), "expected_version": 6})
out["live_after_held"] = len(live().versions("graphs", "cp2.multi"))
out["copy_after_held"] = len(FileBackend(COPY).versions("graphs", "cp2.multi"))
out["store_held"] = ask("/api/v2/store")
ts.kill(holder)
from MIA import graph_store_transfer
graph_store_transfer.sync_store(live(), FileBackend(COPY))
out["copy_after_sync"] = len(FileBackend(COPY).versions("graphs", "cp2.multi"))
out["free"] = send("PUT", "/api/v2/graphs/cp2.multi", {"graph": changed_multi(), "expected_version": 7})
""")
        # Then with the lock held the save answers 200 with its new version and copy "behind"
        status, held = out["held"]
        self.assertEqual(status, 200, held)
        self.assertEqual((held.get("version"), held.get("copy")), (7, "behind"), held)
        # And the live store holds version 7, the copy not; route 2 counts the graph
        self.assertEqual((out["live_after_held"], out["copy_after_held"]), (7, 6))
        self.assertEqual(out["store_held"][1]["lag"]["graphs"], 1, out["store_held"])
        # And one log line names cp2.multi and the lock
        with open(os.path.join(folder, "MIA", "mia.log"), encoding="utf-8") as f:
            lines = [line for line in f if "cp2.multi" in line and "lock" in line]
        self.assertEqual(len(lines), 1, lines)
        # And after the sync the copy holds it; without the lock the same save answers moved
        self.assertEqual(out["copy_after_sync"], 7)
        self.assertEqual((out["free"][0], out["free"][1].get("copy")), (200, "moved"), out["free"])
        # When a MIA without a copy saves cp2.multi
        plain = checkout_with({"accounts_enabled": True, "store": "files"}, drop=KEYS)
        plain_data = data_folder(plain)
        shutil.rmtree(plain_data, True)
        shutil.copytree(live, plain_data)
        done = run_main(plain, COMMON % (plain_data, copy_folder) + """
out["save"] = send("PUT", "/api/v2/graphs/cp2.multi", {"graph": changed_multi(), "expected_version": 6})
print(json.dumps(out))
""")
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        status, saved = last_json(done)["save"]
        # Then the answer has no copy key
        self.assertEqual(status, 200, saved)
        self.assertNotIn("copy", saved)

    @mark.req("REQ-API-104")
    def test_TC_API_103_no_write_while_the_live_store_does_not_answer_postgres(self):
        """TC-API-103 (a live database on a closed port, the real start): routes 9, 10, 11 and 14 answer 503 store_unreachable; the copy unchanged; routes 3 and 4 answer from the copy.
        Example: store database at 127.0.0.1:<free port>, copy = the sample store with plan.b -> four times 503; graph group of the copy unchanged; list and cp2.multi v4."""
        try:
            import psycopg  # noqa: F401
        except ImportError:
            self.skipTest("psycopg 3 is missing: MIA's database backend cannot be loaded here (requirements-db.txt)")
        from storage_files import FileBackend
        # Given copy set to a files copy (the sample store and plan.b) and the live store a database address where nothing listens
        copy_folder = es.new_folder(self, "editplus-copy-")
        ts.sample_store(FileBackend(copy_folder))
        fx.save_graph(FileBackend(copy_folder), fx.plan_b())
        before = ts.graph_group(FileBackend(copy_folder))
        folder, data = mia_with_copy(self, {"accounts_enabled": True, "store": "database"}, None, copy_folder)
        url = "postgresql://mia@127.0.0.1:%d/mia?connect_timeout=3" % free_port()
        # When the owner calls save, restore, arrangement save and copy, and reads the list and cp2.multi
        out = started(self, folder, url, copy_folder, """
graph = ask("/api/v2/graphs/cp2.multi")[1]["graph"]
body = {"description": graph["description"], "nodes": graph["nodes"], "edges": graph["edges"]}
out["writes"] = [send("PUT", "/api/v2/graphs/cp2.multi", {"graph": body}), send("POST", "/api/v2/graphs/cp2.multi/restore", {"version": 2}),
                 send("PUT", "/api/v2/graphs/cp2.multi/arrangement", {"positions": {"var.in": {"x": 1, "y": 2}}}),
                 send("POST", "/api/v2/graphs/cp2.multi/copy-step", {"step": "step.write", "target": "plan.b"})]
out["list"] = ask("/api/v2/graphs")
out["read"] = ask("/api/v2/graphs/cp2.multi")
""", env={"MIA_DATABASE_URL": url})
        # Then each write answers 503 store_unreachable
        self.assertEqual([(s, (a or {}).get("error")) for s, a in out["writes"]], [(503, "store_unreachable")] * 4, out["writes"])
        # And the copy's graph group and arrangements are unchanged entry by entry
        self.assertEqual(ts.graph_group(FileBackend(copy_folder)), json.loads(json.dumps(before)))
        # And the list and the graph are still read from the copy
        self.assertEqual(out["list"][0], 200, out["list"])
        self.assertEqual((out["read"][0], out["read"][1]["version"]), (200, 4), out["read"])

    @mark.req("REQ-API-104")
    def test_TC_API_103_no_write_while_the_live_store_does_not_answer_files(self):
        """TC-API-103 (a files live store whose folder is missing; create_app with live=, as the real start shares the folder with the accounts):
        routes 9, 10, 11, 14 answer 503 store_unreachable; neither store changes; routes 3 and 4 answer from the copy.
        Example: live folder renamed away -> four times 503; the copy and the folder away unchanged entry by entry; list 200, cp2.multi version 4."""
        from storage_files import FileBackend
        # Given a files copy and a files live store (AC-006 with plan.b), the backend reading the copy; then the live store's folder renamed away
        live, copy_folder = es.copy_store(self)
        api = Provider(self, FileBackend(copy_folder), live=lambda: FileBackend(live))
        owner = api.login("owner")
        os.rename(live, live + ".away")
        copy_before, live_before = ts.graph_group(FileBackend(copy_folder)), ts.graph_group(FileBackend(live + ".away"))
        graph = call(owner, "GET", MULTI)[1]["graph"]
        # When the owner calls save, restore, arrangement save and copy
        writes = [call(owner, "PUT", MULTI, {"graph": graph_body(graph)}), call(owner, "POST", MULTI + "/restore", {"version": 2}),
                  call(owner, "PUT", MULTI + "/arrangement", {"positions": {"var.in": {"x": 1, "y": 2}}}),
                  copy_step(owner, "cp2.multi", "step.write", "plan.b")]
        # Then each answers 503 store_unreachable
        self.assertEqual([(s, (a or {}).get("error")) for s, a in writes], [(503, "store_unreachable")] * 4, writes)
        # And neither store changed
        self.assertEqual(ts.graph_group(FileBackend(copy_folder)), copy_before)
        self.assertFalse(os.path.exists(live), "a write made the missing live folder")
        self.assertEqual(ts.graph_group(FileBackend(live + ".away")), live_before)
        # And the list and the graph are read from the copy
        self.assertEqual(call(owner, "GET", "/api/v2/graphs")[0], 200)
        status, read = call(owner, "GET", MULTI)
        self.assertEqual((status, read["version"]), (200, 4), read)


if __name__ == "__main__":
    unittest.main()
