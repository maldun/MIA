#!/usr/bin/env bash
# Amendment A-331 (G-V4.REVIEWCTX; specs/mia/amendments/A-331-note.md): the red tests of the subgoal, four new files in the protected folders:
#   tests/helpers/reviewctx_fixtures.py
#   tests/acceptance/test_reviewctx_routes.py
#   tests/acceptance/test_reviewctx_editor.py
#   tests/smoke/smoke_reviewctx.py
# Staged copy: specs/mia/amendments/A-331/<path>.
#   bash tools/apply_amendment_a331.sh             look: shows that the files are missing (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a331.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-331
FILES="tests/helpers/reviewctx_fixtures.py tests/acceptance/test_reviewctx_routes.py tests/acceptance/test_reviewctx_editor.py tests/smoke/smoke_reviewctx.py"

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
