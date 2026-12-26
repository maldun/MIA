#!/usr/bin/env bash
# Amendment A-368 (G-V4.KOKORO.FOLDER, T-18): per-file exceptions of the quality gate for the sandbox's exec, subprocess and tmp findings and one seeded
# shuffle (ruff.toml, tools/quality_gate.sh); TC-KOK-015 compares each configuration file with the amendment that installed it last; REQ-KOK-046 and its
# SysML mirror name the exceptions. Notes: specs/mia/amendments/A-368-note.md.
#   bash tools/apply_amendment_a368.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a368.sh --do       install and run the check; commit afterwards as
#                                                 "plan: A-368 gate exceptions for the sandbox and one seeded shuffle (REQ-KOK-046, REQ-KOK-047)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-368
copy $A/ruff.toml ruff.toml
copy $A/tools/quality_gate.sh tools/quality_gate.sh
copy $A/tests/acceptance/kokoro/test_kokoro_quality.py tests/acceptance/kokoro/test_kokoro_quality.py
copy $A/specs/mia/goals/G-V4.KOKORO/requirements.md specs/mia/goals/G-V4.KOKORO/requirements.md
copy $A/specs/mia/architecture.sysml specs/mia/architecture.sysml
finish
if [ "$do_it" = 1 ]; then
    echo "== the gate (expected: only 'audit', plus N999 under 'lint' in a worktree whose folder name is no module name)"
    rc=0; bash tools/quality_gate.sh || rc=$?; echo "exit $rc"
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== TC-KOK-015 (expected: 2 tests, the configuration one passes, the gate one fails while the lines above are not clean)"
    "$PY" tests/acceptance/kokoro/test_kokoro_quality.py 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK)" || true
fi
