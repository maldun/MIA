"""The record tables (N-3.3 T-01, T-02): TC-RTB-001 to TC-RTB-006 and the foreign-table error of IF-302. Run with: python tests/test_record_tables.py"""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))

from markers import mark                         # noqa: E402
from record_tables import definitions, validate  # noqa: E402

CATEGORIES = ("answer_quality", "reactions", "character_behaviour", "service")
RUN = {"workflow": "lookup", "workflow_version": 1, "model_pin": "MP-light", "benchmark_version": "B1"}


class Definitions(unittest.TestCase):
    @mark.req("REQ-RTB-001", "REQ-RTB-006", "IF-302")
    def test_all_tables_versioned_and_deletable_exactly_where_planned(self):
        """TC-RTB-001, TC-RTB-006."""
        tables = definitions()
        self.assertEqual(set(tables), {"history", "memory", "votes", "tasks", "memos", "accounts", "presets", "gestures", "runs", "source_trust", "cases", "behaviours", "workflow_meta", "reports", "skill_runs", "transform_meta", "transforms", "current_versions", "snapshots", "arrangements", "graph_changes", "step_trust"})      # IF-302 v15 (A-172) adds arrangements and graph_changes, v17 (A-263) step_trust
        self.assertTrue(all(t["versioned"] for t in tables.values()))
        self.assertEqual({k for k, t in tables.items() if t["deletable"]}, {"history", "memory", "tasks", "memos", "skill_runs"})
        self.assertEqual(tables["source_trust"], {"versioned": True, "deletable": False})

    @mark.req("REQ-RTB-001")
    def test_the_definitions_are_a_copy(self):
        definitions()["votes"]["deletable"] = True
        self.assertFalse(definitions()["votes"]["deletable"])

    @mark.req("IF-302")
    def test_a_table_that_is_not_a_record_table_is_a_value_error(self):
        """IF-302: the caller asks IF-301 instead."""
        for table in ("workflows", "context_graphs", "nope", None):
            with self.subTest(table=table), self.assertRaises(ValueError):
                validate(table, {})


class Validation(unittest.TestCase):
    @mark.req("REQ-RTB-002")
    def test_a_run_result_names_its_versions(self):
        """TC-RTB-002: complete is valid; each of the four fields missing gives schema with its name."""
        self.assertIsNone(validate("runs", RUN))
        for field in RUN:
            with self.subTest(field=field):
                broken = {k: v for k, v in RUN.items() if k != field}
                self.assertEqual(validate("runs", broken), {"rule": "schema", "detail": field})

    @mark.req("REQ-RTB-003")
    def test_votes_have_four_categories_and_a_value_of_one_or_minus_one(self):
        """TC-RTB-003."""
        vote = {"user": "anna", "subject": "m1", "category": "answer_quality", "value": 1}
        for category in CATEGORIES:
            for value in (1, -1):
                self.assertIsNone(validate("votes", dict(vote, category=category, value=value)), (category, value))
        self.assertEqual(validate("votes", dict(vote, category="mood"))["rule"], "category")
        self.assertEqual(validate("votes", dict(vote, value=5))["rule"], "schema")
        self.assertEqual(validate("votes", {k: v for k, v in vote.items() if k != "subject"}), {"rule": "schema", "detail": "subject"})

    @mark.req("REQ-RTB-003")
    def test_a_vote_lacking_any_required_field_names_it(self):
        """F4 (D-161): each of user, subject, category and value missing gives rule schema with that field, as TC-RTB-002 does for runs.

        Example: a vote without user gives {"rule": "schema", "detail": "user"}.
        """
        # Given a complete vote
        vote = {"user": "anna", "subject": "m1", "category": "service", "value": -1}
        self.assertIsNone(validate("votes", vote))
        for field in vote:
            with self.subTest(field=field):
                # When one required field is missing, Then it is named
                self.assertEqual(validate("votes", {k: v for k, v in vote.items() if k != field}), {"rule": "schema", "detail": field})

    @mark.req("REQ-RTB-003")
    def test_a_vote_of_zero_is_refused(self):
        """F4 (D-161): a vote is a plus or a minus; 0 is neither.

        Example: {"value": 0} gives {"rule": "schema", "detail": "value"}.
        """
        # Given a vote with value 0, When it is validated, Then the rule is schema, detail value
        vote = {"user": "anna", "subject": "m1", "category": "reactions", "value": 0}
        self.assertEqual(validate("votes", vote), {"rule": "schema", "detail": "value"})

    @mark.req("REQ-RTB-003")
    def test_a_vote_with_a_boolean_value_is_refused(self):
        """True == 1 in Python; a vote is a number, so a flag is a schema error."""
        vote = {"user": "anna", "subject": "m1", "category": "service", "value": True}
        self.assertEqual(validate("votes", vote)["rule"], "schema")

    @mark.req("REQ-RTB-003", "IF-302")
    def test_a_vote_value_is_the_integer_one_or_minus_one(self):
        """F3, F5 (D-161): a float or a boolean equal to 1 or -1 is no vote value, so a JSON 1.0 is not stored as a float.

        Example: {"value": 1.0} gives {"rule": "schema", "detail": "value"}.
        """
        # Given a complete vote
        vote = {"user": "anna", "subject": "m1", "category": "service", "value": 1}
        for value in (1.0, -1.0, True, False):
            with self.subTest(value=value):
                # When its value is a float or a boolean
                result = validate("votes", dict(vote, value=value))
                # Then it is refused with rule schema
                self.assertEqual(result, {"rule": "schema", "detail": "value"})

    @mark.req("REQ-RTB-004")
    def test_a_memory_record_needs_text_and_source(self):
        """TC-RTB-004: without source the rule is schema, detail source."""
        self.assertIsNone(validate("memory", {"text": "likes tea", "source": "chat"}))
        self.assertEqual(validate("memory", {"text": "likes tea"}), {"rule": "schema", "detail": "source"})

    @mark.req("REQ-RTB-005")
    def test_tasks_and_memos_keep_any_text_unchanged(self):
        """TC-RTB-005: newlines, tabs, quotes, non-ASCII and 20,000 characters are valid and the document is not changed."""
        for table in ("tasks", "memos"):
            for text in ("a\nb\tc", 'say "hi" \'there\'', "Zoë – ✓ 日本語", "x" * 20000):
                with self.subTest(table=table, size=len(text)):
                    doc = {"text": text}
                    before = copy.deepcopy(doc)
                    self.assertIsNone(validate(table, doc))
                    self.assertEqual(doc, before)
            self.assertEqual(validate(table, {"note": "no text"}), {"rule": "schema", "detail": "text"})

    @mark.req("REQ-RTB-002")
    def test_a_document_that_is_not_a_mapping_is_a_schema_error(self):
        for table in ("runs", "votes", "memory", "tasks"):
            for bad in (None, [], "text"):
                with self.subTest(table=table, bad=bad):
                    self.assertEqual(validate(table, bad)["rule"], "schema")

    @mark.req("REQ-RTB-001", "IF-302")
    def test_a_document_that_is_not_a_mapping_is_a_schema_error_in_every_table(self):
        """F5 (D-161): also the tables without a required field refuse a document that is not a mapping.

        Example: validate("history", []) gives rule schema.
        """
        for table in definitions():
            for bad in (None, [], "text", 1):
                with self.subTest(table=table, bad=bad):
                    # Given a document that is not a mapping, When it is validated, Then the rule is schema
                    self.assertEqual(validate(table, bad)["rule"], "schema")

    @mark.req("REQ-RTB-001")
    def test_tables_without_required_fields_accept_any_mapping(self):
        """history, accounts, presets, gestures and source_trust have no required field here: their shape belongs to the code that writes them."""
        for table in ("history", "accounts", "presets", "gestures", "source_trust"):
            self.assertIsNone(validate(table, {"anything": 1}))

    @mark.req("REQ-WFM-038", "IF-302")
    def test_reports_keep_a_finished_report_as_a_record(self):                    # IF-302 v4, REQ-WFM-038
        self.assertEqual(definitions()["reports"], {"versioned": True, "deletable": False})
        doc = {"task": "review", "skill": "review", "skill_version": "1", "question": "q", "account": "anna", "model_pin": "m", "report": {"works": []}}
        self.assertIsNone(validate("reports", doc))
        for missing in ("task", "skill", "skill_version", "question", "account", "model_pin", "report"):
            self.assertEqual(validate("reports", {k: v for k, v in doc.items() if k != missing}), {"rule": "schema", "detail": missing})

    @mark.req("REQ-WFM-002", "REQ-WFM-006", "IF-302")
    def test_workflow_meta_keeps_the_lifecycle_of_a_workflow(self):
        """IF-302 v3 (A-15): status is draft, tested, trusted or retired and required; specification and benchmark are free; every version is kept."""
        self.assertEqual(definitions()["workflow_meta"], {"versioned": True, "deletable": False})
        self.assertIsNone(validate("workflow_meta", {"status": "draft"}))
        self.assertIsNone(validate("workflow_meta", {"status": "tested", "specification": {"inputs": "question"}, "benchmark": {"suite": "verdicts"}}))
        self.assertEqual(validate("workflow_meta", {"specification": {}}), {"rule": "schema", "detail": "status"})
        self.assertEqual(validate("workflow_meta", {"status": "wild"}), {"rule": "schema", "detail": "status"})

    @mark.req("REQ-CHA-011", "IF-302")
    def test_a_memory_record_may_carry_kind_status_subject_and_updated_and_an_old_one_stays_valid(self):
        """IF-302 v2 (A-10): kind is fact, preference or commitment and status is active or replaced, when present; a record of v1 (text and source only) is still valid."""
        old = {"text": "likes tea", "source": "chat"}
        self.assertIsNone(validate("memory", old))
        full = dict(old, kind="preference", status="active", subject="anna", updated="2026-10-27T10:00:00Z")
        self.assertIsNone(validate("memory", full))
        for kind in ("fact", "preference", "commitment"):
            self.assertIsNone(validate("memory", dict(old, kind=kind)))
        for status in ("active", "replaced"):
            self.assertIsNone(validate("memory", dict(old, status=status)))
        self.assertEqual(validate("memory", dict(old, kind="opinion")), {"rule": "schema", "detail": "kind"})
        self.assertEqual(validate("memory", dict(old, status="deleted")), {"rule": "schema", "detail": "status"})
        self.assertEqual(validate("memory", dict(old, status="fact")), {"rule": "schema", "detail": "status"})          # F4: a kind is no status
        self.assertEqual(validate("memory", dict(old, kind=None)), {"rule": "schema", "detail": "kind"})
        self.assertEqual(validate("memory", {"text": "x", "kind": "fact"}), {"rule": "schema", "detail": "source"})      # the source stays required, and is checked first
        self.assertIsNone(validate("tasks", {"text": "x", "kind": "anything"}))                                           # only memory has these fields


    @mark.req("REQ-WFM-064", "IF-302")
    def test_the_pointer_record_needs_an_integer_version_and_keeps_every_other_field(self):
        """IF-302 v13 (A-121): `current_versions` is versioned and not deletable; extra fields are never refused."""
        self.assertEqual(definitions()["current_versions"], {"versioned": True, "deletable": False})
        self.assertIsNone(validate("current_versions", {"version": 2, "reason": "save", "format": 1, "later": [1]}))
        for bad in (0, -1, True, 1.0, "2", None):
            self.assertEqual(validate("current_versions", {"version": bad}), {"rule": "schema", "detail": "version"}, bad)
        self.assertEqual(validate("current_versions", {"reason": "save"}), {"rule": "schema", "detail": "version"})

if __name__ == "__main__":
    unittest.main()
