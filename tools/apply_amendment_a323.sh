#!/usr/bin/env bash
# Amendment A-323 (G-V4.KOKORO, Plan step 1b): the requirement markers of the six interface suites (IF-406 to IF-411, installed by A-321) point to the requirements
# REQ-KOK-nnn that the checks verify (requirements.md), not to the top-level items FR-nnn. Only `@mark.req(...)` lines change (22 of them); no test body, value or name.
#   bash tools/apply_amendment_a323.sh            show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a323.sh --do       install and run the six suites; commit afterwards as "plan: A-323 interface suites mark REQ-KOK requirements"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-323
for f in test_if_406_core_setup test_if_407_agent_registration test_if_408_context_graphs test_if_409_model_access test_if_410_access_check test_if_411_database_server; do
    copy $A/tests/acceptance/contract/$f.py tests/acceptance/contract/$f.py
done
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the six suites (expected: OK, real side skipped with its reason)"
for n in 406 407 408 409 410 411; do printf "IF-$n: "; "$PY" tests/acceptance/contract/test_if_${n}_*.py 2>&1 | tail -1; done
