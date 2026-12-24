"""TC-KOK-016: MIA names one version of the core and moves to another only on purpose (G-V4.KOKORO.REPO, A-373; REQ-KOK-050, REQ-KOK-051).
MIA's dependency file `requirements.txt` names the core by one commit of MIA-Kokoro (D-1032); the installed core reports that commit
(`mia_kokoro.core_commit()`); `specs/mia/core-version.md` holds one row per version MIA moved to, `| <commit> | <D-nnnn> | <date> |`, with a decision
that `specs/mia/review-log.md` records; the stage check `tools/check_core_version.py [--root DIR]` reports a named commit without such a row (exit 1).
Red until REPO T-23. Protected after installation. Run with: python tests/acceptance/kokoro/test_kokoro_version.py"""
import importlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402

PIN = re.compile(r"^mia-kokoro *@ *https://github\.com/maldun/MIA-Kokoro/archive/([0-9a-f]{40})\.tar\.gz$", re.M)
CHECK = os.path.join("tools", "check_core_version.py")
COPIED = ("requirements.txt", os.path.join("specs", "mia", "core-version.md"), os.path.join("specs", "mia", "review-log.md"))
OTHER = "0" * 40


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def stage_check(root):
    return subprocess.run([sys.executable, "-I", os.path.join(kc.REPO, CHECK), "--root", root], capture_output=True, text=True, timeout=60)


class CoreVersion(unittest.TestCase):
    def pins(self):
        return PIN.findall(read(os.path.join(kc.REPO, "requirements.txt")))

    @mark.req("REQ-KOK-050")
    def test_the_named_version_is_the_one_that_runs(self):
        """TC-KOK-016 (REQ-KOK-050): the dependency file names one commit and the installed core reports the same one.
        Example: `mia-kokoro @ https://github.com/maldun/MIA-Kokoro/archive/d163...a2e8.tar.gz` and core_commit() == "d163...a2e8"."""
        # Given: MIA's dependency file
        pins = self.pins()
        self.assertEqual(len(pins), 1, "requirements.txt names the core by exactly one commit (REPO T-23)")
        # When: the core is asked for its version
        core = importlib.import_module("mia_kokoro")
        kc.need(self, hasattr(core, "core_commit"), "mia_kokoro.core_commit()", "REPO T-21")
        # Then: it is the named commit, of the installed package and not of a folder in MIA
        self.assertEqual(core.core_commit(), pins[0])
        self.assertFalse(os.path.isdir(os.path.join(kc.REPO, "mia_kokoro")), "MIA still holds a folder mia_kokoro")

    @mark.req("REQ-KOK-051")
    def test_a_change_without_a_decision_is_reported(self):
        """TC-KOK-016 (REQ-KOK-051): the stage check is clean on the repository and reports a named commit that has no recorded decision.
        Example: in a copy, the pin changed to 0000...0000 -> exit 1 and the commit is named."""
        # Given: the stage check, clean on the repository
        kc.need(self, os.path.isfile(os.path.join(kc.REPO, CHECK)), CHECK, "REPO T-23")
        clean = stage_check(kc.REPO)
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        # When: the named version is changed in a copy, without a decision record
        work = tempfile.mkdtemp(prefix="kok-016-")
        self.addCleanup(shutil.rmtree, work, True)
        for name in COPIED:
            os.makedirs(os.path.dirname(os.path.join(work, name)), exist_ok=True)
            shutil.copy(os.path.join(kc.REPO, name), os.path.join(work, name))
        self.assertEqual(stage_check(work).returncode, 0, "the unchanged copy is clean")
        requirements = os.path.join(work, "requirements.txt")
        changed = read(requirements).replace(self.pins()[0], OTHER)
        with open(requirements, "w", encoding="utf-8") as handle:
            handle.write(changed)
        reported = stage_check(work)
        # Then: it is reported, by name
        self.assertEqual(reported.returncode, 1, reported.stdout + reported.stderr)
        self.assertIn(OTHER, reported.stdout)
        # And: a row that names a decision nobody recorded does not count
        with open(os.path.join(work, "specs", "mia", "core-version.md"), "a", encoding="utf-8") as handle:
            handle.write("| %s | D-999999 | 2027-01-01 |\n" % OTHER)
        self.assertEqual(stage_check(work).returncode, 1, "an unrecorded decision id was accepted")


if __name__ == "__main__":
    unittest.main()
