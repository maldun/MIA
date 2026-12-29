#!/usr/bin/env bash
# Amendment A-293 (G-V4.BUILDER, 2026-11-29): the red tests of part 2, backend (D-877). test_builder_workflow.py (TC-CGB-001 to 004: the
# skill context_build, its pipeline context.build, stored and run by Core from a throw-away store on the scripted model of F-1) and
# test_builder_route.py (TC-API-090 to 095: the build route on the real provider with a `build` that answers the IF-107 stub's record;
# the saved form needs CONTEXT's header and runs once CONTEXT is merged). The stub `create_app(..., build=None)` is committed on the line.
# Part 3 (A-294, after CONTEXT's merge): the editor (TC-GA-200 to 208) and the read stage in a workflow (TC-CGB-050).
# Drafts in specs/mia/amendments/A-293/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a293.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a293.sh --do      install and run the two files (expected red, TC-API-094 green); commit as "test: G-V4.BUILDER acceptance tests part 2 (red)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-293

copy "$A/tests/acceptance/test_builder_workflow.py" tests/acceptance/test_builder_workflow.py
copy "$A/tests/acceptance/test_builder_route.py" tests/acceptance/test_builder_route.py
finish

echo
echo "== part 2 (expected: red by assertion; TC-API-094 green)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/test_builder_workflow.py tests/acceptance/test_builder_route.py; do
    printf '%-48s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
