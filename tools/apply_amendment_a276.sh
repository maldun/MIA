#!/usr/bin/env bash
# Amendment A-276 (G-V4.EDITPLUS; specs/mia/amendments/A-276-note.md): SMOKE-EDITPLUS-002 expects the three requests the page sends for one Keep and
# one "Save arrangement": route 9, the places right after the Keep (REQ-GA-143), the button's route 11 (TR-EDITPLUS-009):
#   tests/smoke/smoke_editplus_mvp.py
# Every other line of the file stays as it is. Staged copy: specs/mia/amendments/A-276/<path>.
#   bash tools/apply_amendment_a276.sh             look: show the diff of the file (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a276.sh --checks    compile the draft and show the expected requests (changes nothing, needs no cookie)
#   bash tools/apply_amendment_a276.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-276
FILES="tests/smoke/smoke_editplus_mvp.py"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}

if [ "${1:-}" = "--checks" ]; then
    for f in $FILES; do "$PY" -m py_compile "$A/$f" && echo "compiles: $A/$f"; done
    echo "-- without the cookie the draft says it cannot run (exit 2):"
    env -u MIA_SMOKE_OWNER_COOKIE "$PY" "$A/tests/smoke/smoke_editplus_mvp.py" --image none --live-volume none || echo "exit $?"
    echo "-- the expected requests of the draft:"
    grep -n '"PUT", "/api/v2/graphs/cp2.multi' "$A/tests/smoke/smoke_editplus_mvp.py"
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
