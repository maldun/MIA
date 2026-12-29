"""T-05 (G-V4.KOKORO, REQ-KOK-011 on MIA's side): the tools that build a Core on MIA's skills hand it MIA's parts explicitly (the core has no default agent, T-02 deviation 2).
A Core without them lacks `apply_rules`, the function of the shipped rule.* nodes. Run with: python tests/test_tools_registry.py"""
import ast
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

import migrate                                    # noqa: E402
import run_explain                                # noqa: E402

TOOLS = ["tools/try_pipeline.py", "tools/memory_dev_run.py", "tools/check_labelled_cases.py", "tools/measure_review_steps.py", "tools/record_run_oracle.py",
         "tools/sync_workflows.py", "tools/try_checks.py", "tools/eval.py", "migrate.py", "run_explain.py"]


def core_calls(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as fp:
        tree = ast.parse(fp.read())
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "Core"]


class ToolsHandMiasParts(unittest.TestCase):
    def test_every_core_of_a_tool_gets_a_registry(self):
        """each Core(...) a tool builds names `registry=`"""
        for path in TOOLS:
            calls = core_calls(path)
            self.assertTrue(calls, path)
            for call in calls:
                self.assertIn("registry", [k.arg for k in call.keywords], "%s line %d" % (path, call.lineno))

    def test_the_migration_core_has_mias_function(self):
        self.assertIn("apply_rules", migrate._skill_core(tempfile.mkdtemp()).registry.functions())

    def test_the_reproduction_core_has_mias_function(self):
        core = run_explain.make_core_factory({})(None, {})
        self.assertIn("apply_rules", core.registry.functions())


if __name__ == "__main__":
    unittest.main()
