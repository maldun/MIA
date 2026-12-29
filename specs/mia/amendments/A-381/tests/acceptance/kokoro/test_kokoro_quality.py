"""TC-KOK-015: the quality gate is clean over the core and its configuration is the one the owner installed (G-V4.KOKORO, A-350; REQ-KOK-046, REQ-KOK-047).
The gate is `tools/quality_gate.sh` (A-328): every DEP-5 tool at its pinned version over the whole package `mia_kokoro`, one line per tool, and a search for
per-line exceptions. Its four configuration files must equal the drafts of the amendment that installed each last (A-328; A-368 for the two that carry
the per-file exceptions, A-381 for the core's pins), so no limit is raised, no file is left out and no exception is added without an amendment.
Red until FOLDER T-11 (the package); after that red on `audit` until the dependency goal moves Flask, lxml and requests (owner 2026-12-19, A-328 note).
Protected after the Plan gate. Run with: python tests/acceptance/kokoro/test_kokoro_quality.py"""
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402

AMENDMENTS = os.path.join(kc.REPO, "specs", "mia", "amendments")
# configuration file -> the amendment that installed it last
CONFIGURATION = {"ruff.toml": "A-368", "pyrightconfig.json": "A-328", "tools/quality_gate.sh": "A-368", "requirements-core.txt": "A-381"}
GATE_SECONDS = 900                                    # pyright and ty over the whole package; far above a normal run, only against a hang


def read(path):
    with open(path, "rb") as f:
        return f.read()


class QualityGate(unittest.TestCase):
    @mark.req("REQ-KOK-047")
    def test_the_configuration_equals_the_amendment(self):
        """TC-KOK-015 (REQ-KOK-047): the four configuration files of the gate are byte for byte the drafts of their last amendment.
        Example: ruff.toml with `max-complexity = 8` installed and drafted gives no difference; a raised limit or an excluded file is one."""
        # Given: the configuration as installed and the amendments that installed it
        # When: each installed file is compared with its draft
        differing = [name for name, amendment in CONFIGURATION.items()
                     if not os.path.exists(os.path.join(kc.REPO, name))
                     or read(os.path.join(kc.REPO, name)) != read(os.path.join(AMENDMENTS, amendment, name))]
        # Then: there is no difference
        self.assertEqual(differing, [], "configuration files that differ from their amendment or are missing")

    @mark.req("REQ-KOK-046")
    def test_the_gate_is_clean_over_the_package(self):
        """TC-KOK-015 (REQ-KOK-046): the gate over the whole package gives no finding and the package has no per-line exception.
        Example: `bash tools/quality_gate.sh mia_kokoro` prints `ok` for each of its twelve checks and `quality gate: clean`, exit 0."""
        # Given: the package of the core
        kc.need(self, kc.package_dir(), "the package mia_kokoro", "FOLDER T-11")
        # When: the one check command runs over it
        run = subprocess.run(["bash", os.path.join(kc.REPO, "tools", "quality_gate.sh"), "mia_kokoro"], cwd=kc.REPO,
                             capture_output=True, text=True, timeout=GATE_SECONDS)
        # Then: every check is clean (exit 1: a finding, 2: the gate cannot run); the output names the check
        self.assertEqual(run.returncode, 0, "quality gate exit %d:\n%s%s" % (run.returncode, run.stdout, run.stderr))
        self.assertIn("quality gate: clean", run.stdout)


if __name__ == "__main__":
    unittest.main()
