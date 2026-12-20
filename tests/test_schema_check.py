"""Tests for the JSON schema checker of the core (mia_kokoro/schema_check.py): every keyword it knows, the text of each problem, the order of the problems.
No network, no model. Run with the MIA virtualenv: python tests/test_schema_check.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from mia_kokoro.schema_check import check  # noqa: E402


class TypeChecks(unittest.TestCase):
    def test_a_fitting_value_has_no_problem(self):
        for kind, value in [("string", "a"), ("boolean", True), ("integer", 3), ("number", 2.5), ("number", 2),
                            ("array", []), ("object", {}), ("null", None)]:
            self.assertEqual(check(value, {"type": kind}), [], kind)

    def test_a_bool_is_neither_integer_nor_number(self):
        self.assertEqual(check(True, {"type": "integer"}), ["$: expected integer, got bool"])
        self.assertEqual(check(False, {"type": "number"}), ["$: expected number, got bool"])

    def test_a_wrong_type_is_the_only_problem(self):
        self.assertEqual(check(3, {"type": "string", "enum": ["a"], "minLength": 5}), ["$: expected string, got int"])

    def test_a_list_of_types_is_joined(self):
        self.assertEqual(check(1, {"type": ["string", "null"]}), ["$: expected string/null, got int"])
        self.assertEqual(check(None, {"type": ["string", "null"]}), [])

    def test_an_unknown_type_name_never_fits(self):
        self.assertEqual(check("x", {"type": "weird"}), ["$: expected weird, got str"])

    def test_no_type_means_no_type_check(self):
        self.assertEqual(check(object(), {}), [])


class ValueChecks(unittest.TestCase):
    def test_enum(self):
        self.assertEqual(check("c", {"enum": ["a", "b"]}), ["$: 'c' is not one of ['a', 'b']"])
        self.assertEqual(check("a", {"enum": ["a", "b"]}), [])

    def test_string_length(self):
        schema = {"type": "string", "minLength": 2, "maxLength": 3}
        self.assertEqual(check("a", schema), ["$: shorter than 2 characters"])
        self.assertEqual(check("abcd", schema), ["$: longer than 3 characters"])
        self.assertEqual(check("abc", schema), [])

    def test_number_range(self):
        schema = {"type": "number", "minimum": 0, "maximum": 1}
        self.assertEqual(check(-0.5, schema), ["$: below 0"])
        self.assertEqual(check(2, schema), ["$: above 1"])
        self.assertEqual(check(1, schema), [])

    def test_a_bool_has_no_range(self):
        self.assertEqual(check(True, {"minimum": 5}), [])

    def test_problems_come_in_the_order_enum_then_length(self):
        problems = check("a", {"enum": ["bb"], "minLength": 2})
        self.assertEqual(problems, ["$: 'a' is not one of ['bb']", "$: shorter than 2 characters"])


class ContainerChecks(unittest.TestCase):
    def test_array_size(self):
        schema = {"type": "array", "minItems": 1, "maxItems": 2}
        self.assertEqual(check([], schema), ["$: fewer than 1 items"])
        self.assertEqual(check([1, 2, 3], schema), ["$: more than 2 items"])

    def test_array_items_carry_their_path(self):
        schema = {"type": "array", "items": {"type": "integer"}}
        self.assertEqual(check([1, "x", 3, None], schema),
                         ["$[1]: expected integer, got str", "$[3]: expected integer, got NoneType"])

    def test_object_required_and_unexpected(self):
        schema = {"type": "object", "properties": {"a": {"type": "integer"}}, "required": ["a", "b"],
                  "additionalProperties": False}
        self.assertEqual(check({"c": 1}, schema), ["$: missing 'a'", "$: missing 'b'", "$: unexpected 'c'"])

    def test_extra_keys_are_fine_unless_forbidden(self):
        self.assertEqual(check({"c": 1}, {"type": "object", "properties": {}}), [])

    def test_object_properties_carry_their_path(self):
        schema = {"type": "object", "properties": {"a": {"type": "object", "properties": {"b": {"type": "string"}}}}}
        self.assertEqual(check({"a": {"b": 1}}, schema), ["$.a.b: expected string, got int"])

    def test_the_path_start_can_be_given(self):
        self.assertEqual(check(1, {"type": "string"}, "root"), ["root: expected string, got int"])

    def test_nested_array_in_object(self):
        schema = {"type": "object", "properties": {"xs": {"type": "array", "items": {"type": "string"}}}}
        self.assertEqual(check({"xs": ["a", 2]}, schema), ["$.xs[1]: expected string, got int"])


if __name__ == "__main__":
    unittest.main()
