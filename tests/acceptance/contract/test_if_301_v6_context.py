"""IF-301 v6, the header of a context graph, the field language and the eight rules of the context kind (A-225, D-632 to D-634, D-639): the contract
suite runs the golden examples 37 to 42 against the mock (tests/helpers/mocks/if_301_graph_tables_v6.py, green) and the real modules graph_tables
and graph_rule_set of N-3.2. The suites of v1 to v5 stay in their files. Expected values are exact (TR-CONTEXT-001); TC-IF-301-41 to TC-IF-301-46.
Protected after the Plan gate.

Run with: python tests/acceptance/contract/test_if_301_v6_context.py
"""
import importlib.util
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
sys.path.insert(0, os.path.join(REPO, "tests", "helpers", "mocks"))

from contract import contract, each_provider          # noqa: E402
from markers import mark                              # noqa: E402
from context_graphs import golden37_header, golden39_graph, item   # noqa: E402

IF = "IF-301"


def _real(name):
    """the real module of the repository, loaded from its file (never a cached module of the same name)"""
    spec = importlib.util.spec_from_file_location(name + "_real", os.path.join(REPO, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tables(kind):
    """the provider of the record checks and the field language: the v6 mock, or graph_tables"""
    if kind == "mock":
        from if_301_graph_tables_v6 import GraphTablesV6Mock
        return GraphTablesV6Mock()
    return _real("graph_tables")


def rules(kind):
    """the provider of the rule set: the v6 mock, or graph_rule_set"""
    if kind == "mock":
        from if_301_graph_tables_v6 import RuleSetV6Mock
        return RuleSetV6Mock()
    return _real("graph_rule_set")


def header_record(**changes):
    """the header record of golden 37, with `changes` applied to its data (a value None removes the key)"""
    data = golden37_header()
    for key, value in changes.items():
        if value is None:
            data.pop(key, None)
        else:
            data[key] = value
    return {"id": "ctx.a", "data": data}


def fits(schema, data):
    return jsonschema.Draft202012Validator(schema).is_valid(data)


@contract
class ContextV6Contract(unittest.TestCase):

    @mark.req("IF-301", "REQ-GTB-061", "REQ-GTB-062")
    @each_provider(IF, make=tables)
    def test_golden_37_the_header_of_a_context_graph(self, provider):
        """TC-IF-301-41: the header of golden 37 is accepted, with and without its three fields; budget 0 and a relation to `claim` are refused.

        Example: check_record("graphs", golden 37 with "budget": 0) == {"rule": "schema_break", "detail": "budget"}.
        """
        # Given: the header record of golden 37 and its variants
        cases = [  # label, the record, the expected answer
            ("golden 37", header_record(), None),
            ("budget 0", header_record(budget=0), {"rule": "schema_break", "detail": "budget"}),
            ("relation to claim", header_record(relations=[{"name": "about", "from": ["topic"], "to": ["claim"]}]),
             {"rule": "schema_break", "detail": "relations"}),
            ("without the three fields", header_record(categories=None, relations=None, budget=None), None),
        ]
        for label, record, expected in cases:
            with self.subTest(case=label):
                # When: the header record is checked; Then: the answer of golden 37
                self.assertEqual(provider.check_record("graphs", record), expected)

    @mark.req("IF-301", "REQ-GTB-063", "REQ-GTB-065")
    @each_provider(IF, make=tables)
    def test_golden_38_the_field_language(self, provider):
        """TC-IF-301-42: the schema of `claim` (text required, confidence above 0) is open; with closed true it refuses an extra field; a field list that contradicts itself raises (A-228).

        Example: {"type": "claim", "text": "x", "note": "y"} fits the open schema and not the closed one.
        """
        # Given: the field list of golden 38
        fields = [{"name": "text", "input": "text", "required": True}, {"name": "confidence", "input": "number", "above": 0}]
        # When: the open and the closed schema are derived
        schema = provider.fields_to_schema("claim", fields)
        closed = provider.fields_to_schema("claim", fields, closed=True)
        # Then: the open schema accepts the extra field `note` and refuses the empty text and the confidence -1
        self.assertEqual([fits(schema, d) for d in ({"type": "claim", "text": "x", "note": "y"}, {"type": "claim", "text": ""},
                                                    {"type": "claim", "text": "x", "confidence": -1})], [True, False, False])
        # And: the closed schema refuses the extra field
        self.assertFalse(fits(closed, {"type": "claim", "text": "x", "note": "y"}))
        # And: each field list that contradicts itself raises ValueError (A-228, D-652)
        contradictions = [
            ("a path through another field", [{"name": "a", "input": "text"}, {"name": "a.b", "input": "text"}]),
            ("a name given twice", [{"name": "a", "input": "text"}, {"name": "a", "input": "number"}]),
            ("the name type", [{"name": "type", "input": "text"}]),
            ("options that are not a list", [{"name": "a", "input": "choice", "options": "ab"}]),
            ("above that is not a number", [{"name": "a", "input": "number", "above": "0"}]),
        ]
        for label, contradicting in contradictions:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    provider.fields_to_schema("claim", contradicting)

    @mark.req("IF-301", "REQ-GTB-035", "REQ-GTB-069", "REQ-GTB-070", "REQ-GTB-071", "REQ-GTB-072")
    @each_provider(IF, make=rules)
    def test_golden_39_the_eight_rules(self, provider):
        """TC-IF-301-43: golden 39 gives category and source_note naming c1; budget -1 adds budget between them; relation knows adds relation last.

        Example: [category ["c1"], source_note ["c1"]].
        """
        # Given: golden 39, the same with budget -1, and that with the relation of e1 changed to `knows`
        plain = golden39_graph()
        low = golden39_graph()
        low["budget"] = -1
        knows = golden39_graph()
        knows["budget"] = -1
        knows["edges"][0]["data"]["relation"] = "knows"
        # When: each is checked
        # Then: the items of golden 39, in the order of the eight rules
        self.assertEqual(provider.rule_report(plain), [item("category", ["c1"]), item("source_note", ["c1"])])
        self.assertEqual(provider.rule_report(low), [item("category", ["c1"]), item("budget", ["budget"]), item("source_note", ["c1"])])
        self.assertEqual(provider.rule_report(knows), [item("category", ["c1"]), item("budget", ["budget"]), item("source_note", ["c1"]),
                                                       item("relation", ["e1"])])

    @mark.req("IF-301", "REQ-GTB-068", "REQ-GTB-069", "REQ-GTB-072")
    @each_provider(IF, make=rules)
    def test_golden_40_the_header_rule_first(self, provider):
        """TC-IF-301-44: a relation from the unknown category nope gives exactly header ["relations"]; a field of input date gives exactly header ["categories.topic"].

        Example: [header ["relations"]]: e1 uses the listed relation `about`, so the relation rule does not name it again.
        """
        # Given: golden 39 without c1, once with relations = [about from nope to topic], once with the field of topic of the input kind date
        bad_relation = golden39_graph()
        del bad_relation["nodes"][1]
        bad_relation["relations"] = [{"name": "about", "from": ["nope"], "to": ["topic"]}]
        bad_field = golden39_graph()
        del bad_field["nodes"][1]
        bad_field["categories"][0]["fields"] = [{"name": "title", "input": "date"}]
        # When: each is checked
        # Then: the header item alone each time: no relation item for e1, no category item for t1
        self.assertEqual(provider.rule_report(bad_relation), [item("header", ["relations"])])
        self.assertEqual(provider.rule_report(bad_field), [item("header", ["categories.topic"])])

    @mark.req("IF-301", "REQ-GTB-069", "REQ-GTB-072")
    @each_provider(IF, make=rules)
    def test_golden_41_one_cause_one_item(self, provider):
        """TC-IF-301-45: a connection about from p1 of the unknown category person to t1 is not named by relation; only category names p1.

        Example: [category ["p1"]].
        """
        # Given: golden 39 without c1, plus the step p1 of the unknown category person and the connection e2 about from p1 to t1, all with source notes
        g = golden39_graph()
        g["nodes"][1] = {"id": "p1", "data": {"type": "person", "source": "owner"}}
        g["edges"].append({"id": "e2", "from": "p1", "to": "t1", "data": {"relation": "about", "source": "owner"}})
        # When: it is checked; Then: exactly the category item naming p1 (ASM-14)
        self.assertEqual(provider.rule_report(g), [item("category", ["p1"])])

    @mark.req("IF-301", "REQ-GTB-067")
    @each_provider(IF, make=tables)
    def test_golden_42_the_empty_tool(self, provider):
        """TC-IF-301-46: a transform and a master step with toolbox_id "" are schema_break toolbox_id; with "x" they are accepted.

        Example: check_record("graph_nodes", {"id": "g/t1", "data": {"type": "transform", "toolbox_id": ""}}) == schema_break toolbox_id (v5: None).
        """
        refused = {"rule": "schema_break", "detail": "toolbox_id"}
        cases = [  # label, the step's data, the expected answer
            ("transform, empty tool", {"type": "transform", "toolbox_id": ""}, refused),
            ("master, empty tool", {"type": "master", "toolbox_id": "", "stop": {"max_repetitions": 1}}, refused),
            ("transform, tool x", {"type": "transform", "toolbox_id": "x"}, None),
            ("master, tool x", {"type": "master", "toolbox_id": "x", "stop": {"max_repetitions": 1}}, None),
        ]
        for label, data, expected in cases:
            with self.subTest(case=label):
                # Given: the node record g/t1; When: it is checked; Then: the answer of golden 42
                self.assertEqual(provider.check_record("graph_nodes", {"id": "g/t1", "data": data}), expected)


if __name__ == "__main__":
    unittest.main()
