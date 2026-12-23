"""TC-KOK-006: the import scan of the core (G-V4.KOKORO, A-324). It reads static imports, imports inside functions and names given to `import_module` and
`__import__` (TR-KOKORO-012). It runs on the closure of the core's modules at the root while the package does not exist and on `mia_kokoro` after FOLDER.
Red until SEAMS T-03 and T-04 have cut the last imports of MIA's modules (core -> behaviour, harness -> persona, workflow_library -> graph_api_v2).
Protected after the Plan gate. Run with: python tests/acceptance/kokoro/test_kokoro_scan.py"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402


class ImportScan(unittest.TestCase):
    @mark.req("REQ-KOK-035", "REQ-KOK-036")
    def test_the_core_imports_no_agent_or_web_module_and_no_flask(self):
        """TC-KOK-006 (REQ-KOK-035, REQ-KOK-036): no file of the core imports a module of MIA's agent or process, the graph web part, or Flask outside it.
        Example: `core.py` importing `behaviour` (also inside a function) is one violation; the same module name given as a string to import_module is one too."""
        # Given: the files of the core
        files = kc.core_files()
        self.assertGreater(len(files), 20, "the scan found too few files: %s" % [n for n, _p in files])
        # When: the scan reads every import
        found = kc.violations(files)
        # Then: it finds none
        self.assertEqual(found, [])

    @mark.req("REQ-KOK-035")
    def test_the_scan_sees_every_kind_of_import(self):
        """TC-KOK-006 edge (TR-KOKORO-012): the scan fails on a planted import of each kind, so a clean result means something.
        Also planted (A-365): `from .web import stores` and `from mia_kokoro import web`.
        Example: a static import, an import in a function body, import_module("accounts") and __import__("graph_api_v2") are all found; flask in the web part is not."""
        # Given: four files with one planted import each, and a web-part file that imports flask
        folder = tempfile.mkdtemp(prefix="kok-006-")
        planted = {"static": "import behaviour\n", "inner": "def f():\n    import persona\n", "by_name": "import importlib\nimportlib.import_module('accounts')\n",
                   "dunder": "__import__('graph_api_v2')\n", "graph_api_v2": "import flask\n", "plain": "import json\n",
                   "relative_web": "from .web import stores\n", "package_web": "from mia_kokoro import web\n"}
        files = []
        for name, text in planted.items():
            path = os.path.join(folder, name + ".py")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            files.append((name, path))
        # When: the scan reads them
        found = sorted(kc.violations(files))
        # Then: the six plants are found (the last two name the web part through the package, A-365), flask in the web part and the plain import are not
        self.assertEqual([name for name, _what in found], ["by_name", "dunder", "inner", "package_web", "relative_web", "static"])


if __name__ == "__main__":
    unittest.main()
