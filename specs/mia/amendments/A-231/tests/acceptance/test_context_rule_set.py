"""
Acceptance tests of G-V4.CONTEXT, the eight rules of the context kind (IF-301 v6, A-225): TC-GTB-063 to TC-GTB-069 (REQ-GTB-035 changed,
REQ-GTB-068 to REQ-GTB-072).

The rule set is pure (`kinds()`, `rule_report(graph)` of module `graph_rule_set`), so these checks need no store. The graphs are the golden examples
39 to 41 of IF-301 v6 and small variants written out here; expected values are exact: rule names, parts in their order (TR-CONTEXT-001).
Each rule check must be able to fail (TR-CONTEXT-007, the ten runs of T-02).

Run with: python tests/acceptance/test_context_rule_set.py
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))

from markers import mark                                                                       # noqa: E402
from graph_rule_set import kinds, rule_report                                                  # noqa: E402
from context_graphs import CONTEXT_RULES, golden37_graph, golden39_graph, item                 # noqa: E402


def topic(step_id, title="water"):
    return {"id": step_id, "data": {"type": "topic", "title": title, "source": "book p. 3"}}


def about(conn_id, start, end, source="own note"):
    return {"id": conn_id, "from": start, "to": end, "data": {"relation": "about", "source": source}}


def golden40_relations():
    """golden 40: golden 39 without c1, its relation about leading from the unknown category nope"""
    g = golden39_graph()
    del g["nodes"][1]
    g["relations"] = [{"name": "about", "from": ["nope"], "to": ["topic"]}]
    return g


def golden40_field():
    """golden 40, second form: golden 39 without c1, the field of topic of the unknown input kind date"""
    g = golden39_graph()
    del g["nodes"][1]
    g["categories"][0]["fields"] = [{"name": "title", "input": "date"}]
    return g


def golden41():
    """golden 41: golden 39 with p1 of the unknown category person in place of c1, and e2 about from p1 to t1; every item with a source note"""
    g = golden39_graph()
    g["nodes"][1] = {"id": "p1", "data": {"type": "person", "source": "owner"}}
    g["edges"].append(about("e2", "p1", "t1", source="owner"))
    return g


def of_rule(report, rule):
    """the items of one rule in a report"""
    return [i for i in report if i["rule"] == rule]


class ContextRules(unittest.TestCase):
    """Groups CR of G-V4.CONTEXT: the eight rules of a context graph."""

    @mark.req("REQ-GTB-035")
    def test_eight_rules_for_a_context_graph(self):
        """TC-GTB-063: the context kind lists the eight rules in the order of REQ-GTB-035 and cannot run; two identical connections give duplicate_connection naming e2.

        Example: kinds()["context"] == {"rules": ["header", ..., "relation"], "runs": False}; report [duplicate_connection ["e2"]].
        """
        # Given: the registry of kinds; a context graph whose header lists topic and about, every item with a source note, and e1, e2 both t1 -> t2
        g = golden37_graph([topic("t1"), topic("t2", "ice")], [about("e1", "t1", "t2"), about("e2", "t1", "t2")])
        # When: the registry is read and the graph is checked
        entry = kinds()["context"]
        report = rule_report(g)
        # Then: the eight rules in the order of REQ-GTB-035, and the kind cannot run
        self.assertEqual(entry, {"rules": CONTEXT_RULES, "runs": False})
        # And: the report is exactly duplicate_connection naming e2
        self.assertEqual(report, [item("duplicate_connection", ["e2"])])

    @mark.req("REQ-GTB-068")
    def test_the_header_rule_names_every_broken_part_once(self):
        """TC-GTB-064: a field of topic of input date and a relation from nope give header ["categories.topic", "relations"] first; t1 is not named by category.

        Example: [header ["categories.topic", "relations"], category ["c1"], source_note ["c1"]].
        """
        # Given: golden 39 with the field of topic of the unknown input kind date and its relation about leading from the unknown category nope
        g = golden39_graph()
        g["categories"][0]["fields"] = [{"name": "title", "input": "date"}]
        g["relations"] = [{"name": "about", "from": ["nope"], "to": ["topic"]}]
        # When: the graph is checked
        report = rule_report(g)
        # Then: the first item is header naming categories.topic, then relations
        self.assertEqual(report[:1], [item("header", ["categories.topic", "relations"])])
        # And: t1 of the category topic is not named by category (c1 of the unknown category claim is), e1 is not named by relation
        self.assertEqual(report, [item("header", ["categories.topic", "relations"]), item("category", ["c1"]), item("source_note", ["c1"])])

    @mark.req("REQ-GTB-069")
    def test_the_category_rule(self):
        """TC-GTB-065: golden 39 names c1, golden 40 names no step, golden 41 names p1, and a topic step without its required title is named.

        Example: golden 41 -> [category ["p1"]].
        """
        no_title = golden37_graph([{"id": "t1", "data": {"type": "topic", "source": "book p. 3"}}], [])
        cases = [  # label, the graph, the category items
            ("golden 39", golden39_graph(), [item("category", ["c1"])]),
            ("golden 40, relations", golden40_relations(), []),
            ("golden 40, field", golden40_field(), []),
            ("golden 41", golden41(), [item("category", ["p1"])]),
            ("a topic without title", no_title, [item("category", ["t1"])]),
        ]
        for label, g, expected in cases:
            with self.subTest(case=label):
                # Given: the graph; When: it is checked; Then: exactly these category items
                self.assertEqual(of_rule(rule_report(g), "category"), expected)

    @mark.req("REQ-GTB-070")
    def test_the_budget_rule(self):
        """TC-GTB-066: budgets -1, 0, true, "5", NaN and infinity are named; 2000, 0.5 and no budget are not.

        Example: golden 39 with "budget": "5" -> a budget item naming budget.
        """
        named = [item("budget", ["budget"])]
        cases = [(-1, named), (0, named), (True, named), ("5", named), (float("nan"), named), (float("1e309"), named),
                 (2000, []), (0.5, []), (MISSING, [])]
        for budget, expected in cases:
            with self.subTest(budget=repr(budget)):
                # Given: the graph of golden 39 with this budget (MISSING: without a budget)
                g = golden39_graph()
                if budget is MISSING:
                    del g["budget"]
                else:
                    g["budget"] = budget
                # When: it is checked; Then: the budget item, or none
                self.assertEqual(of_rule(rule_report(g), "budget"), expected)

    @mark.req("REQ-GTB-071")
    def test_the_source_note_rule(self):
        """TC-GTB-067: golden 39 with a connection whose note is two spaces and one without a note names c1, then the two connections.

        Example: [source_note ["c1", "e2", "e3"]]; a note of only a tab and a new line is named too.
        """
        # Given: golden 39 (c1 with ""), a second topic t2, e2 from t1 to t2 with the note "  " and e3 from t2 to t1 without a note
        g = golden39_graph()
        g["nodes"].append(topic("t2", "ice"))
        g["edges"] += [about("e2", "t1", "t2", source="  "), {"id": "e3", "from": "t2", "to": "t1", "data": {"relation": "about"}}]
        whitespace = golden39_graph()
        whitespace["nodes"].append(topic("t2", "ice"))
        whitespace["edges"].append(about("e2", "t1", "t2", source="\t\n"))
        # When: the graphs are checked
        # Then: source_note names c1, then the two connections
        self.assertEqual(of_rule(rule_report(g), "source_note"), [item("source_note", ["c1", "e2", "e3"])])
        # And: a note of only a tab and a new line is no note
        self.assertEqual(of_rule(rule_report(whitespace), "source_note"), [item("source_note", ["c1", "e2"])])

    @mark.req("REQ-GTB-072")
    def test_the_relation_rule(self):
        """TC-GTB-068: the relation knows, a relation about allowing only claims as its start and one allowing only claims as its end, each used from
        topic to topic, each name e1; golden 40 and 41 do not.

        Example: golden 39 with e1's relation knows -> [relation ["e1"]].
        """
        knows = golden39_graph()
        knows["edges"][0]["data"]["relation"] = "knows"
        from_claim = golden39_graph()
        from_claim["categories"].append({"id": "claim", "fields": []})
        from_claim["relations"] = [{"name": "about", "from": ["claim"], "to": ["topic"]}]
        # A-231 (D-860): the start topic is allowed, only the end is not, so this case fails when the rule stops judging the `to` end
        to_claim = golden39_graph()
        to_claim["categories"].append({"id": "claim", "fields": []})
        to_claim["relations"] = [{"name": "about", "from": ["topic"], "to": ["claim"]}]
        cases = [  # label, the graph, the relation items
            ("relation knows", knows, [item("relation", ["e1"])]),
            ("about from claim only, used topic -> topic", from_claim, [item("relation", ["e1"])]),
            ("about to claim only, used topic -> topic", to_claim, [item("relation", ["e1"])]),
            ("golden 40, relations", golden40_relations(), []),
            ("golden 40, field", golden40_field(), []),
            ("golden 41", golden41(), []),
        ]
        for label, g, expected in cases:
            with self.subTest(case=label):
                # Given: the graph; When: it is checked; Then: exactly these relation items
                self.assertEqual(of_rule(rule_report(g), "relation"), expected)

    @mark.req("REQ-GTB-068", "REQ-GTB-069", "REQ-GTB-070", "REQ-GTB-071", "REQ-GTB-072")
    def test_malformed_context_input_never_raises(self):
        """TC-GTB-069: the malformed context inputs of "Edge inputs" each give a list of rule items and no exception; a malformed header is named by header.

        Example: golden 37's graph with "categories": {} -> [header ["categories"]].
        """
        shapes = [  # label, the input: each gives a list of rule items
            ("a graph that is not an object", "context"),
            ("nodes that is a text", dict(golden37_graph([], []), nodes="x")),
            ("a step that is not an object", golden37_graph([5], [])),
            ("data that is a list", golden37_graph([{"id": "t1", "data": []}], [])),
        ]
        for label, given in shapes:
            with self.subTest(case=label):
                # Given: one malformed input; When: it is checked as a context graph
                report = rule_report(given)
                # Then: a list of rule items, each with a rule, its parts and its sentence; nothing raised
                self.assertEqual([sorted(i) for i in report if isinstance(i, dict)], [["parts", "rule", "text"]] * len(report))
        headers = [  # label, the changed header fields, the header item
            ("categories that is an object", {"categories": {}, "relations": []}, item("header", ["categories"])),
            ("a category that is a number", {"categories": [5], "relations": []}, item("header", ["categories"])),
            ("fields that is a text", {"categories": [{"id": "topic", "fields": "x"}], "relations": []}, item("header", ["categories"])),
            ("relations that is null", {"relations": None}, item("header", ["relations"])),
        ]
        for label, changes, expected in headers:
            with self.subTest(case=label):
                # Given: golden 37's graph without steps, its header changed so; When: it is checked; Then: exactly the header item
                self.assertEqual(rule_report(dict(golden37_graph([], []), **changes)), [expected])


MISSING = object()


if __name__ == "__main__":
    unittest.main()
