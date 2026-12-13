#!/usr/bin/env bash
# Amendment A-324 (G-V4.KOKORO, Plan step 4, first part): the red behaviour checks TC-KOK-001, 002, 004 to 007 and 018 as protected tests, with the helper that finds the core
# (flat layout in SEAMS, the package mia_kokoro after FOLDER). New files only; no installed file changes.
#   bash tools/apply_amendment_a324.sh            show what would be created (changes nothing)
#   bash tools/apply_amendment_a324.sh --do       create the files and run the checks (they must be red here, with the reasons named below)
# Commit afterwards as "test: acceptance tests for KOKORO behaviour checks (red)" (the plan-baseline tag comes with the rest of step 4).
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-324
mkdir -p tests/acceptance/kokoro
copy $A/tests/helpers/kokoro_core.py tests/helpers/kokoro_core.py
for f in test_kokoro_core_services test_kokoro_edit test_kokoro_scan; do
    copy $A/tests/acceptance/kokoro/$f.py tests/acceptance/kokoro/$f.py
done
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the checks (expected here: red, each failing with the part it waits for; TC-KOK-006's second test, the plants, is green)"
for f in test_kokoro_core_services test_kokoro_edit test_kokoro_scan; do printf "$f: "; "$PY" tests/acceptance/kokoro/$f.py 2>&1 | tail -1; done
