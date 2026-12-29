#!/usr/bin/env bash
# Amendment A-311 (G-V4.BUILDER, 2026-12-05, D-947 (2), D-948): REQ-CGB-037 names the kind `context_read` of the read stage's event in the run's events;
# TC-CGB-050 asserts it (tests/acceptance/test_builder_read_stage.py). The code records it already (common_operations._late).
# Drafts in specs/mia/amendments/A-311/, built on the installed requirements.md and test-spec.md; install it BEFORE A-313 and A-312 (their drafts are stacked on this one).
#   bash tools/apply_amendment_a311.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a311.sh --do      install and run the test
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-311
G=specs/mia/goals/G-V4.BUILDER

copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/tests/acceptance/test_builder_read_stage.py" tests/acceptance/test_builder_read_stage.py
finish

echo
echo "== TC-CGB-050"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_builder_read_stage.py 2>&1 | tail -1
