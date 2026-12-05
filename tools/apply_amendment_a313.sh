#!/usr/bin/env bash
# Amendment A-313 (G-V4.BUILDER, 2026-12-05, D-948, Verify finding V-15): a dropped connection to the model server is no `bad_reply`; the builder run ends
# failed and saves nothing. New REQ-CGB-050 (Draft); TC-CGB-059 and TC-CGB-060 in the test spec (the tests are written in Implement, test first).
# No protected test file changes. Drafts in specs/mia/amendments/A-313/, built on the installed requirements.md and test-spec.md.
#   bash tools/apply_amendment_a313.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a313.sh --do      install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-313
G=specs/mia/goals/G-V4.BUILDER

copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
finish
