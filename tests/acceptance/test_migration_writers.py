"""
Acceptance test that no writer of the document form is left (group DW of G-V4.GRAPHSTORE.MIGRATION): TC-WFM-216 (REQ-WFM-227).

An inspection of the production modules with `ast` (every call of `save` or `put` whose kind or table is the text `workflows` or
`context_graphs`) and a run of sync_skills on a new files store (TR-MIGRATION-011). Red until review_entry.py and run_workflow.py stop writing
the document form.

Run with: python tests/acceptance/test_migration_writers.py
"""
import ast
import glob
import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from mia_kokoro.skill_store_constants import DEFAULT_SKILLS_DIR   # the core's own files (D-1060, A-390)

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "helpers"))

from markers import mark                                  # noqa: E402
from core_stores import fresh_backend                     # noqa: E402
from run_store import LIBRARY, SKILLS                     # noqa: E402
import migration_stores as ms                             # noqa: E402
from library import Library                               # noqa: E402
from run_workflow import sync_skills                      # noqa: E402
from mia_agent import Storage                               # noqa: E402
from workflow_library import WorkflowLibrary              # noqa: E402

# the library and the IF-104 v1 routes (REQ-WFM-227), in the package of the core since G-V4.KOKORO.FOLDER (A-365)
ALLOWED = {os.path.join("mia_kokoro", "workflow_library.py"), os.path.join("mia_kokoro", "web", "graph_api.py")}


CORE = os.path.dirname(importlib.util.find_spec("mia_kokoro").origin)


def relative(path):
    """the path as the checks name it: the core's is mia_kokoro/... wherever it is installed (A-374)"""
    return os.path.relpath(path, os.path.dirname(CORE) if path.startswith(CORE + os.sep) else REPO)


def production_modules():
    """the modules of the package, of the core (mia_kokoro) and of the extensions; tests, tools and the prototypes are not production"""
    return sorted(glob.glob(os.path.join(REPO, "*.py")) + glob.glob(os.path.join(CORE, "**", "*.py"), recursive=True)
                  + glob.glob(os.path.join(REPO, "extensions", "**", "*.py"), recursive=True))


def writers_of_the_document_form():
    """{module path relative to the checkout} that call save(...) or put(...) with the kind or table `workflows` or `context_graphs` as a text"""
    found = set()
    for path in production_modules():
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("save", "put"):
                named = node.args[:1] + [k.value for k in node.keywords if k.arg in ("kind", "table")]
                if any(isinstance(a, ast.Constant) and a.value in ms.OLD_TABLES for a in named):
                    found.add(relative(path))
    return found


class NoWriterLeft(unittest.TestCase):
    @mark.req("REQ-WFM-227")
    def test_only_the_library_and_the_v1_routes_write_the_document_form(self):
        """TC-WFM-216: the production modules write `workflows` or `context_graphs` only in the core's workflow_library.py and web/graph_api.py; sync_skills on a
        store with the skills of the folder `skills/` writes no workflows row.

        Example: writers outside the two modules: []; after sync_skills: ids("workflows") == [].
        """
        # Given: the production modules; a new files store and the Core with the skills of the folder (A-310: counted, not a fixed 15)
        from core import Core
        backend = fresh_backend("files", self)
        ms.assert_throw_away(self, backend)
        runs = tempfile.mkdtemp(prefix="writers-runs-")
        self.addCleanup(shutil.rmtree, runs, True)
        core = Core(SKILLS, Library(LIBRARY), runs)
        self.assertEqual(len(core.skills.names()), len({os.path.basename(p) for folder in (SKILLS, DEFAULT_SKILLS_DIR) for p in glob.glob(os.path.join(folder, "*.md"))}))
        # When: the writes of the document form are listed and sync_skills runs
        outside = sorted(writers_of_the_document_form() - ALLOWED)
        sync_skills(WorkflowLibrary(Storage(backend)), core)
        # Then: no module outside the library and the v1 routes writes the document form
        self.assertEqual(outside, [])
        # And: sync_skills wrote no workflows row
        self.assertEqual(backend.ids("workflows"), [])


if __name__ == "__main__":
    unittest.main()
