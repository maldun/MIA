"""IF-407 registration of an agent's parts and tables (agent to core): the contract suite runs against the mock (stage 1) and the real registration (stage 2,
skipped until G-V4.KOKORO.SEAMS builds it). Protected after the Plan gate (A-321). Run with: python tests/acceptance/contract/test_if_407_agent_registration.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider         # noqa: E402
from markers import mark                             # noqa: E402

IF = "IF-407"
NOTES = {"notes": {"versioned": True, "deletable": True}}
MEMORY = {"memory": {"versioned": True, "deletable": True}}


@contract
class RegistrationContract(unittest.TestCase):
    @mark.req("IF-407", "REQ-KOK-006")
    @each_provider(IF)
    def test_an_agents_table_and_function_work(self, reg):
        """TC-IF-407-01 golden 1: a table "notes" validates and stores version 1; the function "echo" is seen by the registry.
        Example: put gives version 1; a document the validator refuses raises "invalid"."""
        refuse = lambda table, doc: None if "text" in doc else {"rule": "schema", "detail": "text"}      # noqa: E731
        view = reg.store().view([reg.TableSet("hello", NOTES, refuse)])
        self.assertEqual(view.put("notes", "n1", {"text": "x"}, "hello"), {"version": 1})
        with self.assertRaises(reg.StoreError) as caught:
            view.put("notes", "n2", {}, "hello")
        self.assertEqual(caught.exception.code, "invalid")
        self.assertEqual(list(reg.registry([reg.AgentParts("hello", {"echo": len})]).functions()), ["echo"])

    @mark.req("IF-407", "REQ-KOK-007")
    @each_provider(IF)
    def test_a_table_of_another_set_is_refused(self, reg):
        """TC-IF-407-02 golden 2: a set that defines a core table, or a table another set holds, is refused.
        Example: TableSet("bad", {"graphs": ...}) and a second set with "notes" both give ValueError."""
        # Given: a set with a core table name, and two sets with one table name / When: each is viewed / Then: ValueError
        flag = {"versioned": True, "deletable": False}
        with self.assertRaises(ValueError):
            reg.store().view([reg.TableSet("bad", {"graphs": flag})])
        with self.assertRaises(ValueError):
            reg.store().view([reg.TableSet("a", NOTES), reg.TableSet("b", NOTES)])

    @mark.req("IF-407", "REQ-KOK-008", "REQ-KOK-010", "REQ-KOK-014")
    @each_provider(IF)
    def test_two_agents_on_one_store_keep_their_records_apart(self, reg):
        """TC-IF-407-03 golden 3 (D-972): the same table and record id for two agents stay apart; notices reach the owner only.
        Example: anna's memory m1 = "a", ben's memory m1 = "b"; ben is not told of anna's write."""
        # Given: two agents with a table of one name on one store, and ben listening
        shared = reg.store()
        anna = shared.view([reg.TableSet("anna", MEMORY)])
        ben = shared.view([reg.TableSet("ben", MEMORY)])
        heard = []
        ben.subscribe("memory", heard.append)
        # When: both write record m1
        anna.put("memory", "m1", {"t": "a"}, "anna")
        ben.put("memory", "m1", {"t": "b"}, "ben")
        # Then: each reads its own and ben was told of his own write only
        self.assertEqual((anna.get("memory", "m1")["doc"], ben.get("memory", "m1")["doc"]), ({"t": "a"}, {"t": "b"}))
        self.assertEqual([e["author"] for e in heard], ["ben"])

    @mark.req("IF-407", "REQ-KOK-011", "REQ-KOK-012")
    @each_provider(IF)
    def test_the_same_agent_twice_is_ignored_and_the_empty_name_space_keeps_names(self, reg):
        """TC-IF-407-04: the first of two parts with one name stays; a name space "" keeps the plain table name (MIA, FR-118).
        Example: parts "x" twice give one function table; MIA's set stores under the table name "memory"."""
        # Given: two parts with one name / When: they are registered / Then: the first stays
        registry = reg.registry([reg.AgentParts("x", {"one": len}), reg.AgentParts("x", {"two": len})])
        self.assertEqual(list(registry.functions()), ["one"])
        # And: with the empty name space MIA's record keeps the plain table name, another agent's is prefixed
        shared = reg.store()
        shared.view([reg.TableSet("mia", MEMORY, namespace="")]).put("memory", "m1", {"t": "a"}, "mia")
        self.assertIn(("memory", "m1"), shared.records)
        shared.view([reg.TableSet("other", MEMORY)]).put("memory", "m1", {"t": "b"}, "other")
        self.assertIn(("other.memory", "m1"), shared.records)


if __name__ == "__main__":
    unittest.main()
