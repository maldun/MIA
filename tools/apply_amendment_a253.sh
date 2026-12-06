#!/usr/bin/env bash
# Amendment A-253 (G-V4.REPLAY, D-849, Verify F-3; specs/mia/amendments/A-253-note.md): the "confirmed by" line stays while a playback redraws the selection.
# Changes three installed files from specs/mia/amendments/A-253/:
#   specs/mia/goals/G-V4.REPLAY/requirements.md   (new REQ-GA-135, Draft; group row LY)
#   specs/mia/goals/G-V4.REPLAY/test-spec.md      (new TC-GA-112, row and scenario)
#   specs/mia/architecture.sysml                   (requirement def and usage of REQ-GA-135)
# INSTALL IT ON THE LINE OF WORK goal/v4.replay.
#   bash tools/apply_amendment_a253.sh             look: show the diff (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a253.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-253
G=specs/mia/goals/G-V4.REPLAY
. tools/amendment_lib.sh
amendment_args "$@"
copy "$A/$G/requirements.md" "$G/requirements.md"
copy "$A/$G/test-spec.md" "$G/test-spec.md"
copy "$A/specs/mia/architecture.sysml" specs/mia/architecture.sysml
finish
