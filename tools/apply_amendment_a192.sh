#!/usr/bin/env bash
# Amendment A-192 (G-V4.GRAPHAPI.RUN after the first Verify, 2026-11-28, D-491 to D-493):
#   V-2 (D-491): TC-RUN-050 also saves the variant's own graph (verify.jury@1, research.baseline@1) and counts graph_versions as a read;
#                TR-RUN-007 names the defect "guard `and not pipeline` removed from core.py".
#   V-3 (D-492): TR-RUN-009, for the eval runs of TC-WFM-110 to 114 the run header `stored_graph` and the `converted` guard are the evidence of the read.
#   V-4 (D-493): TD-99 in specs/mia/deferred.md (a storage error other than not_found in Core._stored_graph), target decided in SWITCH beside TD-96.
# No code change: TC-RUN-050 is green at install and fails with the guard removed (checked on a scratch copy, 2026-11-28).
# Drafts in specs/mia/amendments/A-192/, note specs/mia/amendments/A-192-note.md.
# INSTALL IT ON THE LINE OF WORK goal/v4.graphapi.run.
#   bash tools/apply_amendment_a192.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a192.sh --do      install and run the checks; commit afterwards as "plan: A-192 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-192
G=specs/mia/goals/G-V4.GRAPHAPI.RUN

copy "$A/tests/acceptance/test_stored_graph_run.py" tests/acceptance/test_stored_graph_run.py
copy "$A/test-spec.md" "$G/test-spec.md"
copy "$A/test-requirements.md" "$G/test-requirements.md"
copy "$A/deferred.md" specs/mia/deferred.md
finish

echo
echo "== expected: every test of the file green, TC-RUN-050 included"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_stored_graph_run.py 2>&1 | grep -E '^(FAIL|ERROR):|^OK|^FAILED'
