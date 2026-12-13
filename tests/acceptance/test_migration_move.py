"""
Acceptance tests of the move of the old graph documents and of the removal of the old rows (groups MV, TR, RM of G-V4.GRAPHSTORE.MIGRATION):
TC-WFM-200 to TC-WFM-208, TC-SLY-042 and TC-WFM-217 (REQ-WFM-200 to 215, REQ-SLY-040, REQ-WFM-228); the cases of amendment A-244 (D-578,
Verify findings V-1, V-2, V-4): TC-WFM-203 (c), TC-WFM-204 (equal versions), TC-WFM-206 (d); the cases of amendment A-245 (D-580, re-verify
finding R-1): TC-WFM-203 (d), TC-WFM-204 (A, B, A); the case of amendment A-247 (D-583, finding V-13): TC-WFM-221 (an old context graph is refused by design,
so no other check keeps a context graph in its store). The A-245 cases are green on the code they were drafted against (the code was right, the checks
had a gap); each is shown able to fail by its planted defect in fix-round/defects-a245.json (TR-MIGRATION-009).

The old `review` is the extension's document, built at test time with its counts asserted (TR-MIGRATION-002); old rows are written straight
through the backend with chosen authors and times (helpers/migration_stores.py). The fingerprint of the one-version `review` store is the
hand-computed FINGERPRINT with its canonical JSON beside it (TR-MIGRATION-004). TC-WFM-200, TC-WFM-205 and TC-SLY-042 run on a files store and
on a throw-away PostgreSQL 16 (TR-MIGRATION-005; skipped visibly where podman, the image or psycopg 3 is missing). Interruptions come from
FailingBackend at a named write, found in a logged run of the same store; each check first asserts that the faulty run wrote and stopped there
(TR-MIGRATION-006). Every store lies in a new temporary folder or a throw-away database (TR-MIGRATION-011).
TC-SLY-042 is green from the start: it guards the backends' existing `remove`. The others are red until graph_migration.py is built.

Run with: python tests/acceptance/test_migration_move.py
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                                           # noqa: E402
import graph_migration                                                             # noqa: E402
from graph_migration import MigrationRefused                                       # noqa: E402
from core_stores import FailingBackend, Interrupted, fixture_graph, fresh_backend, stop_database   # noqa: E402
from transfer_stores import WriteLog, clone_folder, entries                        # noqa: E402
import migration_stores as ms                                                      # noqa: E402
from graph_model import GraphModel                                                 # noqa: E402
from mia_agent import Storage                                                        # noqa: E402
from storage_files import FileBackend                                              # noqa: E402

REVIEW_TOOL = "review_chat.run_review"


def tearDownModule():
    stop_database()


def folder(test, prefix):
    path = tempfile.mkdtemp(prefix=prefix)
    test.addCleanup(shutil.rmtree, path, True)
    ms.assert_throw_away(test, path)
    return path


def files_store(test):
    backend = fresh_backend("files", test)
    ms.assert_throw_away(test, backend)
    return backend


def description_of(doc):
    """REQ-WFM-202 by hand: the title, then one line `<step>: <note>` per note, in step order"""
    lines = ([doc["title"]] if doc.get("title") else []) + ["%s: %s" % (n["id"], n["note"]) for n in doc["nodes"] if n.get("note")]
    return "\n".join(lines)


def change_record(backend, graph_id, version):
    return Storage(backend).get("graph_changes", "%s/%d" % (graph_id, version))["doc"]


def changes(backend):
    """{record ID: document} of every record of changes"""
    return {i: Storage(backend).get("graph_changes", i)["doc"] for i in backend.ids("graph_changes")}


def migrate_record(graph_id, version, table, source_id, author, time):
    """the `migrate` record of REQ-WFM-205 (interface.md): version n made from old version n"""
    return {"graph": graph_id, "version": version, "from_version": version - 1, "kind": "migrate",
            "entries": [{"n": 1, "op": "migrate", "source_table": table, "source_id": source_id, "source_version": version,
                         "source_author": author, "source_time": time}]}


def numbers(backend, graph_id):
    return [v["version"] for v in GraphModel(Storage(backend)).graph_versions(graph_id)]


def text_lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class EveryVersionMoves(unittest.TestCase):
    def check_on(self, kind):
        # Given: a throw-away store with `review` in three versions (library, owner, owner)
        backend = ms.three_versions_store(fresh_backend(kind, self))
        ms.assert_throw_away(self, backend)
        docs = ms.review_versions()
        # When: the move runs
        graph_migration.move_documents(Storage(backend))
        # Then: stored `review` has versions 1 to 3, version n made from old version n (its description)
        model = GraphModel(Storage(backend))
        self.assertEqual(numbers(backend, "review"), [1, 2, 3])
        self.assertEqual([model.read_graph("review", n)["description"] for n in (1, 2, 3)], [description_of(doc) for doc in docs])
        # And: review/1 to review/3 are `migrate` records with one entry naming the old table, ID, version, author and time
        self.assertEqual(sorted(backend.ids("graph_changes")), ["review/1", "review/2", "review/3"])
        for n, (author, time) in enumerate(zip(ms.REVIEW_AUTHORS, ms.STAMPS), start=1):
            self.assertEqual(change_record(backend, "review", n), migrate_record("review", n, "workflows", "review", author, time))

    @mark.req("REQ-WFM-200", "REQ-WFM-205")
    def test_every_old_version_becomes_a_version_with_its_origin_on_files(self):
        """TC-WFM-200 (files): review in three versions becomes stored versions 1 to 3, each with a `migrate` record.

        Example: review/2 = {kind: migrate, from_version: 1, entries: [{op: migrate, source_table: workflows, source_version: 2, source_author: owner, ...}]}.
        """
        self.check_on("files")

    @mark.req("REQ-WFM-200", "REQ-WFM-205")
    def test_every_old_version_becomes_a_version_with_its_origin_on_postgres(self):
        """TC-WFM-200 (PostgreSQL 16): the same move on a throw-away database.

        Example: review/1 = {kind: migrate, from_version: 0, entries: [{source_table: workflows, source_id: review, source_author: library, ...}]}.
        """
        self.check_on("postgres")


class ReviewInTheStoredForm(unittest.TestCase):
    @mark.req("REQ-WFM-201", "REQ-WFM-202", "REQ-WFM-203")
    def test_review_converts_to_the_stored_form(self):
        """TC-WFM-201: the extension's review becomes 8 transforms with toolbox_id review_chat.run_review and 9 data steps, its title and notes the
        description, its connections e1 to e16; a connection's own ID is kept; a document without title and notes has an empty description.

        Example: step `keywords` -> {"type": "transform", "toolbox_id": "review_chat.run_review"}; connection 1 (question -> keywords) -> e1.
        """
        # Given: the document the review extension writes (17 steps, 16 connections asserted), one with a connection `x7`, one without title and notes
        doc = ms.review_document()
        with_id = {"nodes": [{"id": "a", "kind": "data"}, {"id": "p", "kind": "process"}], "edges": [{"id": "x7", "from": "a", "to": "p"}], "implemented_by": "m.run"}
        bare = {"nodes": [{"id": "a", "kind": "data"}], "edges": []}
        # When: each is converted as the move converts it
        graph = graph_migration.to_stored("review", doc)["graph"]
        kept = graph_migration.to_stored("x", with_id)["graph"]
        empty = graph_migration.to_stored("e", bare)["graph"]
        # Then: 8 transform steps with the extension's code and 9 data steps, the same IDs in the same order
        self.assertEqual(graph["nodes"][:2], [{"id": "question", "data": {"type": "data"}},
                                              {"id": "keywords", "data": {"type": "transform", "toolbox_id": REVIEW_TOOL}}])
        expected = [{"id": n["id"], "data": {"type": "transform", "toolbox_id": REVIEW_TOOL} if n["kind"] == "process" else {"type": "data"}} for n in doc["nodes"]]
        self.assertEqual(graph["nodes"], expected)
        self.assertEqual([n["data"]["type"] for n in graph["nodes"]].count("transform"), 8)
        # And: the description is `Literature review` and 17 lines `<step>: <note>` in step order, no trailing newline
        lines = graph["description"].split("\n")
        self.assertEqual((lines[0], len(lines)), ("Literature review", 18))
        self.assertEqual(lines[1:], ["%s: %s" % (n["id"], n["note"]) for n in doc["nodes"]])
        # And: the connections are e1 to e16 in the old order with the same ends; x7 keeps its ID; the empty document has an empty description
        self.assertEqual([(e["id"], e["from"], e["to"]) for e in graph["edges"]],
                         [("e%d" % n, e["from"], e["to"]) for n, e in enumerate(doc["edges"], start=1)])
        self.assertEqual([e["id"] for e in kept["edges"]], ["x7"])
        self.assertEqual(empty["description"], "")


class DerivedDocuments(unittest.TestCase):
    @mark.req("REQ-WFM-204")
    def test_derived_documents_are_listed_not_moved(self):
        """TC-WFM-202: the documents sync_skills wrote for verify_claim and chat are listed with their skill's stored graph or `not imported yet`.

        Example: report rows "verify_claim → verify.single@1" and "chat → not imported yet"; graphs in the store: review, verify.single@1.
        """
        # Given: review, the derived documents of verify_claim and chat, and the stored graph verify.single@1
        backend = ms.review_store(files_store(self))
        ms.write_old(backend, "workflows", "verify_claim", ms.derived_document("verify_claim", "verify.single@1"), "sync", ms.STAMPS[1])
        ms.write_old(backend, "workflows", "chat", ms.derived_document("chat", "chat@1"), "sync", ms.STAMPS[1])
        ms.stored(backend, fixture_graph("verify.single@1"), "import")
        # When: the move runs and its report is written
        report = graph_migration.move_documents(Storage(backend))
        _, txt = graph_migration.write_report(report, folder(self, "reports-"))
        # Then: no stored graph verify_claim or chat; review is moved
        self.assertEqual(sorted(backend.ids("graphs")), ["review", "verify.single@1"])
        self.assertEqual(numbers(backend, "review"), [1])
        # And: the report lists both derived documents with their graph
        self.assertEqual(sorted(report["derived"], key=lambda row: row["document"]),
                         [{"document": "chat", "skill": "chat", "graph": "not imported yet"},
                          {"document": "verify_claim", "skill": "verify_claim", "graph": "verify.single@1"}])
        self.assertEqual(sorted(line for line in text_lines(txt) if " → " in line), ["chat → not imported yet", "verify_claim → verify.single@1"])


class AllOrNothing(unittest.TestCase):
    @mark.req("REQ-WFM-206")
    def test_a_graph_that_cannot_be_converted_stops_the_whole_move(self):
        """TC-WFM-203 (a): with review and a document `bad` that has a step of kind `loop`, nothing is written and `bad` is named with node_identity.

        Example: report["refused"] == [{"graph": "bad", "rule": "node_identity", "detail": "spin"}]; every table as before.
        """
        # Given: review and `bad` (a step of kind loop, written below the save path, which would refuse it)
        backend = ms.review_store(files_store(self))
        bad = {"nodes": [{"id": "in", "kind": "data"}, {"id": "spin", "kind": "loop"}], "edges": [{"from": "in", "to": "spin"}], "implemented_by": "x.run", "title": "bad"}
        ms.write_old(backend, "workflows", "bad", bad, "owner", ms.STAMPS[1])
        before = entries(backend)
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: no header, step, connection or graph_changes record was written
        self.assertEqual(entries(backend), before)
        self.assertEqual((backend.ids("graphs"), backend.ids("graph_nodes"), backend.ids("graph_edges"), backend.ids("graph_changes")), ([], [], [], []))
        # And: the report names bad with node_identity and says nothing was moved
        self.assertEqual((report["moved"], report["refused"]), (False, [{"graph": "bad", "rule": "node_identity", "detail": "spin"}]))

    @mark.req("REQ-WFM-208")
    def test_a_stored_graph_of_the_same_name_is_not_overwritten(self):
        """TC-WFM-203 (b): an old review and a stored review saved by hand: nothing moves and review is named as conflict.

        Example: refused rows [("review", "conflict")]; stored review keeps its one version; no graph_changes record.
        """
        # Given: the old review and a stored review that no migrate entry names
        backend = ms.review_store(files_store(self))
        ms.stored(backend, ms.simple_graph("review", "saved by hand"))
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: nothing moved
        self.assertEqual((numbers(backend, "review"), backend.ids("graph_changes")), ([1], []))
        # And: the report names review with conflict
        self.assertEqual((report["moved"], [(r["graph"], r["rule"]) for r in report["refused"]]), (False, [("review", "conflict")]))

    @mark.req("REQ-WFM-206")
    def test_a_migrate_record_the_record_tables_would_refuse_stops_the_whole_move(self):
        """TC-WFM-203 (c) (A-244, V-2): old a1 by the owner and z9 with an empty author, whose `migrate` record the record tables refuse
        (source_author must not be empty): nothing is written and z9 is named with schema and source_author.

        Example: report["refused"] == [{"graph": "z9", "rule": "schema", "detail": "source_author"}]; every table as before.
        """
        # Given: two sound old graphs, a1 by the owner and z9 with an empty author (written below the save path)
        backend = files_store(self)
        ms.write_old(backend, "workflows", "a1", ms.plain_document("a1"), "owner", ms.STAMPS[0])
        ms.write_old(backend, "workflows", "z9", ms.plain_document("z9"), "", ms.STAMPS[1])
        before = entries(backend)
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: nothing was written, a1 included
        self.assertEqual(entries(backend), before)
        self.assertEqual((backend.ids("graphs"), backend.ids("graph_changes")), ([], []))
        # And: the report names z9 with the record's refusal and says nothing was moved
        self.assertEqual((report["moved"], report["refused"]), (False, [{"graph": "z9", "rule": "schema", "detail": "source_author"}]))

    @mark.req("REQ-WFM-206")
    def test_a_refused_migrate_record_of_a_later_version_stops_the_whole_move(self):
        """TC-WFM-203 (d) (A-245, R-1): old a1 by the owner and z9 whose version 1 is by the owner and whose version 2 (other content) has an empty
        author: the record of z9 version 2 would be refused, so nothing is written and z9 is named with schema and source_author.

        Example: report["refused"] == [{"graph": "z9", "rule": "schema", "detail": "source_author"}]; every table as before.
        """
        # Given: a1 by the owner; z9 in two versions of different content, the second with an empty author (written below the save path)
        backend = files_store(self)
        ms.write_old(backend, "workflows", "a1", ms.plain_document("a1"), "owner", ms.STAMPS[0])
        ms.write_old(backend, "workflows", "z9", ms.plain_document("z9", "first"), "owner", ms.STAMPS[0])
        ms.write_old(backend, "workflows", "z9", ms.plain_document("z9", "second"), "", ms.STAMPS[1])
        before = entries(backend)
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: nothing was written, a1 and z9 version 1 included
        self.assertEqual(entries(backend), before)
        self.assertEqual((backend.ids("graphs"), backend.ids("graph_changes")), ([], []))
        # And: the report names z9 with the refusal of its version 2's record and says nothing was moved
        self.assertEqual((report["moved"], report["refused"]), (False, [{"graph": "z9", "rule": "schema", "detail": "source_author"}]))

    @mark.req("REQ-WFM-206")
    def test_an_old_context_graph_is_refused_and_stops_the_whole_move(self):
        """TC-WFM-221 (A-247, V-13): an old context graph in the store is refused with the rules of its kind, so nothing is moved and nothing is written.

        Example: report == {kind: real, moved: False, refused: [{graph: ctx, rule: category, detail: topic}, {graph: ctx, rule: source_note, detail: topic}]}; review not moved.
        """
        # Given: old review (sound) and the old context graph `ctx` (its document form has no category, no source note and no relation)
        backend = ms.context_store(files_store(self))
        before = entries(backend)
        # When: the real move runs
        report = graph_migration.real_move(Storage(backend))
        # Then: nothing was written, review included (all or nothing)
        self.assertEqual(entries(backend), before)
        self.assertEqual((backend.ids("graphs"), backend.ids("graph_nodes"), backend.ids("graph_edges"), backend.ids("graph_changes")), ([], [], [], []))
        # And: the report is of kind real, says nothing was moved, and names ctx with the rules category and source_note
        self.assertEqual((report["kind"], report["moved"]), ("real", False))
        self.assertEqual(report["refused"], [{"graph": "ctx", "rule": "category", "detail": "topic"}, {"graph": "ctx", "rule": "source_note", "detail": "topic"}])
        # And: the readable text of the report names ctx with both rules, so the owner can see which graph to rebuild with the builder
        text = "\n".join(graph_migration.report_lines(report))
        self.assertIn("refused ctx: category", text)
        self.assertIn("refused ctx: source_note", text)


class RunAgain(unittest.TestCase):
    @mark.req("REQ-WFM-207")
    def test_a_second_move_writes_nothing(self):
        """TC-WFM-204 (again): the move run a second time on the moved store makes no write at all.

        Example: the write log of the second run is [].
        """
        # Given: the store of TC-WFM-200, moved once
        backend = ms.three_versions_store(files_store(self))
        graph_migration.move_documents(Storage(backend))
        # When: the move runs again, every write logged
        log = WriteLog(backend)
        graph_migration.move_documents(Storage(log))
        # Then: it wrote nothing
        self.assertEqual(log.log, [])

    @mark.req("REQ-WFM-207")
    def test_a_version_not_kept_is_not_saved_by_a_second_move(self):
        """TC-WFM-204 (equal versions) (A-244, V-1): old versions A, A, B; the move run twice gives the same stored versions and records as once.

        Example: stored versions [1, 2] (A, B) after both runs; the second run writes nothing; records g/1 (old 1) and g/2 (old 3).
        """
        # Given: the old graph g in versions A, A, B, moved once
        backend = files_store(self)
        a, b = ms.plain_document("g", "A"), ms.plain_document("g", "B")
        for doc, time in zip((a, a, b), ms.STAMPS):
            ms.write_old(backend, "workflows", "g", doc, "owner", time)
        graph_migration.move_documents(Storage(backend))
        once = (numbers(backend, "g"), changes(backend), GraphModel(Storage(backend)).read_graph("g"))
        self.assertEqual(once[0], [1, 2])
        # When: the move runs again, every write logged
        log = WriteLog(backend)
        report = graph_migration.move_documents(Storage(log))
        # Then: it wrote nothing; versions, records and the newest content are those of the first run
        self.assertEqual(log.log, [])
        self.assertEqual((numbers(backend, "g"), changes(backend), GraphModel(Storage(backend)).read_graph("g")), once)
        self.assertEqual([(r["entries"][0]["source_version"], r["version"]) for _, r in sorted(once[1].items())], [(1, 1), (3, 2)])
        # And: its report still says version 2 was not kept
        self.assertEqual((report["rows"][0]["versions"], report["rows"][0]["differences"]), ([3, 2], ["version 2: not kept, same content as version 1"]))

    @mark.req("REQ-WFM-207")
    def test_a_version_equal_to_an_older_one_but_not_to_the_one_before_is_kept(self):
        """TC-WFM-204 (A, B, A) (A-245, R-1): old versions A, B, A; "not kept" compares with the version before it only, so version 3 (A again
        after B) is kept; the move run twice gives stored A, B, A both times and the second run writes nothing.

        Example: stored versions [1, 2, 3] with contents A, B, A after both runs; records g/1, g/2, g/3 naming old 1, 2, 3; second write log [].
        """
        # Given: the old graph g in versions A, B, A
        backend = files_store(self)
        a, b = ms.plain_document("g", "A"), ms.plain_document("g", "B")
        for doc, time in zip((a, b, a), ms.STAMPS):
            ms.write_old(backend, "workflows", "g", doc, "owner", time)
        # When: the move runs once
        graph_migration.move_documents(Storage(backend))
        # Then: three stored versions, the third with the content of the first, one record per old version
        model = GraphModel(Storage(backend))
        once = (numbers(backend, "g"), changes(backend), [ms.content(model.read_graph("g", n)) for n in numbers(backend, "g")])
        self.assertEqual(once[0], [1, 2, 3])
        self.assertEqual((once[2][2], once[2][1] != once[2][0]), (once[2][0], True))
        self.assertEqual([(r["entries"][0]["source_version"], r["version"]) for _, r in sorted(once[1].items())], [(1, 1), (2, 2), (3, 3)])
        # When: the move runs again, every write logged
        log = WriteLog(backend)
        graph_migration.move_documents(Storage(log))
        # Then: it wrote nothing; versions, records and contents are those of the first run
        self.assertEqual(log.log, [])
        self.assertEqual((numbers(backend, "g"), changes(backend), [ms.content(model.read_graph("g", n)) for n in numbers(backend, "g")]), once)

    @mark.req("REQ-WFM-207")
    def test_an_interrupted_move_finishes_on_the_next_run(self):
        """TC-WFM-204 (interrupted): the move fails at the first write of review version 2; run again without the fault it ends like one uninterrupted run.

        Example: versions 1 to 3 of review; the three migrate records equal those of the uninterrupted run.
        """
        # Given: the store of TC-WFM-200 and, on a copy of it, an uninterrupted logged run that shows where review version 2 is first written
        start = ms.three_versions_store(files_store(self))
        clean = WriteLog(clone_folder(start, self))
        graph_migration.move_documents(Storage(clean))
        headers = [n for n, write in enumerate(clean.log, start=1) if write == ("append", "graphs|review")]
        self.assertEqual(len(headers), 3)
        position = headers[1]          # the second header of review: its version 2 changes only the description, which lives in the header
        # When: the move runs behind a backend that fails at that write, then again without the fault
        faulty = clone_folder(start, self)
        failing = FailingBackend(faulty, fail_at=position)
        with self.assertRaises(Interrupted):
            graph_migration.move_documents(Storage(failing))
        self.assertTrue(failing.fired)
        self.assertEqual(failing.writes, position - 1)
        self.assertGreaterEqual(failing.writes, 1)
        graph_migration.move_documents(Storage(faulty))
        # Then: versions 1 to 3 and one migrate record each, as the uninterrupted run left them
        self.assertEqual(numbers(faulty, "review"), [1, 2, 3])
        done, after = GraphModel(Storage(clean.backend)), GraphModel(Storage(faulty))
        self.assertEqual([after.read_graph("review", n) for n in (1, 2, 3)], [done.read_graph("review", n) for n in (1, 2, 3)])
        self.assertEqual(changes(faulty), changes(clean.backend))


class TheTrial(unittest.TestCase):
    def check_on(self, kind):
        # Given: a live store with review (one version), an account, a vote and a skill run
        live = ms.review_store(fresh_backend(kind, self))
        ms.assert_throw_away(self, live)
        storage = Storage(live)
        storage.put("accounts", "anna", {"name": "anna", "role": "owner"}, "anna")
        storage.put("votes", "v1", {"user": "anna", "subject": "m1", "category": "reactions", "value": 1}, "anna")
        storage.put("skill_runs", "run-1", {"run": "run-1", "skill": "verify_claim", "skill_version": 1, "account": "anna",
                                            "started": "2026-11-28T10:00:00", "state": "done"}, "anna")
        before = entries(live)
        # When: the owner runs the trial
        report, copy = graph_migration.trial(live)
        self.addCleanup(shutil.rmtree, copy, True)
        # Then: every record of the live store, with all versions, authors and times, is as before
        self.assertEqual(entries(live), before)
        # And: the throw-away store holds stored review version 1, outside the live data folder and the checkout's data folder
        self.assertEqual((report["kind"], numbers(FileBackend(copy), "review")), ("trial", [1]))
        ms.assert_throw_away(self, copy)
        if kind == "files":
            self.assertFalse(os.path.realpath(copy).startswith(os.path.realpath(live.root) + os.sep))

    @mark.req("REQ-WFM-209")
    def test_the_trial_changes_nothing_real_on_files(self):
        """TC-WFM-205 (files): the trial copies the live store into a new files store and moves there; the live store is unchanged.

        Example: entries(live) before == after; the copy has review version 1.
        """
        self.check_on("files")

    @mark.req("REQ-WFM-209")
    def test_the_trial_changes_nothing_real_on_postgres(self):
        """TC-WFM-205 (PostgreSQL 16): the same trial with the live store in a throw-away database.

        Example: the account, the vote and the skill run keep their single versions, authors and times.
        """
        self.check_on("postgres")


class DropSearchNote:
    """the planted fault of TC-WFM-206 (c): the stored header of review reads without the line of `search` in its description"""

    def __init__(self, backend):
        self.backend = backend

    def versions(self, table, record_id):
        found = self.backend.versions(table, record_id)
        if table == "graphs" and record_id == "review":
            found = json.loads(json.dumps(found))
            for entry in found:
                data = entry["doc"]["data"]
                data["description"] = "\n".join(line for line in data["description"].split("\n") if not line.startswith("search: "))
        return found

    def __getattr__(self, name):
        return getattr(self.backend, name)


class TheReport(unittest.TestCase):
    ROW = {"graph": "review", "table": "workflows", "steps": [17, 17], "connections": [16, 16], "versions": [1, 1], "differences": []}

    @mark.req("REQ-WFM-210", "REQ-WFM-212")
    def test_the_report_compares_and_carries_the_hand_computed_fingerprint(self):
        """TC-WFM-206 (a): review in one version: the trial and the real move report 17/17 steps, 16/16 connections, 1/1 versions, no difference,
        kinds trial and real, both with the fingerprint computed by hand.

        Example: "review: steps 17/17, connections 16/16, versions 1/1, differences none"; fingerprint 71e2bfe3...a3b.
        """
        # Given: review in one version; its old rows in canonical JSON are the written-out text, whose SHA-256 is the hand-computed fingerprint
        backend = ms.review_store(files_store(self))
        self.assertEqual(ms.canonical(ms.old_rows(backend)), ms.CANONICAL)
        self.assertEqual(ms.sha256(ms.CANONICAL), ms.FINGERPRINT)
        reports = folder(self, "reports-")
        # When: the trial runs and its report is written
        report, copy = graph_migration.trial(backend)
        self.addCleanup(shutil.rmtree, copy, True)
        json_path, txt_path = graph_migration.write_report(report, reports)
        # Then: one row with the counts and no difference, kind trial, the hand-computed fingerprint
        self.assertEqual((report["kind"], report["fingerprint"], report["rows"]), ("trial", ms.FINGERPRINT, [self.ROW]))
        self.assertEqual([line for line in text_lines(txt_path) if line.startswith("review:")],
                         ["review: steps 17/17, connections 16/16, versions 1/1, differences none"])
        self.assertEqual((os.path.dirname(json_path), os.path.basename(json_path).endswith("-trial.json"), txt_path.endswith("-trial.txt")), (reports, True, True))
        written = read_json(json_path)
        self.assertEqual((written["kind"], written["fingerprint"], written["rows"]), ("trial", ms.FINGERPRINT, [self.ROW]))
        # And: the real move on the same store reports kind real with the same fingerprint
        real = graph_migration.real_move(Storage(backend))
        self.assertEqual((real["kind"], real["fingerprint"], real["rows"]), ("real", ms.FINGERPRINT, [self.ROW]))

    @mark.req("REQ-WFM-211")
    def test_two_equal_consecutive_versions_are_reported_as_not_kept(self):
        """TC-WFM-206 (b): an old graph whose version 2 equals version 1 gets one stored version, and the report says why.

        Example: differences ["version 2: not kept, same content as version 1"], versions [2, 1].
        """
        # Given: the old graph twin with two equal versions
        backend = files_store(self)
        twin = {"nodes": [{"id": "a", "kind": "data", "note": "in"}, {"id": "p", "kind": "process"}, {"id": "b", "kind": "data"}],
                "edges": [{"from": "a", "to": "p"}, {"from": "p", "to": "b"}], "implemented_by": "twin.run", "title": "twin"}
        ms.write_old(backend, "workflows", "twin", twin, "owner", ms.STAMPS[0])
        ms.write_old(backend, "workflows", "twin", twin, "owner", ms.STAMPS[1])
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: one stored version, reported as not kept
        self.assertEqual(numbers(backend, "twin"), [1])
        self.assertEqual(report["rows"], [{"graph": "twin", "table": "workflows", "steps": [3, 3], "connections": [2, 2], "versions": [2, 1],
                                           "differences": ["version 2: not kept, same content as version 1"]}])

    @mark.req("REQ-WFM-211")
    def test_a_dropped_note_is_reported(self):
        """TC-WFM-206 (c): with a planted fault that drops the note of `search` from the stored description, the report names it.

        Example: differences ["description: note of search missing"].
        """
        # Given: review in one version behind a backend whose stored review reads without the line of search
        backend = DropSearchNote(ms.review_store(files_store(self)))
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: the one difference is the missing note
        self.assertEqual(report["rows"], [dict(self.ROW, differences=["description: note of search missing"])])

    @mark.req("REQ-WFM-211")
    def test_fields_the_stored_form_does_not_carry_are_reported(self):
        """TC-WFM-206 (d) (A-244, V-4): an old step with `label` and `inputs`, a connection with `label` and a document field `kind` are reported as
        not moved, steps first, then connections, then the document, each field by name.

        Example: differences ["step a: inputs not moved", "step a: label not moved", "connection e2: label not moved", "graph: kind not moved"].
        """
        # Given: one old version with fields the conversion of REQ-WFM-201 to 203 does not carry
        backend = files_store(self)
        doc = ms.plain_document("odd")
        doc["nodes"][0].update(label="Question", inputs=["q"])
        doc["edges"][1]["label"] = "result"
        doc["kind"] = "workflow"
        ms.write_old(backend, "workflows", "odd", doc, "owner", ms.STAMPS[0])
        # When: the move runs
        report = graph_migration.move_documents(Storage(backend))
        # Then: it moved, and the row names every field that was not moved
        self.assertTrue(report["moved"])
        self.assertEqual(report["rows"][0]["differences"],
                         ["step a: inputs not moved", "step a: label not moved", "connection e2: label not moved", "graph: kind not moved"])


class Removal(unittest.TestCase):
    def moved(self, extra=None):
        """a store after a real move of review (and of what `extra` adds first), its real report written; (backend, storage, report path)"""
        backend = ms.review_store(files_store(self))
        if extra:
            extra(backend)
        storage = Storage(backend)
        report = graph_migration.real_move(storage)
        json_path, _ = graph_migration.write_report(report, folder(self, "reports-"))
        return backend, storage, json_path

    @mark.req("REQ-WFM-213")
    def test_the_trial_report_is_refused(self):
        """TC-WFM-207 (a): the removal asked with the trial report is refused and every old row stays.

        Example: MigrationRefused("not a real-move report ..."); old rows unchanged.
        """
        # Given: a store after a real move, and a trial report of the same store
        backend, storage, _ = self.moved()
        trial, copy = graph_migration.trial(backend)
        self.addCleanup(shutil.rmtree, copy, True)
        trial_path, _ = graph_migration.write_report(trial, folder(self, "reports-"))
        before = ms.old_rows(backend)
        # When: the owner asks for the removal with the trial report
        with self.assertRaises(MigrationRefused) as refused:
            graph_migration.remove_old_rows(storage, trial_path, folder(self, "archive-"))
        # Then: refused with its fixed first words, every old row still there
        self.assertTrue(str(refused.exception).startswith("not a real-move report"), str(refused.exception))
        self.assertEqual(ms.old_rows(backend), before)

    @mark.req("REQ-WFM-213")
    def test_a_report_of_rows_that_changed_since_is_refused(self):
        """TC-WFM-207 (b): after a new old version of review the real report no longer matches and is refused.

        Example: MigrationRefused("the old rows changed since the report ..."); review keeps both old versions.
        """
        # Given: a store after a real move, then a new old version of review
        backend, storage, report = self.moved()
        ms.write_old(backend, "workflows", "review", ms.review_versions()[1], "owner", ms.STAMPS[1])
        before = ms.old_rows(backend)
        # When: the owner asks for the removal with the real report
        with self.assertRaises(MigrationRefused) as refused:
            graph_migration.remove_old_rows(storage, report, folder(self, "archive-"))
        # Then: refused with its fixed first words, every old row still there
        self.assertTrue(str(refused.exception).startswith("the old rows changed since the report"), str(refused.exception))
        self.assertEqual((ms.old_rows(backend), len(backend.versions("workflows", "review"))), (before, 2))

    @mark.req("REQ-WFM-214")
    def test_a_failing_archive_write_removes_nothing(self):
        """TC-WFM-207 (c): when the archive cannot be written, the removal is refused and no old row is removed.

        Example: the archive folder lies below a plain file; the call raises; workflows still holds review.
        """
        # Given: a store after a real move; an archive folder that cannot be made (its parent is a file)
        backend, storage, report = self.moved()
        blocker = os.path.join(folder(self, "blocked-"), "a-file")
        with open(blocker, "w", encoding="utf-8") as f:
            f.write("not a folder")
        before = ms.old_rows(backend)
        # When: the owner asks for the removal
        with self.assertRaises((MigrationRefused, OSError)):
            graph_migration.remove_old_rows(storage, report, os.path.join(blocker, "archive"))
        # Then: no old row was removed
        self.assertEqual((ms.old_rows(backend), backend.ids("workflows")), (before, ["review"]))

    @mark.req("REQ-WFM-213", "REQ-WFM-214")
    def test_the_real_report_archives_first_then_removes(self):
        """TC-WFM-207 (d): with the real report the archive file holds every old row with the report's fingerprint, then no old row is left.

        Example: archive {"fingerprint": "71e2bfe3...a3b", "rows": [["workflows", "review", 1, <doc>, "library", "2026-10-28T09:00:00"]]}.
        """
        # Given: a store after a real move of review in one version
        backend, storage, report = self.moved()
        archive = folder(self, "archive-")
        # When: the owner removes the old rows with the real report
        answer = graph_migration.remove_old_rows(storage, report, archive)
        # Then: the archive holds every old row and version with the fingerprint (the rows are the written-out canonical JSON)
        self.assertEqual(answer["removed"], [["workflows", "review"]])
        self.assertEqual((os.path.dirname(answer["archive"]), answer["archive"].endswith("-archive.json")), (archive, True))
        self.assertEqual(read_json(answer["archive"]), {"fingerprint": ms.FINGERPRINT, "rows": json.loads(ms.CANONICAL)})
        # And: no old row is left
        self.assertEqual((backend.ids("workflows"), backend.ids("context_graphs")), ([], []))

    @mark.req("REQ-WFM-215")
    def test_an_interrupted_removal_finishes_with_the_same_report(self):
        """TC-WFM-208: the removal fails at the remove of scratch after the archive; run again with the same report it ends with no old row and one archive.

        Example: first run: archive written, review gone, scratch left; second run: no old row, one archive file with both rows.
        """
        # Given: old review and scratch (a second workflow, removed after review), a real-move report; a logged run on a copy shows the write that removes scratch
        add_scratch = lambda backend: ms.write_old(backend, "workflows", "scratch", ms.plain_document("Scratch"), "owner", ms.STAMPS[1])     # noqa: E731
        backend, storage, report = self.moved(add_scratch)
        rows = ms.old_rows(backend)
        logged = WriteLog(clone_folder(backend, self))
        graph_migration.remove_old_rows(Storage(logged), report, folder(self, "archive-"))
        position = logged.log.index(("remove", "workflows|scratch")) + 1
        archive = folder(self, "archive-")
        # When: the owner removes behind a backend that fails at that write
        failing = FailingBackend(backend, fail_at=position)
        with self.assertRaises(Interrupted):
            graph_migration.remove_old_rows(Storage(failing), report, archive)
        # Then: the injector fired at that write; the archive is written, review is gone, scratch is left
        self.assertEqual((failing.fired, failing.writes), (True, position - 1))
        self.assertGreaterEqual(failing.writes, 1)
        self.assertEqual((len(os.listdir(archive)), backend.ids("workflows"), backend.ids("context_graphs")), (1, ["scratch"], []))
        # And: the same report again leaves no old row and one archive file holding both
        graph_migration.remove_old_rows(storage, report, archive)
        self.assertEqual((backend.ids("workflows"), backend.ids("context_graphs")), ([], []))
        files = os.listdir(archive)
        self.assertEqual(len(files), 1)
        kept = read_json(os.path.join(archive, files[0]))
        self.assertEqual(sorted(kept["rows"], key=lambda row: json.dumps(row, sort_keys=True)), rows)

    @mark.req("REQ-WFM-228")
    def test_the_removal_touches_only_the_old_tables(self):
        """TC-WFM-217: after a real move with old review and stored graphs, the removes name only workflows/review.

        Example: removes ["workflows|review"]; graphs, graph_nodes, graph_edges, graph_changes keep every version.
        """
        # Given: old review, the stored graph verify.single@1 beside it, a real move and its report
        def extra(backend):
            ms.stored(backend, fixture_graph("verify.single@1"), "import")
        backend, _, report = self.moved(extra)
        before = {t: v for t, v in entries(backend).items() if t not in ms.OLD_TABLES}
        # When: the owner removes the old rows, every backend write logged
        log = WriteLog(backend)
        graph_migration.remove_old_rows(Storage(log), report, folder(self, "archive-"))
        # Then: the removes name only the old record
        self.assertEqual(sorted(name for kind, name in log.log if kind == "remove"), ["workflows|review"])
        # And: every record of every other table keeps its versions
        self.assertEqual({t: v for t, v in entries(backend).items() if t not in ms.OLD_TABLES}, before)


class BackendRemove(unittest.TestCase):
    def check_on(self, kind):
        # Given: workflows/review in two versions and graphs/review beside it, written straight through the backend
        backend = fresh_backend(kind, self)
        ms.assert_throw_away(self, backend)
        for doc, time in zip(ms.review_versions()[:2], ms.STAMPS):
            ms.write_old(backend, "workflows", "review", doc, "owner", time)
        ms.write_old(backend, "graphs", "review", {"id": "review", "data": {"kind": "workflow", "nodes": [], "edges": []}}, "owner", ms.STAMPS[2])
        graphs = backend.versions("graphs", "review")
        # When: workflows/review is removed
        backend.remove("workflows", "review")
        # Then: its versions are gone and it leaves the list of workflows
        self.assertEqual((backend.versions("workflows", "review"), "review" in backend.ids("workflows")), ([], False))
        # And: graphs/review keeps its versions
        self.assertEqual(backend.versions("graphs", "review"), graphs)

    @mark.req("REQ-SLY-040")
    def test_the_files_backend_removes_every_version(self):
        """TC-SLY-042 (files): remove("workflows", "review") leaves no version and keeps graphs/review; green from the start.

        Example: versions("workflows", "review") == [] after the remove; graphs/review has its 1 version.
        """
        self.check_on("files")

    @mark.req("REQ-SLY-040")
    def test_the_postgres_backend_removes_every_version(self):
        """TC-SLY-042 (PostgreSQL 16): the same on a throw-away database; green from the start.

        Example: ids("workflows") without review after the remove.
        """
        self.check_on("postgres")


if __name__ == "__main__":
    unittest.main()
