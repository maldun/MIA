#!/usr/bin/env bash
# Amendment A-229 (G-V4.CONTEXT T-02 finding, D-653, 2026-11-29): graph_tables.py and graph_rules.py join the module boundary of REQ-RUN-047
# (graph_run.py, graph_rule_set.py), with jsonschema and referencing; TC-RUN-049 reads the four modules.
# Drafts in specs/mia/amendments/A-229/, note specs/mia/amendments/A-229-note.md. Install only with the note's box ticked.
# INSTALL IT ON THE LINE OF WORK goal/v4.context.
#   bash tools/apply_amendment_a229.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a229.sh --do      install and run the check; commit afterwards as "plan: A-229 installed (graph tables in the run's boundary)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-229

copy "$A/tests/acceptance/test_run_graph_order.py" tests/acceptance/test_run_graph_order.py
copy "$A/goals/G-V4.GRAPHAPI.RUN/requirements.md" specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md
copy "$A/goals/G-V4.GRAPHAPI.RUN/test-spec.md" specs/mia/goals/G-V4.GRAPHAPI.RUN/test-spec.md
finish

echo
echo "== TC-RUN-049 and the order checks (green with T-02)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_run_graph_order.py 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)' | sed -E 's/ \(__main__[^)]*\)//'
