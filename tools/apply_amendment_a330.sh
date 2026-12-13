#!/usr/bin/env bash
# Amendment A-330 (G-V4.REVIEWCTX; specs/mia/amendments/A-330-note.md): the test requirements of the subgoal, a new file (TR-RCX-001 to TR-RCX-010):
#   specs/mia/goals/G-V4.REVIEWCTX/test-requirements.md
# Staged copy: specs/mia/amendments/A-330/<path>.
#   bash tools/apply_amendment_a330.sh             look: shows that the file is missing (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a330.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-330
FILES="specs/mia/goals/G-V4.REVIEWCTX/test-requirements.md"

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
