#!/usr/bin/env bash
# Amendment A-296 (G-V4.BUILDER, 2026-11-30): the measured pairs of today in the tests (D-882). Sample A is not reproduced (T-01), so only
# (MP-light, items and relations) is measured: TC-CGB-025, 026 expect it; the checks that are not about the pairs build with both kinds named
# (builder_fixtures.BOTH_MEASURED); TC-CGB-003 checks the record against the code's own pairs; IF-107 rule 4 names the pairs a record is
# made under (no change of shape; the stub's golden records stay made under both kinds).
# Drafts in specs/mia/amendments/A-296/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a296.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a296.sh --do      install and run the builder's tests (red as before) and the two contract suites (green)
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-296

copy "$A/contracts/IF-107-builder-result.md" contracts/IF-107-builder-result.md
copy "$A/tests/helpers/builder_fixtures.py" tests/helpers/builder_fixtures.py
copy "$A/tests/acceptance/test_builder_checks.py" tests/acceptance/test_builder_checks.py
copy "$A/tests/acceptance/test_builder_limits.py" tests/acceptance/test_builder_limits.py
copy "$A/tests/acceptance/test_builder_red_team.py" tests/acceptance/test_builder_red_team.py
copy "$A/tests/acceptance/test_builder_workflow.py" tests/acceptance/test_builder_workflow.py
copy "$A/tests/acceptance/contract/test_if_107_builder_result.py" tests/acceptance/contract/test_if_107_builder_result.py
finish

echo
echo "== the builder's tests (red as before) and the contract suites (green)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/test_builder_*.py tests/acceptance/contract/test_if_106_builder_routes.py tests/acceptance/contract/test_if_107_builder_result.py; do
    printf '%-58s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
