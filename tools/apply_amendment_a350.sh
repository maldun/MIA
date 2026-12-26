#!/usr/bin/env bash
# Amendment A-350 (G-V4.KOKORO, Plan step 4): red check TC-KOK-015 (the quality gate is clean over the core and its configuration equals A-328;
# REQ-KOK-046, REQ-KOK-047). New files only; nothing installed changes. Notes: specs/mia/amendments/A-350-note.md.
#   bash tools/apply_amendment_a350.sh            show the files (changes nothing)
#   bash tools/apply_amendment_a350.sh --do       install and run it; commit afterwards as "test: acceptance test for the KOKORO quality gate (red)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-350
copy $A/tests/acceptance/kokoro/test_kokoro_quality.py tests/acceptance/kokoro/test_kokoro_quality.py
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the new check (expected: the configuration test green, the gate test red naming FOLDER T-11)"
f=tests/acceptance/kokoro/test_kokoro_quality.py
printf "%s: " "$f"; "$PY" "$f" 2>&1 | tail -1
"$PY" "$f" 2>&1 | grep "^AssertionError" | sort -u | sed 's/^/    /'
