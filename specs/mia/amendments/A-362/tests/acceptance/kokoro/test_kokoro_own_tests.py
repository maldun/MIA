"""TC-KOK-009: the core's own tests run without any module of MIA's agent or web part on the import path (G-V4.KOKORO, A-362).
The listed tests run twice, each in two throw-away copies of the repository: one as it is, one with MIA's modules removed. MIA's modules are every module at
the root that is not the old name of a module of `mia_kokoro`, her own `constants` and graph routes, and the helper that registers her tables.
Red until FOLDER T-18 (the listed tests that borrow MIA's registrations get a neutral fixture). Protected after installation.
Run with: python tests/acceptance/kokoro/test_kokoro_own_tests.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

from markers import mark                              # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
# The core's own tests: the tests of the modules of mia_kokoro written or carried along in SEAMS and FOLDER T-11 to T-19 (tests/test_<name>.py).
# Not here: tests of MIA's library entries and eval suites, of her composition of the web part and of her settings.
CORE_TESTS = tuple("""
    builder_saved_mark checks checks_characterization claims_characterization common_operations_characterization context_characterization control_flow
    core_characterization core_without_mia_words extraction graph_document_form graph_field_language graph_loader graph_order graph_profiles
    graph_record_objects graph_rule_set graph_rules graph_run_findings graph_run_rule_set graph_run_stage graph_service graph_tables graph_web_access harness
    harness_characterization kokoro_setup library metrics model_turns number_gate pipeline_graph plan_research_characterization plans research research_score
    run_log run_log_fields runner_budgets runner_context_share sandbox_characterization schema_check skill_store snapshot_store storage_characterization
    storage_files storage_files_bus storage_namespace toolbox_code_text toolbox_namespace verification web_tools web_tools_characterization
    workflow_library_characterization
""".split())
# root files that share their name with a module of the core and are still MIA's: her constants and her use of the graph routes
MIA_DESPITE_THE_NAME = {"constants", "graph_api", "graph_api_v2"}
MIA_HELPERS = (os.path.join("tests", "helpers", "mia_agent.py"),)
SKIPPED_FOLDERS = {".git", ".claude", "__pycache__", "node_modules"}


def repository_files():
    """the files of the checkout: what git tracks or would track, else (no git) every file outside the folders that hold no code"""
    if os.path.exists(os.path.join(REPO, ".git")):
        listed = subprocess.run(["git", "-C", REPO, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True)
        return [name for name in listed.stdout.decode().split("\0") if name and os.path.isfile(os.path.join(REPO, name))]
    found = []
    for folder, folders, files in os.walk(REPO):
        folders[:] = [f for f in folders if f not in SKIPPED_FOLDERS]
        found += [os.path.relpath(os.path.join(folder, f), REPO) for f in files]
    return found


def copy_repository():
    work = tempfile.mkdtemp(prefix="kok-009-")
    for name in repository_files():
        os.makedirs(os.path.dirname(os.path.join(work, name)), exist_ok=True)
        shutil.copy(os.path.join(REPO, name), os.path.join(work, name))
    return work


def mia_modules(work):
    """the files of MIA's agent and web part in a copy"""
    core = {f[:-3] for _folder, _folders, files in os.walk(os.path.join(work, "mia_kokoro")) for f in files if f.endswith(".py")}
    root = {f[:-3] for f in os.listdir(work) if f.endswith(".py")} - {"__init__"}
    return sorted(name + ".py" for name in root - (core - MIA_DESPITE_THE_NAME)) + [h for h in MIA_HELPERS if os.path.exists(os.path.join(work, h))]


def run_test(work, name):
    """(passed, tests run, tests skipped, last lines of the output) of one test file in a copy"""
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    done = subprocess.run([sys.executable, os.path.join(work, "tests", "test_%s.py" % name)], cwd=work, env=env, capture_output=True, text=True, timeout=600)
    ran = re.search(r"^Ran (\d+) tests? ", done.stderr, re.M)
    skipped = re.search(r"^OK \(.*?skipped=(\d+)", done.stderr, re.M)
    return (done.returncode == 0, int(ran.group(1)) if ran else 0, int(skipped.group(1)) if skipped else 0, done.stderr[-400:])


def run_all(work):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(zip(CORE_TESTS, pool.map(lambda name: run_test(work, name), CORE_TESTS)))


class CoreTestsAlone(unittest.TestCase):
    @mark.req("REQ-KOK-039")
    def test_the_cores_tests_pass_in_equal_numbers_without_mia(self):
        """TC-KOK-009 (REQ-KOK-039): every listed test passes with MIA's modules present and with them removed, with the same number of tests run and skipped.
        Example: tests/test_toolbox_namespace.py runs 3 tests in both copies; a listed test that imports `persona` passes in the first copy and fails in the second."""
        # Given: a copy of the repository and a second one without MIA's agent and web modules
        whole, alone = copy_repository(), copy_repository()
        self.addCleanup(shutil.rmtree, whole, True)
        self.addCleanup(shutil.rmtree, alone, True)
        removed = mia_modules(alone)
        self.assertTrue({"web_app.py", "persona.py", "constants.py", "graph_api.py"} <= set(removed), removed)
        for name in removed:
            os.remove(os.path.join(alone, name))
        # When: the core's tests run in both
        with_mia, without_mia = run_all(whole), run_all(alone)
        # Then: all of them pass in both, with the same counts
        failed = {name: result[3] for results in (with_mia, without_mia) for name, result in results.items() if not result[0] or not result[1]}
        self.assertEqual(sorted(failed), [], "failing or empty: %s" % "\n".join("%s: %s" % item for item in failed.items()))
        self.assertEqual({name: result[1:3] for name, result in with_mia.items()}, {name: result[1:3] for name, result in without_mia.items()})


if __name__ == "__main__":
    unittest.main()
