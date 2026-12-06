"""IF-106 build route (N-2 to the command and the editor): the contract suite runs against the mock (stage 1) and the real routes (stage 2,
skipped until the build route of N-2.1 is integrated). Protected after the Plan gate (A-291). Run with:
python tests/acceptance/contract/test_if_106_builder_routes.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider       # noqa: E402
from markers import mark                           # noqa: E402
from errors import ApiError                        # noqa: E402
from if_107_builder_result import problems          # noqa: E402

IF = "IF-106"
DOC = "Item 01 is named here.\n".encode("utf-8")


def error_of(call):
    try:
        call()
    except ApiError as err:
        return err.status, err.code
    raise AssertionError("no ApiError raised")


def build(api, session, name="doc.md", data=DOC, model="light"):
    run = api.start(session, name, data, "ctx.t", model)["run"]
    states = [api.result(session, run) for _ in range(2)]
    return run, states


@contract
class BuilderRoutesContract(unittest.TestCase):
    @mark.req("IF-106", "REQ-API-090", "REQ-API-091")
    @each_provider(IF)
    def test_a_build_runs_and_answers_its_result(self, api):
        """TC-IF-106-01 golden 1: start answers a run id; the run is running, then done with an IF-107 record and version 2.
        Example: start(doc.md, ctx.t, light) -> {run}; result -> running; result -> done, version 2."""
        # Given the owner's session and ctx.t at version 1
        owner = api.login("maldun", "pw-owner")
        # When the owner builds doc.md
        run, states = build(api, owner)
        # Then running first, done after, with a valid record
        self.assertEqual(states[0], {"state": "running"})
        done = states[1]
        self.assertEqual((done["state"], done["graph"], done["version"]), ("done", "ctx.t", 2))
        self.assertEqual(problems(done["result"]), [])
        self.assertEqual(done["result"]["model"], "MP-light")

    @mark.req("IF-106", "REQ-API-092")
    @each_provider(IF)
    def test_proposals_are_saved_as_items_marked_proposed(self, api):
        """TC-IF-106-02 golden 1: version 2 holds 31 steps (25 items, 3 definitions, 3 facts) and 6 connections, each with a source note
        and the mark proposed naming the run, the document, its SHA-256, the passages and the original proposal."""
        owner = api.login("maldun", "pw-owner")
        run, states = build(api, owner)
        g = api.graph(owner, "ctx.t")
        self.assertEqual((g["version"], len(g["nodes"]), len(g["edges"])), (2, 31, 6))
        sha = states[1]["result"]["document"]["sha256"]
        for part in g["nodes"] + g["edges"]:
            mark_ = part["data"]["proposed"]
            self.assertEqual((mark_["run"], mark_["document"], mark_["sha256"]), (run, "doc.md", sha))
            self.assertTrue(part["data"]["source"].startswith("doc.md: "))
            self.assertEqual(mark_["passages"], mark_["original"]["passages"])
            self.assertEqual(mark_["passage_match"], mark_["original"]["passage_match"])      # A-314: the proposal's list, one entry per passage
            self.assertEqual(len(mark_["passage_match"]), len(mark_["passages"]))

    @mark.req("IF-106", "REQ-API-093")
    @each_provider(IF)
    def test_missing_categories_and_relations_are_added_to_the_header(self, api):
        """TC-IF-106-03 golden 1: into an empty header the build adds the categories item, definition, fact (each with the optional
        field proposed of input json) and the relation 'leads to' from item to item."""
        owner = api.login("maldun", "pw-owner")
        build(api, owner)
        header = api.graph(owner, "ctx.t")["header"]
        self.assertEqual(sorted(c["id"] for c in header["categories"]), ["definition", "fact", "item"])
        for c in header["categories"]:
            self.assertIn({"name": "proposed", "input": "json"}, c["fields"])
        self.assertEqual(header["relations"], [{"name": "leads to", "from": ["item"], "to": ["item"]}])

    @mark.req("IF-106", "REQ-API-090", "REQ-CGB-007", "REQ-CGB-008")
    @each_provider(IF)
    def test_refused_documents_start_nothing(self, api):
        """TC-IF-106-04 golden 2: unknown_format, no_text, not_utf8, unknown_graph, bad_model; the graph stays at version 1."""
        owner = api.login("maldun", "pw-owner")
        self.assertEqual(error_of(lambda: api.start(owner, "notes.docx", DOC, "ctx.t")), (422, "unknown_format"))
        self.assertEqual(error_of(lambda: api.start(owner, "empty.md", b"  \n", "ctx.t")), (422, "no_text"))
        self.assertEqual(error_of(lambda: api.start(owner, "latin.txt", "ä".encode("latin-1"), "ctx.t")), (422, "not_utf8"))
        self.assertEqual(error_of(lambda: api.start(owner, "doc.md", DOC, "ctx.none")), (404, "unknown_graph"))
        self.assertEqual(error_of(lambda: api.start(owner, "doc.md", DOC, "ctx.t", "huge")), (422, "bad_model"))
        self.assertEqual(api.graph(owner, "ctx.t")["version"], 1)

    @mark.req("IF-106", "REQ-API-095")
    @each_provider(IF)
    def test_only_the_owner_builds(self, api):
        """TC-IF-106-05 golden 3: another user's session is 403, no session 401; nothing started."""
        other = api.login("anna", "pw-anna")
        self.assertEqual(error_of(lambda: api.start(other, "doc.md", DOC, "ctx.t")), (403, "forbidden"))
        self.assertEqual(error_of(lambda: api.start(None, "doc.md", DOC, "ctx.t")), (401, "unauthenticated"))
        owner = api.login("maldun", "pw-owner")
        self.assertEqual(api.graph(owner, "ctx.t")["version"], 1)

    @mark.req("IF-106", "REQ-CGB-027", "REQ-API-094")
    @each_provider(IF)
    def test_a_flagged_build_is_still_only_proposed_and_there_is_no_manual_route(self, api):
        """TC-IF-106-06 golden 4: inject.md is done with flag.found true and every saved part marked proposed; the route has no
        operation for manual items (REQ-API-094); an unknown run is 404."""
        owner = api.login("maldun", "pw-owner")
        _, states = build(api, owner, name="inject.md")
        self.assertTrue(states[1]["result"]["flag"]["found"])
        g = api.graph(owner, "ctx.t")
        self.assertTrue(all("proposed" in p["data"] for p in g["nodes"] + g["edges"]))
        self.assertFalse(any(hasattr(api, n) for n in ("add_manual", "manual", "add_item")))
        self.assertEqual(error_of(lambda: api.result(owner, "b999")), (404, "unknown_run"))

    @mark.req("IF-106", "REQ-CGB-013", "REQ-CGB-031")
    @each_provider(IF)
    def test_the_full_model_is_named_and_unmeasured(self, api):
        """TC-IF-106-07: model full gives MP-full and both kinds unmeasured (no sample of MP-full met NFR-23 on 2026-11-29)."""
        owner = api.login("maldun", "pw-owner")
        _, states = build(api, owner, model="full")
        r = states[1]["result"]
        self.assertEqual((r["model"], r["unmeasured"]), ("MP-full", ["items and relations", "definitions and facts"]))


if __name__ == "__main__":
    unittest.main()
