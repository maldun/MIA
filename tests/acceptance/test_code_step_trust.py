"""
Acceptance tests of the step trust of the core (G-V4.GRAPHAPI.CODE, batch 2: the services and the moves): TC-CODE-001, 002, 003, 004, 014 and 019
(REQ-CODE-001 to 004, 014, 019) against the core's Toolbox (IF-203 v6, A-262) over a WorkflowLibrary on a files store, and the store moves of
graph_store_transfer on files and, where podman runs, on PostgreSQL. No model server. Red until the core has the Toolbox methods of A-262 and the
table `step_trust` of A-263 in its record tables.
Run with: python tests/acceptance/test_code_step_trust.py
"""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                              # noqa: E402
from graph_model_fakes import data_node, make_edge, make_graph, transform_node   # noqa: E402
from test_code_step_run import code_graph, OWNER, CODE_TOOL           # noqa: E402

SECOND = "ben"
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"      # as the core stamps its records (library.TIME_FORMAT)


class _Events:
    def record(self, event):
        return None


def build(folder):
    from mia_agent import Storage
    from storage_files import FileBackend
    from toolbox import Toolbox
    from workflow_library import WorkflowLibrary
    backend = FileBackend(folder)
    storage = Storage(backend)
    library = WorkflowLibrary(storage, is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})
    return backend, library, Toolbox(library, lambda account: account == OWNER, _Events())


def with_part(graph, step_id, **changes):
    """a copy of the graph with fields of the data of one node changed (`value` for a data step)"""
    out = json.loads(json.dumps(graph))
    for node in out["nodes"]:
        if node["id"] == step_id:
            node["data"].update(changes)
    return out


def with_settings(graph, value):
    """the graph with a data step SET holding `value`, joined to C1 by a connection of role settings (its settings)"""
    out = json.loads(json.dumps(graph))
    out["nodes"].append(data_node("SET", value=value))
    out["edges"].append({"id": "SET>C1#settings", "from": "SET", "to": "C1", "data": {"role": "settings"}})
    return out


def with_settings(graph, value):
    """the graph with a data step SET holding `value`, joined to C1 by a connection of role settings (its settings)"""
    out = json.loads(json.dumps(graph))
    out["nodes"].append(data_node("SET", value=value))
    out["edges"].append({"id": "SET>C1#settings", "from": "SET", "to": "C1", "data": {"role": "settings"}})
    return out


class StepTrust(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="code-trust-")
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.backend, self.library, self.toolbox = build(self.folder)
        self.graph = with_settings(code_graph(), "return 1")

    @mark.req("REQ-CODE-001")
    def test_the_owner_trusts_a_step_and_the_record_names_fingerprint_account_and_time(self):
        """TC-CODE-001: the record of the trusted step holds its fingerprint, the owner's account and a time not before the call; trusting twice gives a new version; a step the graph lacks is refused.

        Example: anna trusts C1 -> step_trust("g1", "C1") = {fingerprint: toolbox.fingerprint(g1, "C1"), by: "anna", time >= the time of the call}; trusting again: 2 versions.
        """
        # Given: the graph g1 with the code step C1 and an owner
        before = time.strftime(TIME_FORMAT, time.gmtime())
        # When: the owner trusts C1, and once more
        self.toolbox.trust_step(self.graph, "C1", OWNER)
        record = self.toolbox.step_trust("g1", "C1")
        self.toolbox.trust_step(self.graph, "C1", OWNER)
        # Then: the record holds the fingerprint of C1, the account and a time at or after the call
        self.assertEqual((record["fingerprint"], record["by"]), (self.toolbox.fingerprint(self.graph, "C1"), OWNER))
        self.assertGreaterEqual(record["time"], before)
        # And: trusting again is a new version, not an error
        self.assertEqual(len(self.toolbox.step_trust_history("g1", "C1")), 2)
        # And: a step the graph does not have is refused and nothing is written for it
        with self.assertRaises(Exception) as caught:
            self.toolbox.trust_step(self.graph, "no.such", OWNER)
        self.assertEqual(getattr(caught.exception, "code", None), "unknown_step")
        self.assertEqual(self.toolbox.step_trust_history("g1", "no.such"), [])

    @mark.req("REQ-CODE-002")
    def test_a_second_account_cannot_trust_and_nothing_is_written(self):
        """TC-CODE-002 (service side; the route and the page action are in TC-IF-104-039 and TC-CODE-018): a second account trusting or taking trust back is refused with owner_only.

        Example: ben trusts C1 -> error owner_only; the history of C1 stays empty.
        """
        # Given: the graph and a second account
        # When: the second account trusts C1
        with self.assertRaises(Exception) as caught:
            self.toolbox.trust_step(self.graph, "C1", SECOND)
        # Then: the refusal says that only the owner trusts, and no record exists
        self.assertEqual(getattr(caught.exception, "code", None), "owner_only")
        self.assertEqual(self.toolbox.step_trust_history("g1", "C1"), [])
        # And: after the owner trusted, the second account taking trust back is refused and the record stays
        self.toolbox.trust_step(self.graph, "C1", OWNER)
        with self.assertRaises(Exception) as again:
            self.toolbox.untrust_step(self.graph, "C1", SECOND)
        self.assertEqual(getattr(again.exception, "code", None), "owner_only")
        self.assertIsNotNone(self.toolbox.step_trust("g1", "C1"))

    @mark.req("REQ-CODE-003")
    def test_the_fingerprint_is_the_sha256_of_the_five_parts_and_nothing_else(self):
        """TC-CODE-003: description and reason text of the step and its place (kept apart from the graph) do not change it; code text, code tool ID, settings, an input name and an output name do; the value is the SHA-256 of the five parts in the order of the requirement.

        Example: the code text "return x * 3" instead of "return x * 2" gives another fingerprint; a changed description gives the same one.
        """
        # Given: a code step and its fingerprint
        base = self.toolbox.fingerprint(self.graph, "C1")
        # Then: it is 64 hex digits
        self.assertRegex(base, r"^[0-9a-f]{64}$")
        # When: description or reason text change
        for field in ({"description": "other"}, {"reason": "other reason"}):
            # Then: the fingerprint is the same
            self.assertEqual(self.toolbox.fingerprint(with_part(self.graph, "C1", **field), "C1"), base, field)
        # When: the code text, the tool ID, the settings, an input name or an output name change
        other_code = with_part(self.graph, "CODE", value="return x * 3")
        other_tool = with_part(self.graph, "C1", toolbox_id="code.other")
        other_settings = with_part(self.graph, "SET", value="return 2")
        other_input = json.loads(json.dumps(self.graph))
        other_input["edges"][0]["data"]["as"] = "y"
        other_output = json.loads(json.dumps(self.graph))
        other_output["edges"][1]["data"]["as"] = "z"
        changed = [other_code, other_tool, other_settings, other_input, other_output]
        prints = {self.toolbox.fingerprint(g, "C1") for g in changed} | {base}
        # Then: each gives a different fingerprint
        self.assertEqual(len(prints), 6)
        # And: empty code text and 64 KiB of code text are fingerprints too, and a different key order of the settings gives the same one
        for text in ("", "x" * 65536):
            self.assertRegex(self.toolbox.fingerprint(with_part(self.graph, "CODE", value=text), "C1"), r"^[0-9a-f]{64}$")
        one = with_part(self.graph, "SET", value={"a": 1, "b": 2})
        two = with_part(self.graph, "SET", value={"b": 2, "a": 1})
        self.assertEqual(self.toolbox.fingerprint(one, "C1"), self.toolbox.fingerprint(two, "C1"))

    @mark.req("REQ-CODE-004")
    def test_taking_trust_back_keeps_the_earlier_record_readable(self):
        """TC-CODE-004: after the owner takes trust back the step is untrusted, the earlier record is in the version list, and the new version names who and when; taking back a step never trusted is refused and writes nothing.

        Example: trust, untrust -> step_trust None; history [{fingerprint: F, by: anna}, {fingerprint: None, by: anna}].
        """
        # Given: C1 trusted by the owner
        self.toolbox.trust_step(self.graph, "C1", OWNER)
        first = self.toolbox.step_trust("g1", "C1")
        # When: the owner takes the trust back
        self.toolbox.untrust_step(self.graph, "C1", OWNER)
        # Then: C1 has no current trust, and the history keeps the first record and adds one with no fingerprint, the account and a time
        self.assertIsNone(self.toolbox.step_trust("g1", "C1"))
        history = self.toolbox.step_trust_history("g1", "C1")
        self.assertEqual(history[0], first)
        self.assertEqual((history[1]["fingerprint"], history[1]["by"]), (None, OWNER))
        self.assertTrue(history[1]["time"])
        # And: taking back a step that was never trusted is refused and writes nothing
        with self.assertRaises(Exception) as caught:
            self.toolbox.untrust_step(self.graph, "CODE", OWNER)
        self.assertIn(getattr(caught.exception, "code", None), ("not_trusted", "invalid"))
        self.assertEqual(self.toolbox.step_trust_history("g1", "CODE"), [])

    @mark.req("REQ-CODE-014")
    def test_the_mark_is_true_only_for_a_change_of_the_fingerprint_parts(self):
        """TC-CODE-014: changed_since_trusted is true after a change of code text, tool ID, settings, input name or output name; false after a change of description or reason text, after changing back, after trusting again, and for a non-code step.

        Example: trusted C1, code text changed -> true; changed back -> false.
        """
        # Given: C1 trusted
        self.toolbox.trust_step(self.graph, "C1", OWNER)
        mark_of = lambda graph, step="C1": self.toolbox.changed_since_trusted(graph, step)       # noqa: E731
        self.assertFalse(mark_of(self.graph))
        # When: each part of the fingerprint is changed alone
        edited = json.loads(json.dumps(self.graph))
        edited["edges"][0]["data"]["as"] = "y"
        outed = json.loads(json.dumps(self.graph))
        outed["edges"][1]["data"]["as"] = "z"
        for graph in (with_part(self.graph, "CODE", value="return x * 3"), with_part(self.graph, "C1", toolbox_id="code.other"),
                      with_part(self.graph, "SET", value="return 2"), edited, outed):
            # Then: the mark is true
            self.assertTrue(mark_of(graph))
        # When: description and reason text are changed
        for field in ({"description": "other"}, {"reason": "other"}):
            # Then: the mark is false
            self.assertFalse(mark_of(with_part(self.graph, "C1", **field)), field)
        # And: changed and changed back it is false; after trusting the changed text again it is false; a non-code step has none
        self.assertFalse(mark_of(with_part(with_part(self.graph, "CODE", value="return x * 3"), "CODE", value="return x * 2")))
        changed = with_part(self.graph, "CODE", value="return x * 3")
        self.toolbox.trust_step(changed, "C1", OWNER)
        self.assertFalse(mark_of(changed))
        self.assertFalse(mark_of(self.graph, "D1"))

    @mark.req("REQ-CODE-010")
    def test_a_fresh_toolbox_has_no_trusted_code_tool(self):
        """TC-CODE-010 (the list part): a fresh toolbox with the shipped code entry lists it as untrusted; the trust of the entry is the owner's alone.

        Example: seed_code_tool() -> look_up("code.python")["trust"] == "untrusted".
        """
        # Given: a fresh toolbox
        # When: the shipped code entry is seeded and looked up
        self.toolbox.seed_code_tool()
        # Then: one entry for Python code exists and it is untrusted
        self.assertEqual(self.toolbox.look_up(CODE_TOOL)["trust"], "untrusted")
        self.assertEqual([tid for tid in self.toolbox.offer() if tid.startswith("code.")], [CODE_TOOL])


def _databases():
    try:
        from core_stores import fresh_backend, stop_database
    except ImportError:
        return None, None
    return fresh_backend, stop_database


def tearDownModule():
    _, stop = _databases()
    if stop:
        stop()


class MovesOfStepTrust(unittest.TestCase):
    """TC-CODE-019: trust moves with the whole store, not with a single graph; files and PostgreSQL (TR-CODE-005)"""

    def prepare(self, kind):
        fresh_backend, _ = _databases()
        source = fresh_backend(kind, self)
        from mia_agent import Storage
        from toolbox import Toolbox
        from workflow_library import WorkflowLibrary
        from graph_model import GraphModel
        library = WorkflowLibrary(Storage(source), is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})
        toolbox = Toolbox(library, lambda account: account == OWNER, _Events())
        graph = code_graph()
        saved = GraphModel(Storage(source), author=OWNER).save_graph(graph)
        self.assertTrue(saved.saved, saved)
        toolbox.trust_step(graph, "C1", OWNER)
        return source, toolbox, graph, fresh_backend

    def trust_in(self, backend, graph):
        from mia_agent import Storage
        from toolbox import Toolbox
        from workflow_library import WorkflowLibrary
        library = WorkflowLibrary(Storage(backend), is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})
        return Toolbox(library, lambda account: account == OWNER, _Events()).step_trust("g1", "C1")

    def check(self, kind):
        import graph_store_transfer as transfer
        if _databases()[0] is None:
            self.skipTest("the store helpers are not available")
        # Given: a store with a trusted step in g1, a throw-away copy and an empty second store
        source, toolbox, graph, fresh_backend = self.prepare(kind)
        copy, other = fresh_backend(kind, self), fresh_backend(kind, self)
        # When: the whole store is moved to the copy, and g1 alone into the second store
        transfer.move_store(source, copy)
        transfer.move_graph(source, other, "g1")
        # Then: the step is trusted in the copy and untrusted in the second store
        self.assertEqual(self.trust_in(copy, graph)["fingerprint"], toolbox.fingerprint(graph, "C1"))
        self.assertIsNone(self.trust_in(other, graph))

    @mark.req("REQ-CODE-019")
    def test_the_step_trust_moves_with_the_store_on_files(self):
        """TC-CODE-019 (files): move_store keeps the trust, move_graph of one graph does not carry it.

        Example: trusted C1 in g1; after move_store the copy has it; after move_graph into an empty store it has none.
        """
        self.check("files")

    @mark.req("REQ-CODE-019")
    def test_the_step_trust_moves_with_the_store_on_postgres(self):
        """TC-CODE-019 (PostgreSQL): the same on a throw-away postgres:16; skipped visibly where podman or the image is missing (TR-CODE-005)."""
        self.check("postgres")

    @mark.req("REQ-CODE-019")
    def test_the_sync_carries_step_trust_and_the_library_export_does_not(self):
        """TC-CODE-019 (A-423, F-10): sync_store brings the owner's trust and a later take-back to the copy; an export of the library, which goes to others, has none.

        Example: trusted C1 -> sync -> trusted in the copy, nothing left to sync; taken back -> sync -> not trusted there; export_library -> not trusted.
        """
        import graph_store_transfer as transfer
        import storage_copy
        from mia_agent import Storage
        if _databases()[0] is None:
            self.skipTest("the store helpers are not available")
        # Given: a live store with a trusted step, an empty copy and a folder for the export
        source, toolbox, graph, fresh_backend = self.prepare("files")
        copy, exported = fresh_backend("files", self), fresh_backend("files", self)
        # When: the live store is synced and its library exported
        transfer.sync_store(source, copy)
        storage_copy.export_library(Storage(source), exported.root)
        # Then: the copy has the trust and is current; the export has the graph without the trust
        self.assertEqual((self.trust_in(copy, graph) or {}).get("fingerprint"), toolbox.fingerprint(graph, "C1"))
        self.assertEqual(transfer.lag(source, copy), {})
        self.assertEqual(list(exported.ids("graphs")), ["g1"])
        self.assertIsNone(self.trust_in(exported, graph))
        # When: the owner takes the trust back and the store is synced again
        toolbox.untrust_step(graph, "C1", OWNER)
        transfer.sync_store(source, copy)
        # Then: the step is not trusted in the copy either
        self.assertIsNone(self.trust_in(copy, graph))


if __name__ == "__main__":
    unittest.main()
