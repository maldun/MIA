#!/usr/bin/env bash
# Amendment A-333 (G-V4.REVIEWCTX; specs/mia/amendments/A-333-note.md): three more protected acceptance tests follow the new skill versions:
#   tests/acceptance/contract/test_if_301_v5_load.py (golden 32 of review_full)
#   tests/acceptance/test_run_graph_order.py     (order of the five changed skills)
#   tests/acceptance/test_stored_graph_run.py    (TC-RUN-045 and TC-RUN-050 for research)
# Staged copy: specs/mia/amendments/A-333/<path>.
#   bash tools/apply_amendment_a333.sh             look: shows the differences (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a333.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-333
FILES="tests/acceptance/contract/test_if_301_v5_load.py tests/acceptance/test_run_graph_order.py tests/acceptance/test_stored_graph_run.py"

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
