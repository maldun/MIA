#!/usr/bin/env bash
# Amendment A-254 (G-V4.REPLAY, Re-Verify 2026-12-06 N-1 and N-2; specs/mia/amendments/A-254-note.md): REQ-GA-135 gets its model lines, TC-GA-112 gets TR items.
# Changes two installed files from specs/mia/amendments/A-254/:
#   specs/mia/architecture.sysml                          (satisfy, allocate and dependency lines of REQ-GA-135)
#   specs/mia/goals/G-V4.REPLAY/test-requirements.md      (PROTECTED; TC-GA-112 in Applies to of TR-REPLAY-001 and TR-REPLAY-007, History lines)
# INSTALL IT ON THE LINE OF WORK goal/v4.replay.
#   bash tools/apply_amendment_a254.sh             look: show the diff (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a254.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-254
G=specs/mia/goals/G-V4.REPLAY
. tools/amendment_lib.sh
amendment_args "$@"
copy "$A/specs/mia/architecture.sysml" specs/mia/architecture.sysml
copy "$A/$G/test-requirements.md" "$G/test-requirements.md"
finish
