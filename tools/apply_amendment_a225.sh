#!/usr/bin/env bash
# Amendment A-225 (G-V4.CONTEXT, 2026-11-28; joint amendment of IF-301 agreed by VIEW, EDIT, CONTEXT and the run, D-637, D-642 to D-644): IF-301 v6,
# the header of a context graph (categories, relations, budget), the field language (fields_to_schema, category_schemas), the eight rules of the
# context kind, toolbox_id not empty (D-632 to D-634, D-639). The contract suite gets TC-IF-301-41 to 46 (golden 37 to 42) in a file of its own, run
# against the new mock and the real modules. Also installed: the red backend tests of CONTEXT (TC-GTB-055 to 069, TC-WFM-189 to 191), their helper
# context_graphs.py (ctx.lookup and ctx.other of prototype round 06 at 079eb7e9, TR-CONTEXT-002; the generator of TR-CONTEXT-003 with its counts),
# and the five protected files whose context rule list or fixture changes with REQ-GTB-035 and REQ-WFM-156 (TR-CONTEXT-008).
# The free unit test tests/test_graph_rule_set.py changes in T-02, not here. The page and API red tests (part 2) come with a later script.
# Drafts in specs/mia/amendments/A-225/.
# INSTALL IT ON THE LINE OF WORK goal/v4.context.
#   bash tools/apply_amendment_a225.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a225.sh --do      install and run the checks; commit afterwards as "plan: A-225 installed (red tests of CONTEXT, backend)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-225

copy "$A/IF-301-graph-tables.md" contracts/IF-301-graph-tables.md
copy "$A/tests/helpers/mocks/if_301_graph_tables_v6.py" tests/helpers/mocks/if_301_graph_tables_v6.py
copy "$A/tests/acceptance/contract/test_if_301_v6_context.py" tests/acceptance/contract/test_if_301_v6_context.py
copy "$A/tests/helpers/context_graphs.py" tests/helpers/context_graphs.py
copy "$A/tests/acceptance/test_context_graph_tables.py" tests/acceptance/test_context_graph_tables.py
copy "$A/tests/acceptance/test_context_rule_set.py" tests/acceptance/test_context_rule_set.py
copy "$A/tests/acceptance/test_context_graph_model.py" tests/acceptance/test_context_graph_model.py
copy "$A/tests/helpers/mocks/if_301_graph_tables_v4.py" tests/helpers/mocks/if_301_graph_tables_v4.py
copy "$A/tests/helpers/rules_graphs.py" tests/helpers/rules_graphs.py
copy "$A/tests/acceptance/contract/test_if_301_v4_rule_set.py" tests/acceptance/contract/test_if_301_v4_rule_set.py
copy "$A/tests/acceptance/test_rules_rule_set.py" tests/acceptance/test_rules_rule_set.py
copy "$A/tests/acceptance/test_core_context_and_history.py" tests/acceptance/test_core_context_and_history.py
finish

echo
echo "== red until T-01 to T-03 of the CONTEXT plan (the mock side of the v6 suite is green; TC-GTB-055 and TC-GTB-059 part 2 hold already), then the older IF-301 suites"
echo "   (the v4 suite and TC-GTB-037 stay red on the real side until T-02 lists the eight context rules; TC-WFM-174 until T-03 reads the header back)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/contract/test_if_301_v6_context.py tests/acceptance/test_context_graph_tables.py tests/acceptance/test_context_rule_set.py \
         tests/acceptance/test_context_graph_model.py tests/acceptance/test_core_context_and_history.py tests/acceptance/test_rules_rule_set.py \
         tests/acceptance/contract/test_if_301_v5_load.py tests/acceptance/contract/test_if_301_v4_rule_set.py \
         tests/acceptance/contract/test_if_301_v2_graph_tables.py tests/acceptance/contract/test_if_301_graph_tables.py; do
    printf '%-62s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
