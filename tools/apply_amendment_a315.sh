#!/usr/bin/env bash
# Amendment A-315 (G-V4.BUILDER, 2026-12-05, D-950, the owner: "extend A-314 for connections"): new REQ-GA-211 (Draft): the detail panel of a connection from a build
# shows its document, passages, the original relation and the changed passages as an item's panel does; TC-GA-212; the page note. Files: requirements.md,
# test-spec.md, page-interface-note.md. No protected test or mock changes (the JS test is written in Implement, unprotected, as TC-GA-211).
# Drafts in specs/mia/amendments/A-315/, built on the installed A-314: INSTALL A-314 FIRST (--do refuses otherwise).
#   bash tools/apply_amendment_a315.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a315.sh --do      install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-315
G=specs/mia/goals/G-V4.BUILDER

if [ "$do_it" = 1 ] && ! grep -q "^### REQ-GA-210" $G/requirements.md; then
    echo "A-314 is not installed yet: run  bash tools/apply_amendment_a314.sh --do  first (A-315's drafts contain A-314's changes)"; exit 2
fi
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/$G/page-interface-note.md" $G/page-interface-note.md
finish
