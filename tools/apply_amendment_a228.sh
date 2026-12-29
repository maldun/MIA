#!/usr/bin/env bash
# Amendment A-228 (G-V4.CONTEXT T-01 finding Q-1, D-652, 2026-11-29): a field list that contradicts itself is not in the field language of IF-301 v6
# (a path through another field, a name given twice or `type`, `options` not a list, `above` not a finite number, `need_one_of` not a list).
# The contract text (field language, golden 38, decision 22, history), the v6 mock and golden 38's check (TC-IF-301-42, both sides).
# Drafts in specs/mia/amendments/A-228/, note specs/mia/amendments/A-228-note.md. Install only with the note's box ticked.
# INSTALL IT ON THE LINE OF WORK goal/v4.context.
#   bash tools/apply_amendment_a228.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a228.sh --do      install and run the checks; commit afterwards as "plan: A-228 installed (contradictory field lists)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-228

copy "$A/IF-301-graph-tables.md" contracts/IF-301-graph-tables.md
copy "$A/tests/helpers/mocks/if_301_graph_tables_v6.py" tests/helpers/mocks/if_301_graph_tables_v6.py
copy "$A/tests/acceptance/contract/test_if_301_v6_context.py" tests/acceptance/contract/test_if_301_v6_context.py
finish

echo
echo "== golden 38 on both sides (green); golden 39 to 41 stay red on the real side until T-02"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/contract/test_if_301_v6_context.py 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)' | sed -E 's/ \(__main__[^)]*\)//'
