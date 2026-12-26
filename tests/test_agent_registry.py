"""The registry of an agent's parts is one value per set-up (G-V4.KOKORO T-02, REQ-KOK-005, 006, D-973): no module-level registry, no listener on the function
table, the same agent name twice keeps the first, and MIA's parts are handed in by her own factory. Run with: python tests/test_agent_registry.py"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import agent_registry                     # noqa: E402
import common_operations                  # noqa: E402
import mia_registrations                  # noqa: E402
from core import Core                     # noqa: E402
from harness import Harness               # noqa: E402
from library import Library               # noqa: E402


def core_with(registry=None):
    work = tempfile.mkdtemp(prefix="reg-")
    return Core(os.path.join(os.path.dirname(HERE), "skills"), Library(os.path.join(os.path.dirname(HERE), "library"), None, os.path.join(work, "lib.sqlite")), work,
                registry=registry)


class RegistryValue(unittest.TestCase):
    def test_the_module_holds_no_registry_of_its_own(self):
        """Example: no `register`, `on_register`, `load_default`, DEFAULT_AGENT, `_registered` or `_listeners` in the module."""
        left = [n for n in ("register", "on_register", "load_default", "DEFAULT_AGENT", "_registered", "_listeners") if hasattr(agent_registry, n)]
        self.assertEqual(left, [])

    def test_the_first_parts_of_a_name_stay(self):
        """Example: parts "x" with "one", then parts "x" with "two" give the functions of "one" only."""
        registry = agent_registry.registry([agent_registry.AgentParts("x", {"one": len}), agent_registry.AgentParts("x", {"two": len})])
        self.assertEqual(list(registry.functions()), ["one"])

    def test_two_registries_share_nothing(self):
        """Example: "ping" in one, "pong" in the other, and the function table of common_operations has neither."""
        one = agent_registry.registry([agent_registry.AgentParts("one", {"ping": len})])
        two = agent_registry.registry([agent_registry.AgentParts("two", {"pong": len})])
        self.assertEqual((list(one.functions()), list(two.functions())), (["ping"], ["pong"]))
        self.assertNotIn("ping", dict(common_operations.FUNCTIONS))

    def test_targets_are_bound_to_the_harness_asked(self):
        """Example: the targets callable gets the harness; a part without targets adds none."""
        seen = []
        parts = agent_registry.AgentParts("t", {}, targets=lambda h: seen.append(h) or {"mine": len})
        registry = agent_registry.registry([parts, agent_registry.AgentParts("u", {})])
        self.assertEqual(registry.targets("H"), {"mine": len})
        self.assertEqual(seen, ["H"])


class CoreAndHarness(unittest.TestCase):
    def test_a_core_without_a_registry_has_no_agent_function(self):
        """Example: apply_rules (MIA's) is not a function of a Core that was handed no registry."""
        self.assertNotIn("apply_rules", core_with().runner.functions)

    def test_a_core_has_the_functions_of_the_registry_it_is_handed(self):
        """Example: MIA's registry gives apply_rules; a registry of "ping" gives ping and not apply_rules."""
        self.assertIn("apply_rules", core_with(mia_registrations.registry()).runner.functions)
        ping = core_with(agent_registry.registry([agent_registry.AgentParts("p", {"ping": len})]))
        self.assertIn("ping", ping.runner.functions)
        self.assertNotIn("apply_rules", ping.runner.functions)

    def test_a_harness_takes_the_targets_of_its_registry_or_of_its_core(self):
        """Example: text_rules and digest of MIA's registry; a Core with the registry gives them to a Harness that is handed none; without a registry neither is there."""
        self.assertNotIn("text_rules", Harness().targets)
        self.assertIn("text_rules", Harness(registry=mia_registrations.registry()).targets)
        self.assertIn("digest", Harness(core_with(mia_registrations.registry())).targets)
        self.assertNotIn("digest", Harness(core_with()).targets)


if __name__ == "__main__":
    unittest.main()
