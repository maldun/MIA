#!/usr/bin/env bash
# Amendment A-325 (G-V4.KOKORO, Plan): IF-410 v2 (the agent's access check is one object `access` handed to the graph web part) and IF-406 v2 (the setting
# `trusted_code`; `build(..., access=None)`), the two mocks, and the helper kokoro_core.py (its `build` hands `access`; `is_owner` alone is wrapped).
# Owner decisions 2026-12-14 (specs/mia/amendments/A-324-note.md, decisions 2 and 3). Notes: specs/mia/amendments/A-325-note.md.
#   bash tools/apply_amendment_a325.sh            show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a325.sh --do       install and run the suites; commit afterwards as "plan: A-325 IF-410 v2 access object, IF-406 v2 trusted_code"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-325
copy $A/contracts/IF-410-access-check.md contracts/IF-410-access-check.md
copy $A/contracts/IF-406-core-setup.md contracts/IF-406-core-setup.md
copy $A/tests/helpers/mocks/if_410_access_check.py tests/helpers/mocks/if_410_access_check.py
copy $A/tests/helpers/mocks/if_406_core_setup.py tests/helpers/mocks/if_406_core_setup.py
copy $A/tests/helpers/kokoro_core.py tests/helpers/kokoro_core.py
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the two suites (expected: OK, real side skipped with its reason)"
for n in 406 410; do printf "IF-$n: "; "$PY" tests/acceptance/contract/test_if_${n}_*.py 2>&1 | tail -1; done
echo "== the KOKORO behaviour checks (expected: the same failures as before, each naming its missing part or the scan's findings)"
for f in tests/acceptance/kokoro/test_kokoro_*.py; do printf "%s: " "$f"; "$PY" "$f" 2>&1 | tail -1; done
