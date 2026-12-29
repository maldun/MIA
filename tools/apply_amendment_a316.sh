#!/usr/bin/env bash
# Amendment A-316 (G-V4.BUILDER, 2026-12-05, D-951, the owner's answers to V-18 to V-20 of the re-Verify): wording only, no protected test file changes.
# REQ-CGB-050 names the read timeout and the run log's word `error`; REQ-CGB-048 and IF-107 v1 state the stretch rule; TC-CGB-059 (five errors, `error`),
# TC-CGB-060 (the real route), TC-GA-211 and 212 (level `js`, their values as written). Files: requirements.md, test-spec.md, contracts/IF-107-builder-result.md.
# Drafts in specs/mia/amendments/A-316/, built on the installed A-315.
#   bash tools/apply_amendment_a316.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a316.sh --do      install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-316
G=specs/mia/goals/G-V4.BUILDER

if [ "$do_it" = 1 ] && ! grep -q "^### REQ-GA-211" $G/requirements.md; then
    echo "A-315 is not installed yet: run  bash tools/apply_amendment_a315.sh --do  first"; exit 2
fi
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/contracts/IF-107-builder-result.md" contracts/IF-107-builder-result.md
finish
