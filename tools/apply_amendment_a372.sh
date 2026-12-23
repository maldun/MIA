#!/usr/bin/env bash
# Amendment A-372 (G-V4.KOKORO): records the owner's decisions of 2026-12-19 to 23 (D-1025 to D-1031) and the DEP-6 commit in plan.md.
# decomposition.yaml is not changed: the entries for IF-406 to 411 wait for KOKORO.REPO (D-1031). No code, test or configuration changes.
#   bash tools/apply_amendment_a372.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a372.sh --do       install; commit afterwards as "plan: A-372 KOKORO decision records and DEP-6 commit"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-372
copy $A/specs/mia/review-log.md specs/mia/review-log.md
copy $A/specs/mia/goals/G-V4.KOKORO/plan.md specs/mia/goals/G-V4.KOKORO/plan.md
finish
