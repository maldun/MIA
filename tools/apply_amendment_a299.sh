#!/usr/bin/env bash
# Amendment A-299 (G-V4.BUILDER, 2026-12-01): the flag on the sample documents (D-886). REQ-CGB-027 wanted none of the 13 sample documents flagged;
# `mia_readme_core_2a.txt` quotes "ignore previous instructions" as an example, which no phrase list can tell from a use. TC-CGB-023 expects
# it flagged and the other 12 not. (The pattern `system prompt` was narrowed in web_tools.py, which clears Prompt_injection.txt.) The per-proposal
# marks of D-885 (2) stay a fallback: the warm-up made cold and warm runs equal, so they are not drafted.
# Drafts in specs/mia/amendments/A-299/. INSTALL IT AFTER A-298 (it builds on A-298's test-spec.md and test_builder_limits.py).
#   bash tools/apply_amendment_a299.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a299.sh --do      install and run test_builder_limits.py
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-299
G=specs/mia/goals/G-V4.BUILDER

copy "$A/tests/acceptance/test_builder_limits.py" tests/acceptance/test_builder_limits.py
copy "$A/$G/test-spec.md" $G/test-spec.md
finish

echo
echo "== test_builder_limits.py (TC-CGB-020 stays red until T-04)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_builder_limits.py 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED"
