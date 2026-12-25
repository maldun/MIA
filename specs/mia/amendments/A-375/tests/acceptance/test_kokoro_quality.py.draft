# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""TC-KOK-015 in the core's repository: the quality gate is clean and its configuration is the one the owner installed (A-375; REQ-KOK-046, 047).
The digests are those of the installed files; a changed limit, exception or pin changes one. Protected.
Run with: bash tools/run_tests.sh tests/acceptance/test_kokoro_quality.py"""
import hashlib
import os
import subprocess
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIGURATION = {
    "ruff.toml": "4b6288912bd6d3c9ff37cc542a78b8efdab446fd8cb2b65912d91827f91c00ba",
    "pyrightconfig.json": "2f5060367bfb4c56012fb00e6e5ad8c1257021dd944ae1bc5178cdbc59bc1175",
    "tools/quality_gate.sh": "e5dd771d3b54e2806cd4c2872b5ad33e4bcde30f610c1627c6b34c19797a82a1",
    "requirements-core.txt": "eed62bb166dc1248306b56a2d91a801aeb77135cc0423eb97437ef037876cd8a",
}
GATE_SECONDS = 900  # pyright and ty over the whole package; only against a hang


def digest(name):
    """the sha256 of a file of the repository, None if it is missing"""
    path = os.path.join(REPO, name)
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class QualityGate(unittest.TestCase):
    def test_the_configuration_is_the_installed_one(self):
        """TC-KOK-015 (REQ-KOK-047): the four configuration files of the gate have the digests of the amendment."""
        # Given: the configuration in the checkout
        # When: each file is digested
        differing = [name for name, expected in CONFIGURATION.items() if digest(name) != expected]
        # Then: there is no difference
        self.assertEqual(differing, [], "configuration files that differ or are missing")

    def test_the_gate_is_clean(self):
        """TC-KOK-015 (REQ-KOK-046): `bash tools/quality_gate.sh` prints `quality gate: clean` and exits 0."""
        # Given: the package, which is the repository root
        # When: the one check command runs over it
        run = subprocess.run(["bash", os.path.join(REPO, "tools", "quality_gate.sh")], cwd=REPO, capture_output=True, text=True,
                             timeout=GATE_SECONDS, env=dict(os.environ, PYTHONPATH=""))
        # Then: every check is clean; the output names the check
        self.assertEqual(run.returncode, 0, "quality gate exit %d:\n%s%s" % (run.returncode, run.stdout, run.stderr))
        self.assertIn("quality gate: clean", run.stdout)


if __name__ == "__main__":
    unittest.main()
