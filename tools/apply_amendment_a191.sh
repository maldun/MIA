#!/usr/bin/env bash
# Amendment A-191 (G-V4.GRAPHAPI.RUN before Verify, 2026-11-28, D-488): REQ-RUN-048 (a run with a variant pipeline given by the caller runs that
# pipeline as before, without reading the store) with TC-RUN-050. The code of T-03 already does it; the check is green at install.
# Also the deferral records TD-96, TD-97 (D-488) and TD-98 (D-489) in specs/mia/deferred.md (protected).
# Drafts in specs/mia/amendments/A-191/, note specs/mia/amendments/A-191-note.md.
# INSTALL IT ON THE LINE OF WORK goal/v4.graphapi.run.
#   bash tools/apply_amendment_a191.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a191.sh --do      install and run the checks; commit afterwards as "plan: A-191 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-191
G=specs/mia/goals/G-V4.GRAPHAPI.RUN

copy "$A/tests/acceptance/test_stored_graph_run.py" tests/acceptance/test_stored_graph_run.py
copy "$A/requirements.md" "$G/requirements.md"
copy "$A/test-spec.md" "$G/test-spec.md"
copy "$A/test-requirements.md" "$G/test-requirements.md"
copy "$A/deferred.md" specs/mia/deferred.md
finish

echo
echo "== expected: every test of the file green, TC-RUN-050 included"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_stored_graph_run.py 2>&1 | grep -E '^(FAIL|ERROR):|^OK|^FAILED'
