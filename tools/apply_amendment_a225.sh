#!/usr/bin/env bash
# Amendment A-225 (G-V4.CONTEXT, 2026-11-28; joint amendment of IF-301 agreed by VIEW, EDIT, CONTEXT and the run, D-637, D-642 to D-644): IF-301 v6,
# the header of a context graph (categories, relations, budget), the field language (fields_to_schema, category_schemas), the eight rules of the
# context kind, toolbox_id not empty (D-632 to D-634, D-639). The contract suite gets TC-IF-301-41 to 46 (golden 37 to 42) in a file of its own, run
# against the new mock and the real modules. Also installed: the red backend tests of CONTEXT (TC-GTB-055 to 069, TC-WFM-189 to 191), their helper
# context_graphs.py (ctx.lookup and ctx.other of prototype round 06 at 079eb7e9, TR-CONTEXT-002; the generator of TR-CONTEXT-003 with its counts),
# and the five protected files whose context rule list or fixture changes with REQ-GTB-035 and REQ-WFM-156 (TR-CONTEXT-008).
# A-227 (D-649, drafted 2026-11-28): the older context fixtures get the header, relations and source notes of IF-301 v6, so the protected checks of
# CORE, RULES, TRANSFER and VIEW keep the eight rules: tests/fixtures/graphs/context.cp13.json (with its generator tools/make_core_fixtures.py),
# ctx.small of tests/fixtures/graph_view/graphs.json, and the context graphs written in test_core_context_and_history.py, test_core_both_stores.py
# and test_rules_save.py (specs/mia/amendments/A-227-note.md; TR-CONTEXT-008 widened). Install only with A-227 and TR-CONTEXT-008 approved.
# The free unit test tests/test_graph_rule_set.py changes in T-02, not here. The page and API red tests (part 2) come with a later script.
# Drafts in specs/mia/amendments/A-225/.
# INSTALL IT ON THE LINE OF WORK goal/v4.context.
#   bash tools/apply_amendment_a225.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a225.sh --do      install and run the checks; commit afterwards as "plan: A-225 and A-227 installed (red tests of CONTEXT, backend)"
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
# A-227
copy "$A/tests/fixtures/graphs/context.cp13.json" tests/fixtures/graphs/context.cp13.json
copy "$A/tools/make_core_fixtures.py" tools/make_core_fixtures.py
copy "$A/tests/fixtures/graph_view/graphs.json" tests/fixtures/graph_view/graphs.json
copy "$A/tests/acceptance/test_core_both_stores.py" tests/acceptance/test_core_both_stores.py
copy "$A/tests/acceptance/test_rules_save.py" tests/acceptance/test_rules_save.py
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
echo
echo "== A-227: the generator gives the installed fixtures; the checks fed by the older context fixtures"
echo "   (green except the exact read-backs of context.cp13 until T-03 keeps the header: test_core_save 28 subtests, TC-WFM-177 2; TC-WFM-174 as above)"
"$PY" tools/make_core_fixtures.py --check
for f in tests/acceptance/test_core_save.py tests/acceptance/test_core_both_stores.py tests/acceptance/test_rules_save.py \
         tests/acceptance/test_transfer_backend.py tests/acceptance/test_transfer_interrupt.py tests/acceptance/test_transfer_move.py \
         tests/acceptance/test_transfer_sets.py tests/acceptance/test_transfer_sync.py tests/acceptance/test_view_backend.py; do
    printf '%-62s ' "$f"; "$PY" "$f" 2>&1 | grep -E '^(OK|FAILED)' | tail -1
done
printf '%-62s ' "tests/acceptance/graph_view_page.test.mjs"; node --test tests/acceptance/graph_view_page.test.mjs 2>&1 | grep -E '^# (pass|fail)' | tr '\n' ' '; echo
