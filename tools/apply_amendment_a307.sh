#!/usr/bin/env bash
# Amendment A-307 (G-V4.BUILDER, 2026-12-01, D-945 (3), Verify finding V-3): REQ-WFM-060 and TC-WFM-060 made general (every skill in skills/ names its form and carries
# an equivalence record or a reason; no count of 15, no lists of six and nine). Changed: the protected tests/acceptance/test_skill_conversion.py (class
# RecordOfTheCheck: three tests; red on the planted skill until Implement changes skill_converter.conversion_records), and the node files of N-2.3
# (requirements.md: REQ-WFM-060; test-spec.md: TC-WFM-060). See specs/mia/amendments/A-307-note.md.
# Drafts in specs/mia/amendments/A-307/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a307.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a307.sh --do      install and run the three tests (one is red until Implement)
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-307
N=specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management

copy "$A/tests/acceptance/test_skill_conversion.py" tests/acceptance/test_skill_conversion.py
copy "$A/$N/requirements.md" $N/requirements.md
copy "$A/$N/test-spec.md" $N/test-spec.md
finish

echo
echo "== TC-WFM-060: the planted skill is named only after Implement (red before)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_skill_conversion.py RecordOfTheCheck 2>&1 | tail -3
