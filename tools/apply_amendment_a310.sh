#!/usr/bin/env bash
# Amendment A-310 (G-V4.BUILDER, 2026-12-05, D-948, Verify finding V-12): the second skill file context_build_full.md (D-947) makes 17 skills. TC-RUN-040
# counts them (SKILL_COUNT 17), TC-GTB-052 and TC-WFM-186 skip the skills the oracle never had (ADDED_SINCE_ORACLE gets context_build_full.md), TC-WFM-216
# counts the skills of the folder instead of a fixed 15. Files: tests/helpers/rules_graphs.py, tests/acceptance/test_migration_writers.py.
# Drafts in specs/mia/amendments/A-310/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a310.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a310.sh --do      install and run the four tests
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-310

copy "$A/tests/helpers/rules_graphs.py" tests/helpers/rules_graphs.py
copy "$A/tests/acceptance/test_migration_writers.py" tests/acceptance/test_migration_writers.py
finish

echo
echo "== TC-RUN-040, TC-GTB-052, TC-WFM-186, TC-WFM-216"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in test_rules_measures test_graph_loader test_run_graph_order test_migration_writers; do
    printf '%-58s ' "tests/acceptance/$f.py"; "$PY" tests/acceptance/$f.py 2>&1 | tail -1
done
