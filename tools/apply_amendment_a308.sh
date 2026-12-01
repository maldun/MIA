#!/usr/bin/env bash
# Amendment A-308 (G-V4.BUILDER, 2026-12-01, D-945 (5), (6), Verify findings V-8 and V-7): REQ-GA-207 (the `proposed` part and the control show for a marked
# connection too), REQ-CGB-036 (characters / 4 rounded up), REQ-CGB-007 (the ending compared without case); new TC-GA-210, TC-CGB-055, TC-CGB-056.
# No protected test file changes; the tests are written in Implement. See specs/mia/amendments/A-308-note.md.
# Drafts in specs/mia/amendments/A-308/ are built on A-306's drafts of the same three files: INSTALL A-306 FIRST (--do refuses otherwise).
#   bash tools/apply_amendment_a308.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a308.sh --do      install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-308
G=specs/mia/goals/G-V4.BUILDER

if [ "$do_it" = 1 ] && ! grep -q "^### REQ-CGB-029 – The quality of the shipped path" $G/requirements.md; then
    echo "A-306 is not installed yet: run  bash tools/apply_amendment_a306.sh --do  first (A-308's drafts contain A-306's changes)"; exit 2
fi
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/$G/test-requirements.md" $G/test-requirements.md
finish
