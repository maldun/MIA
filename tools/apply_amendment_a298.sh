#!/usr/bin/env bash
# Amendment A-298 (G-V4.BUILDER, 2026-12-01): one fixed warm-up request before the first chunk (REQ-CGB-044, D-885). The first request after a
# model load gives other wording than every later one (D-884); with the warm-up, cold and warm runs of the definitions step were equal on the
# 13 sample documents. Changes: TC-CGB-053 (new), TC-CGB-017 (edge) and TC-CGB-026 do not count the warm-up (builder_fixtures.is_warmup),
# TC-CGB-024 warms the model before each case, TR-BUILDER-004 names it, builder_common documents warm_up, test-spec.md has TC-CGB-053.
# Drafts in specs/mia/amendments/A-298/. INSTALL IT ON THE LINE OF WORK goal/v4.builder, BEFORE A-299 (A-299 builds on its test-spec.md and test_builder_limits.py).
#   bash tools/apply_amendment_a298.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a298.sh --do      install and run the builder's tests
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-298
G=specs/mia/goals/G-V4.BUILDER

copy "$A/tests/helpers/builder_fixtures.py" tests/helpers/builder_fixtures.py
for f in builder_common test_builder_checks test_builder_limits test_builder_steps test_builder_equivalence; do
    copy "$A/tests/acceptance/$f.py" tests/acceptance/$f.py
done
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/$G/test-requirements.md" $G/test-requirements.md
finish

echo
echo "== the builder's tests (TC-CGB-020 stays red until T-04, TC-CGB-023 until A-299, TC-CGB-044 and 045 until T-05)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/test_context_builder.py tests/acceptance/test_builder_checks.py tests/acceptance/test_builder_steps.py tests/acceptance/test_builder_limits.py tests/acceptance/test_builder_equivalence.py; do
    printf '%-58s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
