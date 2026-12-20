"""The set-up function of the core (G-V4.KOKORO T-02, IF-406 v2): the registry and the access check belong to the services, `trusted_code` switches trusted transforms off,
and a build changes no module (REQ-KOK-001 to 005, 045). Scripted model only. Run with: python tests/test_kokoro_setup.py"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import agent_registry                     # noqa: E402
import kokoro_setup                       # noqa: E402
from toolbox import ToolboxError          # noqa: E402


class Model:
    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        return "hello"


class Access:
    def account_of(self, request):
        return "anna"

    def is_owner(self, account):
        return account == "anna"


def build(**more):
    work = tempfile.mkdtemp(prefix="setup-")
    settings = {"data_dir": work, "root": work, "skills_dir": os.path.join(REPO, "skills"), "library_dir": os.path.join(REPO, "library")}
    return kokoro_setup.build(dict(settings, **more.pop("settings", {})), model=Model(), **more)


def transform(tid):
    return json.dumps({"id": tid, "version": 1, "inputs": {"type": "object"}, "outputs": {"type": "number"}, "code": "def run(args):\n    return args['x'] * 2\n"})


class Setup(unittest.TestCase):
    def test_the_services_hold_the_registry_of_their_parts(self):
        """Example: build with parts "one" (ping): services.registry.functions() is ["ping"], and the core runs it as a function."""
        services = build(parts=[agent_registry.AgentParts("one", {"ping": len})])
        self.assertEqual(list(services.registry.functions()), ["ping"])
        self.assertIn("ping", services.core.runner.functions)

    def test_without_parts_the_registry_is_empty(self):
        """Example: no parts, no functions of an agent, no apply_rules."""
        services = build()
        self.assertEqual(services.registry.functions(), {})
        self.assertNotIn("apply_rules", services.core.runner.functions)

    def test_the_harness_has_the_targets_of_the_parts(self):
        """Example: parts with a target "mine": the services' harness has it."""
        services = build(parts=[agent_registry.AgentParts("one", {}, targets=lambda h: {"mine": len})])
        self.assertIn("mine", services.harness.targets)

    def test_without_an_access_check_nobody_is_logged_in_and_nobody_is_owner(self):
        """Example: account_of(request) is None and is_owner("anna") is False; the toolbox does not trust anna."""
        services = build()
        self.assertEqual((services.access.account_of(None), services.access.is_owner("anna")), (None, False))
        services.toolbox.import_transform(transform("t.one"), "anna")
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.set_trust("t.one", "trusted", "anna")
        self.assertEqual(caught.exception.code, "owner_only")

    def test_the_access_check_the_agent_hands_in_decides_who_is_owner(self):
        """Example: an Access whose owner is anna: the services keep that object and anna may trust a transform."""
        access = Access()
        services = build(access=access)
        self.assertIs(services.access, access)
        services.toolbox.import_transform(transform("t.one"), "anna")
        services.toolbox.set_trust("t.one", "trusted", "anna")
        self.assertEqual(services.toolbox.look_up("t.one")["trust"], "trusted")

    def test_trusted_code_defaults_to_on_and_false_refuses_trusted_transforms(self):
        """Example: x=21 gives 42 by default; with trusted_code False the same trusted transform is refused as `trusted_code_off`."""
        for setting, expected in ((None, 42), (False, "trusted_code_off")):
            with self.subTest(trusted_code=setting):
                services = build(access=Access(), settings={} if setting is None else {"trusted_code": setting})
                services.toolbox.import_transform(transform("t.one"), "anna")
                services.toolbox.set_trust("t.one", "trusted", "anna")
                try:
                    got = services.toolbox.run("t.one", {"x": 21})
                except ToolboxError as refused:
                    got = refused.code
                self.assertEqual(got, expected)

    def test_trusted_code_off_does_not_change_the_untrusted_refusal(self):
        """Example: an untrusted transform is `untrusted` whatever the setting says."""
        services = build(settings={"trusted_code": False})
        services.toolbox.import_transform(transform("t.two"), "anna")
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.run("t.two", {"x": 1})
        self.assertEqual(caught.exception.code, "untrusted")

    def test_trusted_code_off_refuses_stages_too(self):
        """Example: run_stage of a trusted shipped entry is `trusted_code_off`."""
        services = build(settings={"trusted_code": False})
        services.toolbox.seed_controls()
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.run_stage("control.map", {}, {}, {})
        self.assertEqual(caught.exception.code, "trusted_code_off")

    def test_a_build_leaves_the_registry_module_without_state(self):
        """Example: after two builds agent_registry still has no module-level registry."""
        build(parts=[agent_registry.AgentParts("one", {"ping": len})])
        build(parts=[agent_registry.AgentParts("two", {"pong": len})])
        self.assertFalse([n for n in ("_registered", "_listeners", "DEFAULT_AGENT") if hasattr(agent_registry, n)])


if __name__ == "__main__":
    unittest.main()
