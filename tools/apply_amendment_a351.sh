#!/usr/bin/env bash
# Amendment A-351 (G-V4.KOKORO, before T-00): the OC-1 references at the cut and their checks TC-KOK-010, 011, 017 (REQ-KOK-040, 041, 044, HR-015;
# TR-KOKORO-008 to 010). New files only; nothing installed changes. Notes: specs/mia/amendments/A-351-note.md.
# The references are recorded by tools/record_kokoro_references.py at the cut; the living store's copy ~/mia-kokoro-ref/live-store.tar must exist.
#   bash tools/apply_amendment_a351.sh            show the files (changes nothing)
#   bash tools/apply_amendment_a351.sh --do       install and run the checks; commit afterwards as "test: OC-1 references at the cut and their checks (A-351)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-351
[ "$do_it" = 1 ] && mkdir -p tests/helpers/kokoro_refs
copy $A/tests/helpers/kokoro_corpus.py tests/helpers/kokoro_corpus.py
copy $A/tests/helpers/kokoro_refs/references.json tests/helpers/kokoro_refs/references.json
copy $A/tests/helpers/kokoro_refs/golden-store.tar tests/helpers/kokoro_refs/golden-store.tar
copy $A/tests/acceptance/kokoro/test_kokoro_references.py tests/acceptance/kokoro/test_kokoro_references.py
finish

echo
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
echo "== the new checks (expected: green at the cut, about 30 s; they must stay green after every task of SEAMS and FOLDER)"
f=tests/acceptance/kokoro/test_kokoro_references.py
printf "%s: " "$f"; "$PY" "$f" 2>&1 | tail -1
"$PY" "$f" 2>&1 | grep "^AssertionError" | sort -u | sed 's/^/    /'
