#!/usr/bin/env bash
# Amendment A-300 (G-V4.BUILDER, 2026-12-01, T-04, D-888): the 16th converted skill, context_build.md. TC-RUN-040 counts the skills (15), TC-GTB-052 and
# TC-WFM-186 compare every converted skill with an oracle recorded at goal/v4, which has no answer for a skill added later. Changes: SKILL_COUNT 16 and
# ADDED_SINCE_ORACLE in tests/helpers/rules_graphs.py; the two oracle comparisons skip those skills. Nothing else of the three tests changes.
# Drafts in specs/mia/amendments/A-300/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a300.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a300.sh --do      install and run the three tests
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-300

copy "$A/tests/helpers/rules_graphs.py" tests/helpers/rules_graphs.py
copy "$A/tests/acceptance/test_graph_loader.py" tests/acceptance/test_graph_loader.py
copy "$A/tests/acceptance/test_run_graph_order.py" tests/acceptance/test_run_graph_order.py
finish

echo
echo "== TC-RUN-040, TC-GTB-052, TC-WFM-186"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in test_rules_measures test_graph_loader test_run_graph_order; do
    printf '%-58s ' "tests/acceptance/$f.py"; "$PY" tests/acceptance/$f.py 2>&1 | tail -1
done
