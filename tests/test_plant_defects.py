"""tools/plant_defects.py: plant each deliberate defect, run the checks, restore, and say which defect no check caught.
Run with: python tests/test_plant_defects.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "tools", "plant_defects.py")

MODULE = "def answer():\n    return 1\n"
CHECK = """import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m

class Answer(unittest.TestCase):
    def test_TC_X_001_the_answer(self):
        self.assertEqual(m.answer(), 1)

if __name__ == "__main__":
    unittest.main()
"""

NODE_MODULE = "export const answer = () => 1;\n"
NODE_CHECK = """import test from 'node:test';
import assert from 'node:assert/strict';
import { answer } from '../m.mjs';

test('TC-X-002 the answer', () => { assert.equal(answer(), 1); });
test('TC-X-003 always fine', () => { assert.ok(true); });
"""


class PlantDefects(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="plant-")
        self.addCleanup(shutil.rmtree, self.root, True)
        with open(os.path.join(self.root, "m.py"), "w") as f:
            f.write(MODULE)
        os.makedirs(os.path.join(self.root, "tests"))
        with open(os.path.join(self.root, "tests", "check_m.py"), "w") as f:
            f.write(CHECK)

    def plant(self, defects):
        path = os.path.join(self.root, "defects.json")
        with open(path, "w") as f:
            json.dump(defects, f)
        return subprocess.run([sys.executable, TOOL, path, "--root", self.root], capture_output=True, text=True, timeout=120)

    def defect(self, name, new, old="    return 1\n"):
        return {"name": name, "file": "m.py", "old": old, "new": new, "checks": ["tests/check_m.py"]}

    def test_a_caught_defect_names_its_failing_check_and_the_file_is_restored(self):
        """Example: return 1 -> return 2 is caught by test_TC_X_001_the_answer; m.py is byte for byte as before; exit 0."""
        done = self.plant([self.defect("wrong answer", "    return 2\n")])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("| wrong answer | test_TC_X_001_the_answer |", done.stdout)
        with open(os.path.join(self.root, "m.py")) as f:
            self.assertEqual(f.read(), MODULE)

    def test_a_defect_no_check_catches_is_named_and_the_exit_code_is_1(self):
        """Example: a change with no effect -> "NOT CAUGHT", exit 1."""
        done = self.plant([self.defect("no effect", "    return 1  # same\n")])
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("| no effect | NOT CAUGHT |", done.stdout)

    def test_a_same_size_defect_is_not_hidden_by_old_bytecode(self):
        """The finding of TRANSFER T-06: a restore in the same second with the same size left stale bytecode.
        Example: the check ran once (bytecode of the right code exists), then 1 -> 2 (same size) is planted twice in a row: caught both times."""
        subprocess.run([sys.executable, os.path.join(self.root, "tests", "check_m.py")], capture_output=True, timeout=60)
        done = self.plant([self.defect("first", "    return 2\n"), self.defect("second", "    return 3\n")])
        self.assertIn("| first | test_TC_X_001_the_answer |", done.stdout)
        self.assertIn("| second | test_TC_X_001_the_answer |", done.stdout)
        # and after the run the right code runs again
        after = subprocess.run([sys.executable, os.path.join(self.root, "tests", "check_m.py")], capture_output=True, text=True, timeout=60)
        self.assertEqual(after.returncode, 0, after.stderr)

    def test_an_old_text_that_is_not_found_once_is_refused_and_nothing_is_planted(self):
        """Example: old text missing -> "old text found 0 times", exit 2, m.py unchanged."""
        done = self.plant([self.defect("missing", "x", old="return 7")])
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("old text found 0 times", done.stdout + done.stderr)
        with open(os.path.join(self.root, "m.py")) as f:
            self.assertEqual(f.read(), MODULE)


RED_CHECK = """import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m

class Answer(unittest.TestCase):
    def test_TC_X_001_the_answer(self):
        self.assertEqual(m.answer(), 1)

    def test_TC_X_009_a_later_task(self):
        self.assertEqual(m.later(), 1)

if __name__ == "__main__":
    unittest.main()
"""


class PlantDefectsBaseline(unittest.TestCase):
    """each check file runs once without a defect first; only failures beyond that baseline count, so a file that still holds red checks of
    later tasks gives a clean caught or NOT CAUGHT (G-V4.REPLAY T-02, D-719)"""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="plant-base-")
        self.addCleanup(shutil.rmtree, self.root, True)
        with open(os.path.join(self.root, "m.py"), "w") as f:
            f.write(MODULE + "def later():\n    return 0\n")
        os.makedirs(os.path.join(self.root, "tests"))
        with open(os.path.join(self.root, "tests", "check_m.py"), "w") as f:
            f.write(RED_CHECK)

    def plant(self, defects):
        path = os.path.join(self.root, "defects.json")
        with open(path, "w") as f:
            json.dump(defects, f)
        return subprocess.run([sys.executable, TOOL, path, "--root", self.root], capture_output=True, text=True, timeout=120)

    def test_a_failure_already_in_the_baseline_is_not_counted(self):
        """Example: test_TC_X_009 fails without a defect; return 1 -> return 2 adds test_TC_X_001: only that one is named; exit 0."""
        done = self.plant([{"name": "wrong answer", "file": "m.py", "old": "    return 1\n", "new": "    return 2\n", "checks": ["tests/check_m.py"]}])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("| wrong answer | test_TC_X_001_the_answer |", done.stdout)

    def test_a_defect_that_only_touches_the_red_baseline_is_not_caught(self):
        """Example: later() 0 -> 3 keeps test_TC_X_009 red as it was: NOT CAUGHT, exit 1 (without the baseline it would read as caught)."""
        done = self.plant([{"name": "later still red", "file": "m.py", "old": "    return 0\n", "new": "    return 3\n", "checks": ["tests/check_m.py"]}])
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("| later still red | NOT CAUGHT |", done.stdout)

    def test_the_baseline_is_printed_once_per_check_file(self):
        """Example: two defects on the same check -> one baseline line naming the check and its 1 failing test, test_TC_X_009."""
        defect = {"file": "m.py", "old": "    return 1\n", "new": "    return 2\n", "checks": ["tests/check_m.py"]}
        done = self.plant([dict(defect, name="one"), dict(defect, name="two")])
        self.assertEqual(done.stdout.count("baseline (no defect)"), 1, done.stdout)
        self.assertIn("baseline (no defect): tests/check_m.py: 1 failing (test_TC_X_009_a_later_task)", done.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class PlantDefectsNode(unittest.TestCase):
    """a check ending in .mjs runs as `node --test <check>` from the root; its failing tests are read from node's `not ok <n> - <name>` lines
    (G-V4.REPLAY T-01, D-718 Q-5)"""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="plant-node-")
        self.addCleanup(shutil.rmtree, self.root, True)
        with open(os.path.join(self.root, "m.mjs"), "w") as f:
            f.write(NODE_MODULE)
        os.makedirs(os.path.join(self.root, "tests"))
        with open(os.path.join(self.root, "tests", "check_m.test.mjs"), "w") as f:
            f.write(NODE_CHECK)

    def plant(self, new, old="() => 1;"):
        path = os.path.join(self.root, "defects.json")
        with open(path, "w") as f:
            json.dump([{"name": "node defect", "file": "m.mjs", "old": old, "new": new, "checks": ["tests/check_m.test.mjs"]}], f)
        return subprocess.run([sys.executable, TOOL, path, "--root", self.root], capture_output=True, text=True, timeout=120)

    def test_a_node_check_names_only_its_failing_test_and_the_file_is_restored(self):
        """Example: () => 1 -> () => 2 fails `TC-X-002 the answer`, not `TC-X-003 always fine`; m.mjs is as before; exit 0."""
        done = self.plant("() => 2;")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("| node defect | TC-X-002 the answer |", done.stdout)
        with open(os.path.join(self.root, "m.mjs")) as f:
            self.assertEqual(f.read(), NODE_MODULE)

    def test_a_node_defect_no_test_catches_is_not_caught(self):
        """Example: () => 1 -> () => 1 /* same */ -> "NOT CAUGHT", exit 1 (node's `ok` lines are not failures)."""
        done = self.plant("() => 1 /* same */;")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("| node defect | NOT CAUGHT |", done.stdout)

    def test_a_node_check_that_cannot_load_is_named_as_failing(self):
        """Example: the module made unparsable -> node reports the check file as `not ok`; it is named, not NOT CAUGHT; exit 0."""
        done = self.plant("() => {;")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("NOT CAUGHT", done.stdout)

    def test_a_node_test_red_without_the_defect_is_not_counted(self):
        """Example: a third test fails in the baseline; () => 1 -> () => 2 names only `TC-X-002 the answer` (D-719)."""
        with open(os.path.join(self.root, "tests", "check_m.test.mjs"), "a") as f:
            f.write("test('TC-X-004 a later task', () => { assert.equal(answer(), 7); });\n")
        done = self.plant("() => 2;")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("| node defect | TC-X-002 the answer |", done.stdout)



if __name__ == "__main__":
    unittest.main()
