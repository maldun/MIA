"""The field language and the header of a context graph (G-V4.CONTEXT T-01, IF-301 v6): edge cases the acceptance checks do not spell out.
Run with: python tests/test_graph_field_language.py"""
import os
import sys
import unittest

import jsonschema

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "helpers"))

from graph_tables import TYPE_SCHEMAS, category_schemas, check_record, fields_to_schema, header_parts   # noqa: E402
from markers import mark                                                                             # noqa: E402

TITLE = {"name": "title", "input": "text", "required": True}


def fits(schema, data):
    return jsonschema.Draft202012Validator(schema).is_valid(data)


def header(**changes):
    """a context header record with one category `topic` and one relation `about`; a value None removes the key"""
    data = {"kind": "context", "nodes": [], "edges": [], "description": "", "context_graph_id": "", "testbench_id": "",
            "categories": [{"id": "topic", "fields": [TITLE]}], "relations": [{"name": "about", "from": ["topic"], "to": ["topic"]}]}
    for key, value in changes.items():
        if value is None:
            data.pop(key)
        else:
            data[key] = value
    return {"id": "ctx.a", "data": data}


class FieldLanguageUnit(unittest.TestCase):

    @mark.req("REQ-GTB-063")
    def test_a_list_outside_the_field_language_raises(self):
        """fields_to_schema raises ValueError for every field list that is not in the field language.

        Example: a field with input "date" raises ValueError.
        """
        # Given: field lists that break the language in one place each
        cases = [
            ("not a list", {"name": "a", "input": "text"}, None),
            ("a field that is no object", ["a"], None),
            ("an unknown input", [{"name": "a", "input": "date"}], None),
            ("an empty name", [{"name": "", "input": "text"}], None),
            ("an empty part of a path", [{"name": "a..b", "input": "text"}], None),
            ("a path through a leaf", [{"name": "a", "input": "text"}, {"name": "a.b", "input": "text"}], None),
            ("a leaf on an object", [{"name": "a.b", "input": "text"}, {"name": "a", "input": "text"}], None),
            ("options that are no list", [{"name": "a", "input": "choice", "options": "ab"}], None),
            ("above that is no number", [{"name": "a", "input": "number", "above": "0"}], None),
            ("a group of two parents", [{"name": "a.x", "input": "text"}, {"name": "b.y", "input": "text"}], [{"fields": ["a.x", "b.y"]}]),
            ("an empty group", [], [{"fields": []}]),
            ("groups that are no list", [], {"fields": ["a"]}),
        ]
        for label, fields, groups in cases:
            with self.subTest(case=label):
                # When / Then: the schema is asked and ValueError is raised
                with self.assertRaises(ValueError):
                    fields_to_schema("k", fields, groups)

    @mark.req("REQ-GTB-063")
    def test_an_optional_nested_field_leaves_its_object_optional(self):
        """An optional field `a.b` makes `a` an object when it is there, but does not require it.

        Example: {"type": "k"} fits, {"type": "k", "a": 1} does not.
        """
        # Given: the schema of one optional nested text field
        schema = fields_to_schema("k", [{"name": "a.b", "input": "text"}])
        # When: steps without a, with an empty object a and with a number a are checked
        # Then: only the number is refused
        self.assertEqual([fits(schema, s) for s in ({"type": "k"}, {"type": "k", "a": {}}, {"type": "k", "a": 1})], [True, True, False])

    @mark.req("REQ-GTB-063")
    def test_a_choice_without_options_that_is_required_is_not_empty(self):
        """A required choice without fixed options takes any non-empty text.

        Example: "x" fits, "" does not.
        """
        # Given: a required choice field without options
        schema = fields_to_schema("k", [{"name": "f", "input": "choice", "required": True}])
        # When / Then: "x" is accepted, "" and a missing field are refused
        self.assertEqual([fits(schema, s) for s in ({"type": "k", "f": "x"}, {"type": "k", "f": ""}, {"type": "k"})], [True, False, False])

    @mark.req("REQ-GTB-063")
    def test_a_schema_names_its_type(self):
        """The schema holds the type ID as a constant: a step of another type does not fit.

        Example: fields_to_schema("claim", []) refuses {"type": "topic"}.
        """
        # Given / When: the schema of an empty field list
        schema = fields_to_schema("claim", [])
        # Then: claim fits, topic and a step without type do not
        self.assertEqual([fits(schema, s) for s in ({"type": "claim"}, {"type": "topic"}, {})], [True, False, False])

    @mark.req("REQ-GTB-067", "HR-008")
    def test_the_fixed_list_comes_from_its_field_lists(self):
        """TYPE_SCHEMAS keeps the order of `required` of v5, so a step lacking two fields names the same one as before.

        Example: {"type": "master"} is schema_break toolbox_id, as in v5.
        """
        # Given / When: steps lacking several required fields are checked
        answers = [check_record("graph_nodes", {"id": "g/s", "data": d}) for d in ({"type": "master"}, {"type": "master", "toolbox_id": "x"})]
        # Then: the first missing field in the order of v5 is named
        self.assertEqual(answers, [{"rule": "schema_break", "detail": "toolbox_id"}, {"rule": "schema_break", "detail": "stop"}])
        # And: the three types are closed
        self.assertEqual({t: s["additionalProperties"] for t, s in TYPE_SCHEMAS.items()}, {"data": False, "master": False, "transform": False})


class HeaderUnit(unittest.TestCase):

    @mark.req("REQ-GTB-066")
    def test_category_schemas_never_raises(self):
        """category_schemas answers {} for a header that holds no usable category, and leaves out each malformed item.

        Example: category_schemas({"categories": 5}) == {}.
        """
        # Given: headers of every malformed shape
        headers = [None, 5, {}, {"categories": 5}, {"categories": [5, {"id": ""}, {"id": "a", "fields": 3}, {"fields": []}]}]
        # When / Then: each answer is empty
        self.assertEqual([category_schemas(h) for h in headers], [{}] * len(headers))
        # And: a category without fields has the empty field list
        self.assertEqual(category_schemas({"categories": [{"id": "a"}]}), {"a": fields_to_schema("a", [])})

    @mark.req("REQ-GTB-061", "REQ-GTB-062")
    def test_header_parts_names_each_part_once_in_order(self):
        """header_parts lists categories, then categories.<id>, then relations, each once.

        Example: a repeated category, a category with input date and a relation without name give all three parts.
        """
        # Given: a header broken in all three places, twice each
        cats = [{"id": "topic", "fields": [TITLE]}, {"id": "topic", "fields": []}, {"id": "d", "fields": [{"name": "w", "input": "date"}]},
                {"id": "e", "fields": [{"name": "w", "input": "date"}]}, 7]
        rels = [{"name": "", "from": [], "to": []}, {"name": "x", "from": ["nope"], "to": []}]
        # When / Then: the parts come in the fixed order, each once
        self.assertEqual(header_parts({"categories": cats, "relations": rels}), ["categories", "categories.d", "categories.e", "relations"])
        # And: a header without both is well formed; a list that is no list names the part
        self.assertEqual((header_parts({}), header_parts({"categories": {}, "relations": "x"})), ([], ["categories", "relations"]))

    @mark.req("REQ-GTB-062")
    def test_a_relation_may_name_a_category_whose_fields_are_malformed(self):
        """A category with a non-empty text ID counts for `from` and `to`, even when its field list is named (the v6 mock's reading).

        Example: relation about from d to d, d with input date -> ["categories.d"] only.
        """
        # Given: a category whose field list is not in the language, used by a relation
        data = {"categories": [{"id": "d", "fields": [{"name": "w", "input": "date"}]}], "relations": [{"name": "about", "from": ["d"], "to": ["d"]}]}
        # When / Then: only the category is named
        self.assertEqual(header_parts(data), ["categories.d"])

    @mark.req("REQ-GTB-062")
    def test_budgets_that_are_no_finite_number_above_zero_are_refused(self):
        """budget NaN, infinity, -1 and a text are schema_break budget; 0.5 is accepted.

        Example: "budget": float("inf") -> schema_break budget.
        """
        refused = {"rule": "schema_break", "detail": "budget"}
        for budget, expected in ((float("nan"), refused), (float("inf"), refused), (-1, refused), ("9", refused), (None, refused), (0.5, None)):
            with self.subTest(budget=budget):
                # Given / When: the header with this budget is checked; Then: it is refused or accepted
                record = header()
                record["data"]["budget"] = budget
                self.assertEqual(check_record("graphs", record), expected)

    @mark.req("REQ-GTB-061")
    def test_a_workflow_header_is_not_checked_for_the_three_fields(self):
        """The header fields of a context graph are not judged in a workflow header (workflow headers do not change).

        Example: a workflow header with "budget": 0 is None.
        """
        # Given: a workflow header carrying a malformed budget and categories
        record = header(kind="workflow", categories=5)
        record["data"]["budget"] = 0
        # When / Then: it is accepted as in v5
        self.assertIsNone(check_record("graphs", record))

    @mark.req("REQ-GTB-062")
    def test_the_member_checks_come_before_the_header_fields(self):
        """A header with a foreign member and a malformed budget names the member first, as in v5.

        Example: member other/n1 and budget 0 -> unscoped_id other/n1.
        """
        # Given: a header with a member of another graph and budget 0
        record = header(nodes=[{"id": "other/n1", "version": 1}])
        record["data"]["budget"] = 0
        # When / Then: unscoped_id names the member
        self.assertEqual(check_record("graphs", record), {"rule": "unscoped_id", "detail": "other/n1"})


if __name__ == "__main__":
    unittest.main()
