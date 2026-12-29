#!/usr/bin/env bash
# Amendment A-280 (G-V4.TINY, 2026-11-29, D-810): the red acceptance tests and the test requirements of the /tiny! command, TC-RUN-052 to TC-RUN-060 (REQ-RUN-050 to 060).
# Draft in specs/mia/amendments/A-280/. INSTALL IT ON THE LINE OF WORK goal/v4.tiny, after the plan gate.
#   bash tools/apply_amendment_a280.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a280.sh --do      install and run it (expected: 11 tests, all red); commit afterwards as "test: acceptance tests of G-V4.TINY (red), A-280"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-280

copy "$A/tests/acceptance/test_tiny_profile.py" tests/acceptance/test_tiny_profile.py
copy "$A/test-requirements.md" specs/mia/goals/G-V4.TINY/test-requirements.md
finish

echo
echo "== the red tests of TINY (expected: FAILED (failures=10, errors=1) until T-01 and T-02)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_tiny_profile.py 2>&1 | tail -1
