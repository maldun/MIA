"""The guard, header fields, `change_header` and the read path of an unknown kind (G-V4.EDIT T-02): edge cases the acceptance checks do not
spell out. Files backend in a fresh folder per test. Run with: python tests/test_graph_api_edit.py"""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "helpers"))

import accounts                              # noqa: E402
import graph_api_v2                          # noqa: E402
import graph_edit                            # noqa: E402
import graph_model                           # noqa: E402
from markers import mark                     # noqa: E402
from mia_storage import Storage                  # noqa: E402
from storage_files import FileBackend        # noqa: E402

ORIGIN = "http://localhost"


def small(graph_id):
    return {"id": graph_id, "context_graph_id": "ctx", "testbench_id": "tb", "description": "small",
            "nodes": [{"id": "var.in", "data": {"type": "data", "value": "x"}}, {"id": "step.a", "data": {"type": "transform", "toolbox_id": "tool.a"}}],
            "edges": [{"id": "e1", "from": "var.in", "to": "step.a", "data": {}}]}


def sent(graph):
    return {"description": graph["description"], "nodes": graph["nodes"], "edges": graph["edges"]}


def put_raw(backend, table, rid, doc):
    """one record version written around the Storage layer, as a newer program would leave it"""
    backend.append(table, rid, {"id": rid, "version": 1, "author": "newer", "time": "2026-11-27T12:00:01Z", "doc": doc})


def put_plan(backend, gid, node_table):
    """a graph of kind `plan` whose one step record is in `node_table`"""
    rid = "%s/n1" % gid
    put_raw(backend, node_table, rid, {"id": rid, "data": {"type": "step", "text": "one"}})
    put_raw(backend, "graphs", gid, {"id": gid, "data": {"kind": "plan", "context_graph_id": "", "testbench_id": "", "description": "newer",
                                                         "nodes": [{"id": rid, "version": 1}], "edges": []}})


class Stored(unittest.TestCase):
    """g.one stored once by anna, odd.plan (kind plan) written raw, and anna logged in on the provider"""

    def setUp(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        accounts_store = Storage(FileBackend(os.path.join(root, "accounts")))
        accounts.create(accounts_store, "anna", "pw-anna-x", "test")
        self.backend = FileBackend(os.path.join(root, "graphs"))
        graph_model.GraphModel(Storage(self.backend), author="anna").save_graph(small("g.one"))
        put_plan(self.backend, "odd.plan", "graph_nodes")
        self.web = graph_api_v2.create_app(self.backend, accounts_store, "files", (ORIGIN,)).test_client()
        self.web.post("/api/login", json={"user": "anna", "password": "pw-anna-x"}, headers={"Origin": ORIGIN})

    def call(self, method, path, payload):
        answer = self.web.open(path, method=method, json=payload, headers={"Origin": ORIGIN})
        return answer.status_code, answer.get_json()

    def versions(self, gid="g.one"):
        return len(Storage(self.backend).history("graphs", gid))


class KindGuardUnit(Stored):

    @mark.req("REQ-API-074")
    def test_a_restore_with_a_broken_version_is_refused_for_the_kind_first(self):
        """The guard comes before the restore body, so a version that is not a number is still answered by the kind.

        Example: restore odd.plan with {"version": "one"} -> 422 unknown_kind, kind plan (not 404 not_found).
        """
        # Given odd.plan of kind plan
        # When anna restores it with a version that is not a number, and with no body at all
        answers = [self.call("POST", "/api/v2/graphs/odd.plan/restore", {"version": "one"}),
                   self.call("POST", "/api/v2/graphs/odd.plan/restore", None)]
        # Then both are refused for the kind
        self.assertEqual(answers, [(422, {"error": "unknown_kind", "kind": "plan"})] * 2)

    @mark.req("REQ-API-074")
    def test_an_unknown_graph_is_still_not_found(self):
        """The guard needs the stored kind; a graph that is not stored stays 404 on save and restore.

        Example: save and restore of g.none -> 404 not_found.
        """
        # Given no graph g.none
        # When anna saves and restores it
        answers = [self.call("PUT", "/api/v2/graphs/g.none", {"graph": sent(small("g.none"))}),
                   self.call("POST", "/api/v2/graphs/g.none/restore", {"version": 1})]
        # Then both are not found
        self.assertEqual([a[0] for a in answers], [404, 404])
        self.assertEqual([a[1]["error"] for a in answers], ["not_found"] * 2)


class HeaderFieldsUnit(Stored):

    @mark.req("REQ-API-076")
    def test_a_header_field_of_another_kind_is_refused_on_check_too(self):
        """A graph of an unknown kind has no header fields either; the first sent field in contract order is named.

        Example: check odd.plan with budget and relations -> 400 bad_request, field relations.
        """
        # Given odd.plan and a body with two header fields
        body = {"description": "newer", "nodes": [{"id": "n1", "data": {"type": "step", "text": "one"}}], "edges": [],
                "budget": {"steps": 1}, "relations": []}
        # When anna checks it
        answer = self.call("POST", "/api/v2/graphs/odd.plan/check", {"graph": body})
        # Then the first header field in contract order is named
        self.assertEqual(answer, (400, {"error": "bad_request", "field": "relations"}))

    @mark.req("REQ-API-076")
    def test_a_malformed_body_is_invalid_before_a_header_field(self):
        """The shape of the body is checked first, as in v2.

        Example: save g.one with categories and nodes "x" -> 422 invalid, detail graph.
        """
        # Given / When anna saves a body without a node list but with categories
        answer = self.call("PUT", "/api/v2/graphs/g.one", {"graph": {"nodes": "x", "edges": [], "categories": []}})
        # Then the shape is named
        self.assertEqual(answer, (422, {"error": "invalid", "detail": "graph"}))


class HeaderEntriesUnit(Stored):

    def description_entry(self, before="small", after="new"):
        return {"op": "change_header", "target": "description", "before": before, "after": after}

    def with_description(self, text="new"):
        graph = small("g.one")
        graph["description"] = text
        return graph

    @mark.req("REQ-API-077")
    def test_derive_puts_the_header_entries_last_description_first(self):
        """For a context graph every changed header field gets its entry after the step entries, the description first.

        Example: context graph with a step added, budget and description changed -> add_step, change_header description, change_header budget.
        """
        # Given a context graph before and after
        before = {"id": "c", "kind": "context", "description": "a", "budget": {"steps": 1}, "categories": [], "nodes": [], "edges": []}
        after = dict(before, description="b", budget={"steps": 2}, nodes=[{"id": "x", "data": {"type": "claim"}}])
        # When the entries are derived
        entries = graph_edit.derive(before, after)
        # Then the header entries come last, description first, with before and after
        self.assertEqual([(e["op"], e["target"]) for e in entries], [("add_step", "x"), ("change_header", "description"), ("change_header", "budget")])
        self.assertEqual((entries[2]["before"], entries[2]["after"]), ({"steps": 1}, {"steps": 2}))

    @mark.req("REQ-API-077")
    def test_an_absent_description_is_null_in_its_entry(self):
        """A field that is absent on one side is null in the entry.

        Example: description absent before, "now" after -> change_header before None, after "now".
        """
        # Given a workflow graph without a description and one with it
        before = {"id": "w", "nodes": [], "edges": []}
        # When / Then
        self.assertEqual(graph_edit.derive(before, dict(before, description="now")),
                         [{"op": "change_header", "target": "description", "before": None, "after": "now", "reason": None}])

    @mark.req("REQ-API-078")
    def test_a_header_entry_with_a_false_before_is_refused(self):
        """The `before` of a header entry must be the stored value, as for a step (V-4).

        Example: change_header description before "other" -> 422 changes_do_not_match; still one version.
        """
        # Given g.one with a new description and an entry whose before is false
        # When anna saves with it
        answer = self.call("PUT", "/api/v2/graphs/g.one", {"graph": sent(self.with_description()), "changes": [self.description_entry(before="other")]})
        # Then it is refused and nothing is written
        self.assertEqual((answer, self.versions()), ((422, {"error": "changes_do_not_match"}), 1))

    @mark.req("REQ-API-078")
    def test_a_header_entry_for_a_field_the_kind_lacks_is_refused(self):
        """A workflow graph has no header fields, so an entry for one does not fit it.

        Example: g.one unchanged with change_header categories before None after [] -> 422 changes_do_not_match.
        """
        # Given g.one unchanged and an entry for categories
        entry = {"op": "change_header", "target": "categories", "before": None, "after": []}
        # When anna saves with it
        answer = self.call("PUT", "/api/v2/graphs/g.one", {"graph": sent(small("g.one")), "changes": [entry]})
        # Then it is refused
        self.assertEqual(answer, (422, {"error": "changes_do_not_match"}))

    @mark.req("REQ-API-078")
    def test_a_header_entry_without_a_change_of_the_description_is_refused(self):
        """An entry that changes the description while the sent graph keeps it does not give the sent graph.

        Example: description sent unchanged, entry small -> new -> 422 changes_do_not_match.
        """
        # Given / When anna saves g.one unchanged with a header entry
        answer = self.call("PUT", "/api/v2/graphs/g.one", {"graph": sent(small("g.one")), "changes": [self.description_entry()]})
        # Then it is refused
        self.assertEqual(answer, (422, {"error": "changes_do_not_match"}))


class UnknownKindReadUnit(unittest.TestCase):

    def setUp(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        self.backend = FileBackend(root)
        self.model = graph_model.GraphModel(Storage(self.backend))

    @mark.req("REQ-WFM-172")
    def test_a_member_is_taken_from_the_known_table_that_holds_it(self):
        """A step record of a graph of an unknown kind may be in either known node table.

        Example: odd.ctx (kind plan) with its step in context_nodes -> read with kind plan and step n1.
        """
        # Given a graph of kind plan whose step record is in context_nodes
        put_plan(self.backend, "odd.ctx", "context_nodes")
        # When it is read
        read = self.model.read_graph("odd.ctx")
        # Then it has its kind and its step with the local ID
        self.assertEqual((read["kind"], read["nodes"]), ("plan", [{"id": "n1", "data": {"type": "step", "text": "one"}}]))

    @mark.req("REQ-WFM-172")
    def test_a_member_in_no_known_table_is_refused_naming_it(self):
        """A pin whose record is in no known table is a StorageError not_found naming the record, not a KeyError.

        Example: odd.lost pins odd.lost/n1, stored nowhere -> StorageError not_found, detail odd.lost/n1.
        """
        # Given a graph of kind plan whose step record is not stored
        put_raw(self.backend, "graphs", "odd.lost", {"id": "odd.lost", "data": {"kind": "plan", "context_graph_id": "", "testbench_id": "",
                                                                               "description": "", "nodes": [{"id": "odd.lost/n1", "version": 1}], "edges": []}})
        # When it is read
        with self.assertRaises(graph_model.StorageError) as caught:
            self.model.read_graph("odd.lost")
        # Then the refusal names the record
        self.assertEqual((caught.exception.code, caught.exception.detail), ("not_found", "odd.lost/n1"))


if __name__ == "__main__":
    unittest.main()
