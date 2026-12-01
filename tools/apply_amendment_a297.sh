#!/usr/bin/env bash
# Amendment A-297 (G-V4.BUILDER, 2026-12-01): TC-CGB-052 gains an edge case. T-02's planted defect "the name check against the chunk instead
# of the document" (TR-BUILDER-009) was caught by no check: every scripted quote lies in its own chunk. The edge case lets chunk 2's reply
# quote a sentence of chunk 1; option_df accepts it, a builder that checks against the chunk refuses it.
# Drafts in specs/mia/amendments/A-297/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a297.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a297.sh --do      install and run test_builder_steps.py
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-297

copy "$A/tests/acceptance/test_builder_steps.py" tests/acceptance/test_builder_steps.py
copy "$A/specs/mia/goals/G-V4.BUILDER/test-spec.md" specs/mia/goals/G-V4.BUILDER/test-spec.md
finish

echo
echo "== test_builder_steps.py (TC-CGB-012 stays red until T-03)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_builder_steps.py 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED"
