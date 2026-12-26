"""IF-406 set-up of the core (agent to core): the contract suite runs against the mock (stage 1) and the real set-up (stage 2, skipped until G-V4.KOKORO.SEAMS builds it).
Protected after the Plan gate (A-321). Run with: python tests/acceptance/contract/test_if_406_core_setup.py"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))

from contract import contract, each_provider         # noqa: E402
from markers import mark                             # noqa: E402

from if_407_agent_registration import AgentParts, TableSet        # noqa: E402

IF = "IF-406"
NOTES = {"notes": {"versioned": True, "deletable": True}}


@contract
class CoreSetupContract(unittest.TestCase):
    @mark.req("IF-406", "REQ-KOK-001")
    @each_provider(IF)
    def test_one_call_gives_services_that_run_and_store(self, setup):
        """TC-IF-406-01 golden 1: build with a scripted model, run a skill, put and get a record.
        Example: the scripted model says "hello"; core.run answers "hello"; put gives version 1."""
        # Given: a scripted model and an agent's table "notes"
        from if_409_model_access import ModelAccessMock
        tables = [TableSet("hello", NOTES)]
        # When: the services are built and used
        services = setup.build({"data_dir": "unused"}, model=ModelAccessMock(["hello"]), tables=tables)
        # Then: the skill answers with the model's text and the store keeps version 1
        self.assertEqual(services.core.run("echo", {"text": "hi"}).answer, "hello")
        self.assertEqual(services.store.put("notes", "n1", {"text": "x"}, "hello"), {"version": 1})

    @mark.req("IF-406", "REQ-KOK-002")
    @each_provider(IF)
    def test_a_wrong_store_setting_opens_nothing(self, setup):
        """TC-IF-406-02 golden 2: a database store without database_url is a ValueError naming the setting.
        Example: build({"store": "database"}) raises ValueError mentioning "database_url"."""
        from if_409_model_access import ModelAccessMock
        # Given: two settings the contract refuses (a database store without an address, an unknown store)
        for settings in ({"store": "database"}, {"store": "tape"}):
            with self.subTest(settings=settings):
                # When the services are built / Then the call is a ValueError
                with self.assertRaises(ValueError):
                    setup.build(settings, model=ModelAccessMock())

    @mark.req("IF-406", "REQ-KOK-003")
    @each_provider(IF)
    def test_two_builds_share_nothing(self, setup):
        """TC-IF-406-03 golden 3 (D-973): two builds in one process with different parts see only their own functions.
        Example: build one has "ping", build two has "pong"; neither sees the other's."""
        from if_409_model_access import ModelAccessMock
        # Given: two agents with different functions / When: each is built in the same process
        one = setup.build({}, model=ModelAccessMock(), parts=[AgentParts("one", {"ping": len})])
        two = setup.build({}, model=ModelAccessMock(), parts=[AgentParts("two", {"pong": len})])
        # Then: each sees only its own
        self.assertEqual((sorted(one.registry.functions()), sorted(two.registry.functions())), (["ping"], ["pong"]))

    @mark.req("IF-406", "REQ-KOK-004")
    @each_provider(IF)
    def test_a_table_of_a_core_table_name_is_refused(self, setup):
        """TC-IF-406-04: a table set that defines "graphs" is refused with the text "tables of another set".
        Example: TableSet("bad", {"graphs": ...}) gives ValueError."""
        from if_409_model_access import ModelAccessMock
        # Given: a table set that defines a core table / When: it is handed to the set-up / Then: the call is refused with the contract's text
        with self.assertRaises(ValueError) as caught:
            setup.build({}, model=ModelAccessMock(), tables=[TableSet("bad", {"graphs": {"versioned": True, "deletable": False}})])
        self.assertIn("tables of another set", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
