#!/usr/bin/env bash
# Amendment A-314 (G-V4.BUILDER, 2026-12-05, D-948, the owner: "the editor shows changed passages too"): the saved mark holds `passage_match` (IF-106 v1),
# new REQ-GA-210 (Draft): the detail panel shows `changed` and the differing characters beside a changed passage; TC-GA-211; the page hook in
# page-interface-note.md. Files: requirements.md, test-spec.md, page-interface-note.md, contracts/IF-106-builder-routes.md (v1), the IF-106 mocks (Python
# and JS: the mark and the records carry the field) and the IF-106 contract suite (the saved mark holds the proposal's list).
# Drafts in specs/mia/amendments/A-314/, built on A-312's drafts (which are built on A-313's and A-311's): INSTALL A-312 FIRST (--do refuses otherwise).
# The real side of the IF-106 contract goes RED until Implement (the route's saved marks), as does nothing else.
#   bash tools/apply_amendment_a314.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a314.sh --do      install and run the IF-106 contract suite and the builder page tests
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-314
G=specs/mia/goals/G-V4.BUILDER

if [ "$do_it" = 1 ] && ! grep -q "^### REQ-CGB-049" $G/requirements.md; then
    echo "A-312 is not installed yet: run  bash tools/apply_amendment_a312.sh --do  first (A-314's drafts contain A-312's changes)"; exit 2
fi
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/$G/page-interface-note.md" $G/page-interface-note.md
copy "$A/contracts/IF-106-builder-routes.md" contracts/IF-106-builder-routes.md
copy "$A/tests/helpers/mocks/if_106_builder_routes.py" tests/helpers/mocks/if_106_builder_routes.py
copy "$A/tests/helpers/mocks/if_106_builder_routes.mjs" tests/helpers/mocks/if_106_builder_routes.mjs
copy "$A/tests/acceptance/contract/test_if_106_builder_routes.py" tests/acceptance/contract/test_if_106_builder_routes.py
finish

echo
echo "== TC-IF-106-01 to 07 (stub side), the builder page tests"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/contract/test_if_106_builder_routes.py 2>&1 | tail -1
node --test tests/acceptance/builder_edit_page.test.mjs tests/acceptance/builder_edit_connections.test.mjs 2>&1 | grep -E "^# (pass|fail)"
