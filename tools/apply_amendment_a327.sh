#!/usr/bin/env bash
# Amendment A-327 (G-V4.KOKORO, Plan step 4): red behaviour checks TC-KOK-003 (the graph web part keeps no accounts, IF-410 v2) and TC-KOK-012 (the trust rules
# for every agent, trusted code switched off, IF-406 v2). New files only; nothing installed changes. Notes: specs/mia/amendments/A-327-note.md.
#   bash tools/apply_amendment_a327.sh            show the files (changes nothing)
#   bash tools/apply_amendment_a327.sh --do       install and run them; commit afterwards as "test: acceptance tests for KOKORO web part and trust checks (red)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-327
copy $A/tests/acceptance/kokoro/test_kokoro_web_part.py tests/acceptance/kokoro/test_kokoro_web_part.py
copy $A/tests/acceptance/kokoro/test_kokoro_trust.py tests/acceptance/kokoro/test_kokoro_trust.py
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the two new checks (expected: red, each naming its missing part: FOLDER T-17 for the web part, SEAMS T-02 for the set-up)"
for f in tests/acceptance/kokoro/test_kokoro_web_part.py tests/acceptance/kokoro/test_kokoro_trust.py; do
    printf "%s: " "$f"; "$PY" "$f" 2>&1 | tail -1
    "$PY" "$f" 2>&1 | grep "^AssertionError" | sort -u | sed 's/^/    /'
done
