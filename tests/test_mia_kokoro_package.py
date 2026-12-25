"""
The package mia_kokoro and the old names of its modules (G-V4.KOKORO.FOLDER T-11 step 1, T-12, REPO T-23; REQ-KOK-034, REQ-KOK-036, REQ-KOK-046).
The graph machinery lives in the installed package mia_kokoro (from MIA-Kokoro); the root keeps one small module per old name that is the very same module object, so `import graph_model`,
`from . import graph_model` (package MIA) and `mock.patch.object(graph_model, ...)` work as before. The core's setting keys are in mia_kokoro.constants,
the rest of constants.py is MIA's and stays at the root. Run with the MIA virtualenv: python tests/test_mia_kokoro_package.py
"""
import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from core_path import CORE  # noqa: E402

MOVED = ("graph_model", "graph_rules", "graph_rule_set", "graph_order", "graph_profiles", "graph_run", "graph_tables", "toolbox", "events", "control_flow",
         "schema_check", "pipeline", "pipeline_graph", "skill_store", "snapshot_store", "library", "run_log", "context_graph", "context_builder",
         "core_tables", "storage", "storage_files", "storage_postgres", "checks", "extraction", "verification", "evidence", "metrics", "number_gate",
         "plans", "research", "research_score", "web_tools", "sandbox", "eval_platform",
         "pipeline_model", "common_operations", "agent_registry", "graph_edit", "graph_service", "workflow_library",
         "core", "harness", "kokoro_setup")
# the modules of MIA's agent, accounts and web part: none may be loaded by importing the package (HR-004)
MIA_MODULES = ("flask", "web_app", "communicator", "persona", "behaviour", "accounts", "mia_registrations", "record_tables")


def run_isolated(code):
    """the output of `code` in a fresh interpreter in isolated mode (no PYTHONPATH, no cwd on the path), the repository first on the path"""
    prefix = "import sys; sys.path.insert(0, %r)\n" % REPO
    done = subprocess.run([sys.executable, "-I", "-c", prefix + code], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-2000:]
    return done.stdout


def assigned_names(path):
    """the names a file assigns at module level"""
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    names = {target.id for node in tree.body if isinstance(node, ast.Assign) for target in node.targets if isinstance(target, ast.Name)}
    return names | {node.target.id for node in tree.body if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)}


class Layout(unittest.TestCase):
    def test_the_package_and_its_modules_exist(self):
        """Example: the installed package holds __init__.py and graph_model.py, graph_model.py at the root is a small stand-in for the old name."""
        self.assertFalse(os.path.isdir(os.path.join(REPO, "mia_kokoro")), "MIA holds no copy of the core")
        self.assertTrue(os.path.isfile(os.path.join(CORE, "__init__.py")))
        for name in MOVED + ("constants", "converted_run"):
            self.assertTrue(os.path.isfile(os.path.join(CORE, name + ".py")), name)
        for name in MOVED:
            with open(os.path.join(REPO, name + ".py"), encoding="utf-8") as handle:
                self.assertLess(len(handle.read().splitlines()), 40, "the root %s.py is a stand-in, the code is in the package" % name)


class NamespacePackage(unittest.TestCase):
    def test_a_checkout_named_mia_starts_without_a_root_init_file(self):
        """F8: MIA is a namespace package, so no checker takes the folder's name for a module name.
        Example: a folder MIA/ that links to the checkout -> python -m MIA --version exits 0; no __init__.py at the root."""
        self.assertFalse(os.path.exists(os.path.join(REPO, "__init__.py")))
        with tempfile.TemporaryDirectory() as folder:
            os.symlink(REPO, os.path.join(folder, "MIA"))
            done = subprocess.run([sys.executable, "-B", "-m", "MIA", "--version"], cwd=folder, capture_output=True, text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        self.assertTrue(done.stdout.strip())


class SandboxRunner(unittest.TestCase):
    def test_the_sandbox_finds_its_runner_next_to_it_in_the_package(self):
        """Example: mia_kokoro/sandbox.py copies os.path.join(HERE, "sandbox_runner.py"); HERE is the installed package and the file lies there, with no copy at the root."""
        out = run_isolated("""
import json, os, mia_kokoro.sandbox as s
print(json.dumps([s.HERE, os.path.isfile(os.path.join(s.HERE, "sandbox_runner.py"))]))
""")
        self.assertEqual(json.loads(out), [CORE, True])
        self.assertFalse(os.path.exists(os.path.join(REPO, "sandbox_runner.py")), "nothing imports or reads the old path")

    def test_the_markers_of_the_runner_and_the_sandbox_match(self):
        """Example: sandbox.MARK (str) == sandbox_runner.MARK, and REQUEST and ANSWER are the bytes of the runner's strings."""
        out = run_isolated("""
import json, mia_kokoro.sandbox as s, mia_kokoro.sandbox_runner as r
print(json.dumps([s.MARK == r.MARK, s.REQUEST == r.REQUEST.encode(), s.ANSWER == r.ANSWER.encode()]))
""")
        self.assertEqual(json.loads(out), [True, True, True])


class WebPart(unittest.TestCase):
    """the graph web part, the one place of the core that may import Flask (owner 2026-12-22, Open question 7)"""

    def test_the_routes_are_in_the_subpackage_web(self):
        """Example: web/graph_api_v2.py and web/graph_api.py of the installed package exist."""
        for name in ("__init__", "graph_api", "graph_api_v2"):
            self.assertTrue(os.path.isfile(os.path.join(CORE, "web", name + ".py")), name)

    def test_the_old_name_graph_api_v2_is_the_same_module_and_has_mias_create_app(self):
        """Example: `import graph_api_v2` gives mia_kokoro.web.graph_api_v2, with create_app, MIA's composition, under the old name."""
        out = run_isolated("""
import json, graph_api_v2, mia_kokoro.web.graph_api_v2 as core
print(json.dumps([graph_api_v2 is core, graph_api_v2.create_app.__module__]))
""")
        self.assertEqual(json.loads(out), [True, "mia_graph_web"])

    def test_the_old_names_work_inside_a_package_too(self):
        """Example: in a package holding the repository, MIAX.graph_api_v2 is its web module with create_app, and MIAX.graph_api gives MIA's v1 use."""
        out = run_isolated("""
import json, os, sys, tempfile
folder = tempfile.mkdtemp()
package = os.path.join(folder, "MIAX")
os.makedirs(package)
for name in os.listdir(%r):
    if name.endswith(".py"):
        os.symlink(os.path.join(%r, name), os.path.join(package, name))
sys.path[:] = [p for p in sys.path if p != %r]
sys.path.insert(0, folder)
import importlib
old, core = importlib.import_module("MIAX.graph_api_v2"), importlib.import_module("mia_kokoro.web.graph_api_v2")
print(json.dumps([old is core, old.create_app.__module__, importlib.import_module("MIAX.graph_api").create_graph_blueprint.__module__]))
""" % (REPO, REPO, REPO))
        self.assertEqual(json.loads(out), [True, "MIAX.mia_graph_web", "MIAX.mia_graph_web"])

    def test_a_later_import_inside_a_package_keeps_the_create_app_of_the_old_name(self):
        """Both names are one core module now (the installed one): the flat name keeps its create_app, whatever is imported after it (REPO T-23).
        Example: `import graph_api_v2`, then MIAX.graph_api_v2 -> create_app is still mia_graph_web's; the other order ends the same."""
        out = run_isolated("""
import importlib, json, os, sys, tempfile
folder = tempfile.mkdtemp()
os.symlink(%r, os.path.join(folder, "MIAX"))
sys.path.insert(1, folder)
order = sys.argv[1:] or ["graph_api_v2", "MIAX.graph_api_v2"]
seen = [importlib.import_module(name) for name in order]
first = seen[0].create_app.__module__
del sys.modules["graph_api_v2"], sys.modules["MIAX.graph_api_v2"]
importlib.import_module("MIAX.graph_api_v2")
importlib.import_module("graph_api_v2")
print(json.dumps([first, importlib.import_module("mia_kokoro.web.graph_api_v2").create_app.__module__]))
""" % REPO)
        self.assertEqual(json.loads(out), ["mia_graph_web", "mia_graph_web"])

    def test_importing_the_web_part_loads_no_account_module_of_mia(self):
        """Example: after importing mia_kokoro.web.graph_api_v2 and graph_api: accounts, accounts_api, api_sessions, graph_store_transfer are not loaded."""
        out = run_isolated("""
import json, sys, mia_kokoro.web.graph_api_v2, mia_kokoro.web.graph_api
print(json.dumps([n for n in ("accounts", "accounts_api", "api_sessions", "graph_store_transfer", "web_app", "mia_graph_web") if n in sys.modules]))
""")
        self.assertEqual(json.loads(out), [])


class OldNames(unittest.TestCase):
    def test_both_names_are_the_same_module_object(self):
        """Example: `import graph_model` and `import mia_kokoro.graph_model` give one module, with its own __name__ mia_kokoro.graph_model."""
        out = run_isolated("""
import importlib, json
same = {}
for name in %r:
    old = importlib.import_module(name)
    new = importlib.import_module("mia_kokoro." + name)
    same[name] = [old is new, new.__name__]
print(json.dumps(same))
""" % (MOVED,))
        for name, (same, module_name) in json.loads(out).items():
            self.assertTrue(same, name)
            self.assertEqual(module_name, "mia_kokoro." + name)

    def test_the_old_name_inside_a_package_is_the_same_module_too(self):
        """Example: `from . import graph_model` inside a package that holds a copy of the repository finds the module of the installed package."""
        out = run_isolated("""
import json, os, sys, tempfile
folder = tempfile.mkdtemp()
package = os.path.join(folder, "MIAX")
os.makedirs(package)
for name in os.listdir(%r):
    if name.endswith(".py"):
        os.symlink(os.path.join(%r, name), os.path.join(package, name))
sys.path[:] = [p for p in sys.path if p != %r]
sys.path.insert(0, folder)
import importlib
old = importlib.import_module("MIAX.graph_model")
new = importlib.import_module("mia_kokoro.graph_model")
print(json.dumps([old is new, new.GraphModel is not None]))
""" % (REPO, REPO, REPO))
        self.assertEqual(json.loads(out), [True, True])

    def test_a_patch_through_the_old_name_reaches_the_package_module(self):
        """Example: mock.patch.object(graph_model, "order_of") shows in mia_kokoro.graph_run, which reads it from graph_rule_set."""
        out = run_isolated("""
from unittest import mock
import graph_rule_set, mia_kokoro.graph_rule_set as package_module
with mock.patch.object(graph_rule_set, "order_of", lambda *a: "patched"):
    print(package_module.order_of())
""")
        self.assertEqual(out.strip(), "patched")


# the run machinery of the converted skills that core and harness call: in the package, and reachable under skill_converter (owner 2026-12-22, split the module)
CONVERTED_RUN = ("ConversionError", "ConvertedRun", "answer_step", "run_converted", "pipeline_ref", "bound_checks", "load_checks", "stages_from_toolbox",
                 "_latest_nodes", "_node_call", "_NoEvents")


class ConvertedRun(unittest.TestCase):
    def test_the_old_names_of_skill_converter_are_the_objects_of_the_package(self):
        """Example: skill_converter.run_converted is mia_kokoro.converted_run.run_converted, and importing the latter loads no skill_converter."""
        out = run_isolated("""
import json, sys, mia_kokoro.converted_run as c
loaded = "skill_converter" in sys.modules
import skill_converter as s
print(json.dumps([loaded, [n for n in %r if getattr(s, n) is not getattr(c, n)]]))
""" % (CONVERTED_RUN,))
        self.assertEqual(json.loads(out), [False, []])

    def test_a_record_and_a_case_file_resolve_against_the_root_handed_in(self):
        """Example: a PASS record whose run is "skills/chat.md" (relative) is bound, and read_reference("skills/chat.md") reads that file of the repository."""
        out = run_isolated("""
import hashlib, json, os, tempfile
import mia_kokoro.converted_run as c, mia_kokoro.harness as h
from mia_kokoro.skill_store import load_skill
repo = %r
skill = load_skill(os.path.join(repo, "skills", "chat.md"))
folder = tempfile.mkdtemp()
with open(os.path.join(folder, "chat.json"), "w") as fp:
    json.dump({"suite": "s", "run": "skills/chat.md", "pins": "p", "verdict": "PASS", "skill_version": skill["version"], "pipeline": skill["pipeline"]}, fp)
os.chdir(folder)
bound = c.bound_checks(folder, os.path.join(repo, "skills"), os.path.join(repo, "library"), repo)
with open(os.path.join(repo, "skills", "chat.md"), "rb") as fp:
    raw = fp.read()
text = h.read_reference({"path": "skills/chat.md", "sha256": hashlib.sha256(raw).hexdigest()}, "c1", repo)
print(json.dumps([sorted(bound), text == raw.decode("utf-8")]))
""" % REPO)
        self.assertEqual(json.loads(out), [["chat"], True])


class Isolation(unittest.TestCase):
    def test_importing_the_package_loads_none_of_mias_modules(self):
        """Example: after importing mia_kokoro and its modules, flask, web_app, communicator, persona ... are not in sys.modules."""
        out = run_isolated("""
import importlib, json, sys
for name in %r:
    importlib.import_module("mia_kokoro." + name)
print(json.dumps(sorted(n for n in %r if n in sys.modules)))
""" % (MOVED + ("constants", "converted_run"), MIA_MODULES))
        self.assertEqual(json.loads(out), [])

    def test_the_package_imports_none_of_mias_modules_in_its_text(self):
        """Example: no import statement of a file of mia_kokoro names a module of MIA's list."""
        import kokoro_core as kc
        files = kc.core_files()
        self.assertTrue(files)
        self.assertEqual(kc.violations(files), [])


class Constants(unittest.TestCase):
    def test_the_package_holds_no_word_of_mias_part_of_constants(self):
        """Example: CHARACTER_DIR_KEY and TAILSCALE_KEY are not in mia_kokoro.constants; MODEL_KEY is defined there and only there."""
        mias = assigned_names(os.path.join(REPO, "constants.py"))
        core = assigned_names(os.path.join(CORE, "constants.py"))
        self.assertEqual(mias & core, set(), "defined in both: one definition only")
        for word in ("CHARACTER_DIR_KEY", "TAILSCALE_KEY", "PRESETS_DIR_KEY", "OWNER_ACCOUNT_KEY", "SPEECH_REQ", "TOKEN_HEADER", "MOODS_FILE_KEY"):
            self.assertIn(word, mias)
            self.assertNotIn(word, core)
        self.assertEqual({"MODEL_KEY", "MODEL_LIGHT_KEY"} - core, set())

    def test_the_old_constants_module_still_has_the_core_names(self):
        """Example: constants.MODEL_KEY == "version" and it is the object of mia_kokoro.constants (one definition)."""
        out = run_isolated("""
import constants, mia_kokoro.constants as core, json
print(json.dumps([constants.MODEL_KEY, constants.MODEL_LIGHT_KEY, constants.MODEL_KEY is core.MODEL_KEY, constants.MODEL_LIGHT_KEY is core.MODEL_LIGHT_KEY]))
""")
        self.assertEqual(json.loads(out), ["version", "version_light", True, True])

    def test_the_core_does_not_read_mias_constants(self):
        """Example: `from constants import MODEL_KEY` in a file of mia_kokoro would read MIA's file in the flat layout: it is not there, `from .constants` is."""
        import kokoro_core as kc
        for name, path in kc.core_files():
            with open(path, encoding="utf-8") as handle:
                tree = ast.parse(handle.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "constants":
                    self.fail("%s imports MIA's constants" % path)
                if isinstance(node, ast.Import):
                    self.assertNotIn("constants", [a.name for a in node.names], path)


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(HERE, "helpers"))
    unittest.main()
else:
    sys.path.insert(0, os.path.join(HERE, "helpers"))
