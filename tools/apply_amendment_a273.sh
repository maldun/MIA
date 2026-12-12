#!/usr/bin/env bash
# Amendment A-273 (G-V4.EDITPLUS; specs/mia/amendments/A-273-note.md): TC-GA-156 enables its fake clock before the page is opened and Keep refused,
# so a timer armed at start or at the 503 is a fake timer that clock.tick(60_000) fires (TR-EDITPLUS-011):
#   tests/acceptance/graph_editplus_page.test.mjs    TC-GA-156
# Every other line of the file stays as it is. Staged copy: specs/mia/amendments/A-273/<path>.
#   bash tools/apply_amendment_a273.sh             look: show the diff of the file (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a273.sh --checks    run the checks on a scratch copy of HEAD with the draft installed (changes nothing here)
#   bash tools/apply_amendment_a273.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-273
FILES="tests/acceptance/graph_editplus_page.test.mjs"
DEFECTS=specs/mia/goals/G-V4.EDITPLUS/defects/T-06.json
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}

if [ "${1:-}" = "--checks" ]; then
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/a273-checks-XXXXXX")
    trap 'rm -rf "$scratch"' EXIT
    git archive HEAD | tar -x -C "$scratch"
    for f in $FILES; do cp "$A/$f" "$scratch/$f"; done
    echo "scratch copy of HEAD with the draft installed: $scratch (removed at the end)"
    cd "$scratch"
    echo "-- unplanted: the whole file"
    node --test tests/acceptance/graph_editplus_page.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)" || true
    echo "-- planted: only 'route 2 asked by a timer' (must be CAUGHT by TC-GA-156)"
    "$PY" -I - "$OLDPWD/$DEFECTS" > "$scratch/one-defect.json" <<'P'
import json, sys
print(json.dumps([d for d in json.load(open(sys.argv[1])) if d["name"].startswith("route 2 asked by a timer")]))
P
    "$PY" tools/plant_defects.py "$scratch/one-defect.json" --root "$scratch" --python "$PY" || true
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
