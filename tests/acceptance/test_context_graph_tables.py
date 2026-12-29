"""
Acceptance tests of G-V4.CONTEXT, the graph tables of IF-301 v6 (A-225): TC-GTB-055 to TC-GTB-062 (REQ-GTB-061 to REQ-GTB-067, HR-008).

The record checks and the field language are pure (`check_record`, `fields_to_schema`, `category_schemas` of module `graph_tables`), so these checks
need no store. The header is that of `ctx.lookup` of prototype round 06 (TR-CONTEXT-002) or of golden 37; expected values are exact (TR-CONTEXT-001);
TC-GTB-062 runs on the golden steps, the 20 samples of CP26 and the 1,500 generated steps of TR-CONTEXT-003, whose counts were recorded before any
schema change (RECORDED_COUNTS).

Run with: python tests/acceptance/test_context_graph_tables.py
"""

import os
import sys
import unittest

import jsonschema

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))

from markers import mark                                                                       # noqa: E402
from graph_tables import category_schemas, check_record, fields_to_schema                      # noqa: E402
from context_graphs import (CP26_SAMPLES, GOLDEN_STEPS, V5_TYPE_SCHEMAS, WORKFLOW_FIELD_LISTS, answer_counts, answer_of,  # noqa: E402
                            generated_steps, golden37_header, lookup)

TOPIC = [{"name": "title", "input": "text", "required": True}]
CLAIM = [{"name": "text", "input": "text", "required": True}, {"name": "confidence", "input": "number", "above": 0}]   # golden 38

# TR-CONTEXT-003: the 1,500 generated steps counted by the answer of check_record with TYPE_SCHEMAS of IF-301 v5, recorded on 2026-11-28 at the
# merge 2d7e7503 before any schema change. Every schema_break detail that TYPE_SCHEMAS can give for these types is there at least once.
RECORDED_COUNTS = {
    "data": {"accepted": 257, "schema_break extra": 50, "schema_break parameters": 193},
    "master": {"accepted": 23, "schema_break extra": 39, "schema_break stop": 17, "schema_break stop.max_repetitions": 202,
               "schema_break stop.max_seconds": 70, "schema_break task": 24, "schema_break toolbox_id": 125},
    "transform": {"accepted": 181, "schema_break extra": 39, "schema_break toolbox_id": 280},
}


def lookup_header(**changes):
    """the header record of ctx.lookup (its header fields, no members), budget 2000 as the scenario says; a value None removes the key"""
    graph = lookup()
    data = {key: value for key, value in graph.items() if key not in ("id", "nodes", "edges")}
    data.update(nodes=[], edges=[], budget=2000)
    for key, value in changes.items():
        if value is None:
            data.pop(key, None)
        else:
            data[key] = value
    return {"id": graph["id"], "data": data}


def fits(schema, data):
    return jsonschema.Draft202012Validator(schema).is_valid(data)


class HeaderAndFieldLanguage(unittest.TestCase):
    """Groups HD and FL of G-V4.CONTEXT: the header of a context graph and the field language."""

    @mark.req("REQ-GTB-061")
    def test_a_well_formed_header_is_accepted(self):
        """TC-GTB-055: the header of ctx.lookup with its categories, relations and budget 2000 is accepted, and so is the same header without the three.

        Example: check_record("graphs", ctx.lookup's header) is None.
        """
        # Given: the header of ctx.lookup with its categories, relations and budget 2000, and the same without the three fields
        full = lookup_header()
        bare = lookup_header(categories=None, relations=None, budget=None)
        # When: the Graph tables check each header record
        # Then: nothing is refused, either time
        self.assertEqual((check_record("graphs", full), check_record("graphs", bare)), (None, None))

    @mark.req("REQ-GTB-062")
    def test_a_malformed_header_is_refused_naming_the_part(self):
        """TC-GTB-056: budget 0, budget true, a relation to a category the header lacks, a category without id and a field of input date are each schema_break naming the part.

        Example: ctx.lookup's header with "budget": 0 -> {"rule": "schema_break", "detail": "budget"}.
        """
        topic_with_date = [dict(c) for c in lookup()["categories"]]
        topic_with_date[2] = dict(topic_with_date[2], fields=[{"name": "title", "input": "date"}])
        without_id = [dict(c) for c in lookup()["categories"]] + [{"name": "nameless", "fields": []}]
        # ctx.lookup has the categories claim, source and topic, so the relation leads to `person` (a category of ctx.other only); its name
        # `mentions` is new, so the unknown category is the one cause (D-650: ctx.lookup's header in all five cases)
        to_unknown = [dict(r) for r in lookup()["relations"]] + [{"name": "mentions", "from": ["claim"], "to": ["person"]}]
        cases = [  # label, the header record, the part named
            ("budget 0", lookup_header(budget=0), "budget"),
            ("budget true", lookup_header(budget=True), "budget"),
            ("a relation to a category the header lacks", lookup_header(relations=to_unknown), "relations"),
            ("a category without id", lookup_header(categories=without_id), "categories"),
            ("a field of topic with the input date", lookup_header(categories=topic_with_date), "categories.topic"),
        ]
        for label, record, part in cases:
            with self.subTest(case=label):
                # Given: the header changed in one place; When: the Graph tables check it
                # Then: it is refused as schema_break naming the part
                self.assertEqual(check_record("graphs", record), {"rule": "schema_break", "detail": part})

    @mark.req("REQ-GTB-063")
    def test_the_schema_follows_from_the_field_list(self):
        """TC-GTB-057: per input kind the derived schema accepts and refuses the steps of TR-CONTEXT-001; a required stop.max_seconds above 0 makes stop required.

        Example: a required text field accepts "a" and refuses "", 5 and a missing field.
        """
        cases = [  # label, the field, the values accepted, the values refused (MISSING: the field left out)
            ("text required", {"name": "f", "input": "text", "required": True}, ["a"], ["", 5, MISSING]),
            ("json object", {"name": "f", "input": "json", "object": True}, [{}], [[]]),
            ("number whole above 0", {"name": "f", "input": "number", "whole": True, "above": 0}, [3], [0, 2.5, "3"]),
            ("choice with options", {"name": "f", "input": "choice", "options": ["a", "b"]}, ["a"], ["c"]),
            ("choice keeping unknown values", {"name": "f", "input": "choice", "options": ["a", "b"], "keep_unknown": True}, ["c"], []),
        ]
        for label, field, accepted, refused in cases:
            with self.subTest(case=label):
                # Given: a field list of one field; When: the schema is derived from it
                schema = fields_to_schema("k", [field])
                # Then: each value is accepted or refused as TR-CONTEXT-001's table says
                self.assertEqual([fits(schema, step_with(value)) for value in accepted + refused], [True] * len(accepted) + [False] * len(refused))
        # And: a required stop.max_seconds above 0 refuses {"stop": {}} and {"stop": {"max_seconds": 0}}, accepts {"stop": {"max_seconds": 1}}
        stop = fields_to_schema("k", [{"name": "stop.max_seconds", "input": "number", "above": 0, "required": True}])
        self.assertEqual([fits(stop, {"type": "k", "stop": s}) for s in ({}, {"max_seconds": 0}, {"max_seconds": 1})], [False, False, True])

    @mark.req("REQ-GTB-064")
    def test_at_least_one_of_a_group(self):
        """TC-GTB-058: the field list of master with the group max_repetitions or max_seconds refuses an empty stop and accepts either limit.

        Example: {"type": "master", "toolbox_id": "x", "stop": {}} is refused; with "max_repetitions": 3 it is accepted.
        """
        # Given: the field list of the loop-controlling step with its need_one_of group (IF-301 v6, the fixed list)
        _, fields, groups = WORKFLOW_FIELD_LISTS[2]
        schema = fields_to_schema("master", fields, groups, closed=True)
        # When: an empty stop, max_repetitions 3 and max_seconds 10 are checked
        steps = [{"type": "master", "toolbox_id": "x", "stop": stop} for stop in ({}, {"max_repetitions": 3}, {"max_seconds": 10})]
        # Then: the first is refused, the other two are accepted
        self.assertEqual([fits(schema, s) for s in steps], [False, True, True])

    @mark.req("REQ-GTB-065")
    def test_categories_are_open_and_the_fixed_list_stays_closed(self):
        """TC-GTB-059: a claim of golden 38 with an extra field note is accepted; a transform step with note is schema_break note, as before.

        Example: check_record("graph_nodes", {"id": "g/t1", "data": {"type": "transform", "toolbox_id": "x", "note": "y"}}) names note.
        """
        # Given: the category claim of golden 38, and a processing step
        claim = fields_to_schema("claim", CLAIM)
        # When: a claim with an extra field note and a processing step with an extra field note are checked
        # Then: the claim is accepted
        self.assertTrue(fits(claim, {"type": "claim", "text": "x", "note": "y"}))
        # And: the processing step is refused naming note (REQ-GTB-022 in force)
        self.assertEqual(check_record("graph_nodes", {"id": "g/t1", "data": {"type": "transform", "toolbox_id": "x", "note": "y"}}),
                         {"rule": "schema_break", "detail": "note"})

    @mark.req("REQ-GTB-066")
    def test_the_categories_of_a_header_as_schemas(self):
        """TC-GTB-060: the header of golden 37 gives {"topic": its schema}; a second category with an input date is left out and nothing raises.

        Example: category_schemas(golden 37) == {"topic": fields_to_schema("topic", [title text required])}.
        """
        # Given: the header of golden 37, and the same with a second category whose field has the unknown input kind date
        header = golden37_header()
        with_date = dict(header, categories=header["categories"] + [{"id": "event", "fields": [{"name": "when", "input": "date"}]}])
        expected = {"topic": fields_to_schema("topic", TOPIC)}
        # When: the schemas of the categories are asked
        # Then: both answers hold topic with its schema and nothing else
        self.assertEqual((category_schemas(header), category_schemas(with_date)), (expected, expected))

    @mark.req("REQ-GTB-067")
    def test_a_processing_step_names_a_tool(self):
        """TC-GTB-061: a transform and a master step with the tool "" are schema_break toolbox_id; with "x" they are accepted.

        Example: {"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}} -> {"rule": "schema_break", "detail": "toolbox_id"}.
        """
        refused = {"rule": "schema_break", "detail": "toolbox_id"}
        for tool, expected in (("", refused), ("x", None)):
            with self.subTest(tool=tool):
                # Given: a processing step and a loop-controlling step with this tool
                steps = [{"type": "transform", "toolbox_id": tool}, {"type": "master", "toolbox_id": tool, "stop": {"max_repetitions": 1}}]
                # When: each is checked; Then: with "" both name toolbox_id, with "x" both are accepted
                self.assertEqual([check_record("graph_nodes", {"id": "g/s", "data": s}) for s in steps], [expected, expected])

    @mark.req("REQ-GTB-067", "HR-008")
    def test_the_field_lists_and_the_stored_schemas_agree(self):
        """TC-GTB-062: for the golden steps, the 20 samples of CP26 and the 1,500 generated steps, the schemas of the field lists and TYPE_SCHEMAS give the same answer.

        Example: {"type": "transform", "toolbox_id": ""} is schema_break toolbox_id under both (0 differences).
        """
        # Given: the generated steps of TR-CONTEXT-003, still counted as recorded before the schemas changed
        generated = generated_steps()
        self.assertEqual((len(generated), answer_counts(check_record, generated, V5_TYPE_SCHEMAS)), (1500, RECORDED_COUNTS))
        # And: the field lists of the three workflow types, turned into closed schemas
        derived = {type_id: fields_to_schema(type_id, fields, groups, closed=True) for type_id, fields, groups in WORKFLOW_FIELD_LISTS}
        steps = GOLDEN_STEPS + CP26_SAMPLES + [data for _, data in generated]
        # When: every step is checked against the derived schema and against the stored schema (TYPE_SCHEMAS)
        differ = [(data, answer_of(check_record, data), answer_of(check_record, data, derived)) for data in steps
                  if answer_of(check_record, data) != answer_of(check_record, data, derived)]
        # Then: both answers are the same for every one of the 1,527 steps: accepted, or refused with the same detail
        self.assertEqual((len(steps), differ), (1527, []))


MISSING = object()


def step_with(value):
    """a step of type k whose field f is `value`, or without f for MISSING"""
    return {"type": "k"} if value is MISSING else {"type": "k", "f": value}


if __name__ == "__main__":
    unittest.main()
