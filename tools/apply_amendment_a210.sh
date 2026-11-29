#!/usr/bin/env bash
# Amendment A-210 (G-V4.EDIT with CONTEXT's part A-226; D-471 (2), D-602, D-605, D-611 to D-613, agreed by VIEW, REPLAY, CONTEXT and EDITPLUS
# in D-612): IF-104 v3, the editor's routes `kinds`, `toolbox`, `copy-step`, the header of a context graph in the graph body, the entry
# `change_header` and the refusals of a kind the editor cannot change. A joint amendment at G-V4 (IF-104 is frozen there, D-368).
# Installs only the contract text from specs/mia/amendments/A-210/; v1 and v2 inside it are unchanged except the "Not in v2" line (two
# routes now "added in v3") and the version history. The v3 mocks and suites come with EDIT's red tests (step 4), so no suite runs here.
#   bash tools/apply_amendment_a210.sh            show the diff (changes nothing); --report for the readable form
#   bash tools/apply_amendment_a210.sh --do       install; commit afterwards as "plan: A-210 installed (owner): IF-104 v3 contract"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
D=specs/mia/amendments/A-210
C=contracts/IF-104-graph-api.md

# guard: the v2 and v1 text of the draft must equal the installed one, apart from the two lines A-210 changes on purpose
expected='^(Routes of the prototype that later subgoals add|\| v3 \|)'
stray=$(diff <(sed -n '/^# v2/,$p' "$D/IF-104-graph-api.md") <(sed -n '/^# v2/,$p' "$C") | grep -E '^[<>]' | sed 's/^[<>] //' | grep -vE "$expected" || true)
if [ -n "$stray" ]; then
    echo "STOP: the draft changes v1 or v2 text beyond the 'Not in v2' line and the history row:"; printf '%s\n' "$stray" | head -20; exit 1
fi
if grep -qi 'draft' <(sed -n '1p;/^| v3 |/p' "$D/IF-104-graph-api.md"); then echo "STOP: the draft's title or v3 history row still says draft"; exit 1; fi
echo "guard: v1 and v2 unchanged apart from the 'Not in v2' line and the v3 history row"

amendment_args "$@"
copy $D/IF-104-graph-api.md $C
finish
[ "$do_it" = 1 ] && echo && echo "next: git add $C && git commit -m \"plan: A-210 installed (owner): IF-104 v3 contract\""
exit 0
