#!/usr/bin/env bash
# Amendment A-302 (G-V4.BUILDER, 2026-12-01, T-05, D-941): the wording of the high-level spec and the plan meets the approved requirements.
# HR-007 says "the newest version" as REQ-CGB-034 does (it said "the latest confirmed version"); the template slot is {{context.text}} of the
# read stage's output (HLS key decisions and plan.md T-05; they said {{context}}). No requirement, test or behaviour changes.
# Drafts in specs/mia/amendments/A-302/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a302.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a302.sh --do      install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-302
G=specs/mia/goals/G-V4.BUILDER

copy "$A/$G/high-level-spec.md" $G/high-level-spec.md
copy "$A/$G/plan.md" $G/plan.md
finish
