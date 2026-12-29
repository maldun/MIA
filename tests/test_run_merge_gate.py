"""
tools/run_merge_gate.sh (G-V4.DEPS, verification finding F-8): the gate's venv is brought to the lock at every run, not only when it is new.
The script runs in a throwaway repository whose venv holds stand-ins that record their calls: nothing is installed, no stage runs.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_run_merge_gate.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark          # noqa: E402


@unittest.skipUnless(shutil.which("python3.12") and shutil.which("git"), "the gate script needs python3.12 and git")
class GateVenv(unittest.TestCase):
    @mark.req("REQ-DEPS-010")
    def test_an_existing_venv_is_installed_from_the_lock_again(self):
        """REQ-DEPS-010 (finding F-8): a .venv-gate from before a change of the lock must not be used as it is.
        Example: the venv exists -> one `pip install ... --require-hashes -r requirements.lock`."""
        # Given a clean repository with the script and a venv that exists already
        root = tempfile.mkdtemp(prefix="gate-")
        self.addCleanup(shutil.rmtree, root)
        os.makedirs(os.path.join(root, "tools"))
        os.makedirs(os.path.join(root, ".venv-gate", "bin"))
        shutil.copy(os.path.join(REPO, "tools", "run_merge_gate.sh"), os.path.join(root, "tools"))
        calls = os.path.join(root, "calls")
        for name in ("pip", "python"):
            stub = os.path.join(root, ".venv-gate", "bin", name)
            with open(stub, "w", encoding="utf-8") as f:
                f.write('#!/bin/sh\necho "%s $*" >> "%s"\n' % (name, calls))
            os.chmod(stub, 0o755)
        for command in (["init", "-q"], ["add", "tools"], ["-c", "user.name=t", "-c", "user.email=t@localhost", "commit", "-qm", "t"]):
            subprocess.run(["git", "-C", root, *command], check=True)
        # When the script runs
        done = subprocess.run(["bash", os.path.join(root, "tools", "run_merge_gate.sh")], capture_output=True, text=True, timeout=60)
        # Then it installed the lock into that venv
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        with open(calls, encoding="utf-8") as f:
            installs = [line.strip() for line in f if line.startswith("pip install")]
        self.assertEqual(installs, ["pip install -q --require-hashes -r requirements.lock"])


if __name__ == "__main__":
    unittest.main()
