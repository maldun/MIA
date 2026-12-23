#!/usr/bin/env bash
# Amendment A-367 (G-V4.KOKORO.FOLDER): contracts/IF-410-access-check.md v3: not_logged_in is the core's code, not IF-104's.
# Notes: specs/mia/amendments/A-367-note.md.
#   bash tools/apply_amendment_a367.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a367.sh --do       install and run the check; commit afterwards as "docs: IF-410 v3, the source of not_logged_in (A-367)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-367
copy $A/contracts/IF-410-access-check.md contracts/IF-410-access-check.md
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== tests/acceptance/contract/test_if_410_access_check.py (expected: as before the amendment: 6 tests, OK, with 3 skipped if A-364 is not installed)"; "$PY" tests/acceptance/contract/test_if_410_access_check.py 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
