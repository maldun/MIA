#!/usr/bin/env bash
# Amendment A-321 (G-V4.KOKORO, Plan step 4, owner decisions 2026-12-13): the boundary of the core. Installs the protected parts:
# 1. contracts: IF-406 to IF-411 (new), IF-102 v10 and IF-203 v5 (changed copies of the installed contracts);
# 2. mocks of IF-406 to IF-410 in tests/helpers/mocks/, and tests/helpers/contract.py (changed copy: the mock branches and the "not built yet" reasons);
# 3. the six contract suites tests/acceptance/contract/test_if_406_… to test_if_411_… (22 checks, TC-IF-406-01 to TC-IF-411-03).
# NOT in it: the entries of IF-406 to IF-411 in decomposition.yaml. Each needs a child node in a boundary line, an interface requirement in the owner's
# requirements.md and a port def in the model; which child holds which interface is decided when the node tree is cut anew at REPO (D-978 (10)). A draft check
# showed 20 errors (decomp_check) for the entries without them.
# The drafts were made from contracts/IF-102 v9, contracts/IF-203 v4 and tests/helpers/contract.py as on goal/v4.kokoro (ff4e7a11); if one of them changed
# since, ask for the drafts to be made again.
#   bash tools/apply_amendment_a321.sh            show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a321.sh --do       install, run the six suites on their mocks and the readable-tests check; commit afterwards as
#                                                 "plan: A-321 boundary of the core installed (IF-406 to IF-411, IF-102 v10, IF-203 v5)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-321
for f in IF-406-core-setup IF-407-agent-registration IF-408-context-graphs IF-409-model-access IF-410-access-check IF-411-database-server IF-102-storage-interface IF-203-workflow-library; do
    copy $A/contracts/$f.md contracts/$f.md
done
copy $A/tests/helpers/contract.py tests/helpers/contract.py
for f in if_406_core_setup if_407_agent_registration if_408_context_graphs if_409_model_access if_410_access_check; do
    copy $A/tests/helpers/mocks/$f.py tests/helpers/mocks/$f.py
done
for f in test_if_406_core_setup test_if_407_agent_registration test_if_408_context_graphs test_if_409_model_access test_if_410_access_check test_if_411_database_server; do
    copy $A/tests/acceptance/contract/$f.py tests/acceptance/contract/$f.py
done
finish

echo
echo "== the six suites on their mocks (expected: OK, the real side skipped with its reason; IF-411 skipped without MIA_TEST_DATABASE_URL)"
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for n in 406 407 408 409 410 411; do printf "IF-$n: "; "$PY" tests/acceptance/contract/test_if_${n}_*.py 2>&1 | tail -1; done
echo
echo "== readable tests of the six new suites (expected: 6 x 0 errors)"
for n in 406 407 408 409 410 411; do python3 ~/.claude/skills/dev-workflow/scripts/test_doc_check.py --tests-dir tests/acceptance/contract/test_if_${n}_*.py 2>&1 | tail -1; done | sort | uniq -c
echo
echo "== the existing contract suites still pass (the helper changed)"
"$PY" -m unittest discover -s tests/acceptance/contract -p "test_if_10*.py" 2>&1 | tail -3
