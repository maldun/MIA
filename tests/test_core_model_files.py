"""The files of the core that the architecture model names (`"MIA-Kokoro:<file>"`, G-V4.KOKORO.REPO T-23) exist in the installed core, and
tools/check_sysml_model.py finds a wrong one. Its stage runs on a Python without the core, so this test is where the names are always checked.
Run with: python tests/test_core_model_files.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from core_path import CORE  # noqa: E402

MODEL = os.path.join(REPO, "specs", "mia", "architecture.sysml")


class NamedFiles(unittest.TestCase):
    def test_every_file_of_the_core_that_the_model_names_exists(self):
        """Example: "MIA-Kokoro:web/graph_api.py" is web/graph_api.py of the installed core."""
        with open(MODEL, encoding="utf-8") as handle:
            named = set(re.findall(r'"MIA-Kokoro:([^"]+)"', handle.read()))
        self.assertGreater(len(named), 20)
        self.assertEqual(sorted(name for name in named if not os.path.isfile(os.path.join(CORE, name))), [])

    def test_the_model_check_reports_a_file_the_core_does_not_have(self):
        """Example: a copy of the model that names "MIA-Kokoro:absent.py" -> the check names it; storage.py is not reported."""
        root = tempfile.mkdtemp(prefix="kok-model-")
        self.addCleanup(shutil.rmtree, root, True)
        shutil.copytree(os.path.join(REPO, "specs", "mia"), os.path.join(root, "specs", "mia"))
        model = os.path.join(root, "specs", "mia", "architecture.sysml")
        with open(model, encoding="utf-8") as handle:
            text = handle.read()
        with open(model, "w", encoding="utf-8") as handle:      # in front: the checker reads the generated block at the end on its own
            handle.write('// "MIA-Kokoro:absent.py" "MIA-Kokoro:storage.py"\n' + text)
        done = subprocess.run([sys.executable, os.path.join(REPO, "tools", "check_sysml_model.py"), root], capture_output=True, text=True, timeout=120)
        self.assertIn("MIA-Kokoro:absent.py", done.stdout)
        self.assertNotIn("MIA-Kokoro:storage.py", done.stdout)


if __name__ == "__main__":
    unittest.main()
