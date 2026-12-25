"""
The lookup example of the core's README (as the installed package carries it) runs as written (owner 2026-12-23, REQ-KOK-048): the files are taken from the README into an empty folder, the
command line of the README is run there with the package alone on the path, and a scripted stand-in takes the place of the `ollama` package, so no model is
called. Run with: python tests/test_kokoro_readme_lookup.py
"""
import importlib.metadata
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from core_path import CORE  # noqa: E402

# a file of the example: its path in backticks and a colon, then the fenced content
FILE = re.compile(r"^`([\w./-]+)`:\n\n```[\w-]+\n(.*?)^```$", re.M | re.S)
COMMAND = re.compile(r"^```bash\nPYTHONPATH=\S+ python (lookup\.py[^\n]*)\n```\n+[^\n`]*\n+```text\n(.*?)^```$", re.M | re.S)
REPLY = {"answer": "The town library of Graz-Nord opened in 1921.", "quote": "The town library of Graz-Nord opened in 1921."}
FAKE_OLLAMA = '''"""A scripted stand-in for the ollama package: it writes down what it was asked and gives one answer."""
import json
import os


class Client:
    def __init__(self, host=None):
        self.host = host

    def chat(self, **asked):
        with open(os.environ["ASKED"], "w", encoding="utf-8") as handle:
            json.dump(asked, handle)
        return {"message": {"content": %r}}
'''


def chapter():
    """the chapter of the README that holds the lookup example"""
    readme = importlib.metadata.metadata("mia-kokoro").get_payload()
    found = re.search(r"^## A first skill: look something up\n(.*?)^## ", readme, re.M | re.S)
    return found.group(1) if found else ""


class LookupExample(unittest.TestCase):
    def test_the_example_runs_from_the_command_line(self):
        """Example: python lookup.py "When did ... open?" source.txt -> the sample output of the README."""
        # Given the files of the example, the package and a scripted model
        files, command = dict(FILE.findall(chapter())), COMMAND.search(chapter())
        self.assertIsNotNone(command, "the README has no lookup example with its command line")
        self.assertIn("lookup.py", files)
        self.assertLessEqual(len(files["lookup.py"].splitlines()), 50)
        work = tempfile.mkdtemp(prefix="kok-lookup-")
        self.addCleanup(shutil.rmtree, work, True)
        for path, content in files.items():
            full = os.path.join(work, "run", path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as handle:
                handle.write(content)
        shutil.copytree(CORE, os.path.join(work, "path", "mia_kokoro"), ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(work, "path", "ollama.py"), "w", encoding="utf-8") as handle:
            handle.write(FAKE_OLLAMA % json.dumps(REPLY))
        asked = os.path.join(work, "asked.json")
        # When the command line of the README is run
        done = subprocess.run([sys.executable, "-B"] + shlex.split(command.group(1)), cwd=os.path.join(work, "run"), capture_output=True, text=True,
                              env={"PATH": os.environ["PATH"], "PYTHONPATH": os.path.join(work, "path"), "ASKED": asked}, timeout=120)
        # Then it prints the sample output, and the model got the question, the source and the pinned model name
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        self.assertEqual(done.stdout.strip(), command.group(2).strip())
        with open(asked, encoding="utf-8") as handle:
            request = json.load(handle)
        self.assertEqual((request["model"], request["options"]["num_ctx"]), ("gemma4:12b-it-qat", 8192))
        sent = request["messages"][-1]["content"]
        self.assertIn(files["source.txt"].strip(), sent)
        self.assertIn(shlex.split(command.group(1))[1], sent)


if __name__ == "__main__":
    unittest.main()
