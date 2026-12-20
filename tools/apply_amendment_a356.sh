#!/usr/bin/env bash
# Amendment A-356 (G-V4.KOKORO.SEAMS, T-05): contracts/IF-406-core-setup.md v3: the set-up's parts are public (make_services, open_backend, NoAccess); `build` unchanged.
# Notes: specs/mia/amendments/A-356-note.md.
#   bash tools/apply_amendment_a356.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a356.sh --do       install and run the check; commit afterwards as "docs: IF-406 v3, the set-up's parts are public (A-356)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-356
copy $A/contracts/IF-406-core-setup.md contracts/IF-406-core-setup.md
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    f=tests/acceptance/contract/test_if_406_core_setup.py
    echo "== $f (expected: 8 tests, OK, nothing skipped)"; "$PY" "$f" 2>&1 | grep -E "^(Ran|OK|FAILED)"
fi
