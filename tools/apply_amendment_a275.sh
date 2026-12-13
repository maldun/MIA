#!/usr/bin/env bash
# Amendment A-275 (G-V4.EDITPLUS; specs/mia/amendments/A-275-note.md): SMOKE-EDITPLUS-002 runs against the https front of the living MVP
# (https://localhost:8687, where the editor page /graph/ is served) and accepts that front's own local-CA certificate for local hosts, in the
# store call and in Firefox, as smoke_edit.py and smoke_replay.py do (TR-EDITPLUS-009):
#   tests/smoke/smoke_editplus_mvp.py
# Every other line of the file stays as it is. Staged copy: specs/mia/amendments/A-275/<path>.
#   bash tools/apply_amendment_a275.sh             look: show the diff of the file (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a275.sh --checks    compile the draft and look at the living MVP without a session (changes nothing, needs no cookie)
#   bash tools/apply_amendment_a275.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-275
FILES="tests/smoke/smoke_editplus_mvp.py"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}

if [ "${1:-}" = "--checks" ]; then
    for f in $FILES; do "$PY" -m py_compile "$A/$f" && echo "compiles: $A/$f"; done
    echo "-- without the cookie the draft says it cannot run (exit 2):"
    env -u MIA_SMOKE_OWNER_COOKIE "$PY" "$A/tests/smoke/smoke_editplus_mvp.py" --image none --live-volume none || echo "exit $?"
    echo "-- the page is served by the https front, not by port 8686 (HTTP status without a session):"
    printf '   https://localhost:8687/graph/  %s\n' "$(curl -sk -o /dev/null -w '%{http_code}' https://localhost:8687/graph/)"
    printf '   http://127.0.0.1:8686/graph/   %s\n' "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8686/graph/)"
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
