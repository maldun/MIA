#!/usr/bin/env bash
# Amendment A-306 (G-V4.BUILDER, 2026-12-01, D-945 (1), Verify finding V-1): equality of the real model's replies with the oracle's is dropped.
# REQ-CGB-028 (equality only on the same scripted replies, TC-CGB-052), REQ-CGB-029 (quality of the shipped path on a new owner-marked sample, TC-CGB-054),
# TC-CGB-024 (a regression log, not gating), TR-BUILDER-004 and 005. No protected test file changes. See specs/mia/amendments/A-306-note.md.
# Drafts in specs/mia/amendments/A-306/. INSTALL IT ON THE LINE OF WORK goal/v4.builder, before A-308 (A-308's drafts contain these).
#   bash tools/apply_amendment_a306.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a306.sh --do      install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-306
G=specs/mia/goals/G-V4.BUILDER

copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/$G/test-requirements.md" $G/test-requirements.md
finish
