#!/usr/bin/env bash
# Amendment A-213 (G-V4.EDIT, D-680 to D-682; specs/mia/amendments/A-213-note.md): EDIT's page checks TC-GA-074 (one check when Edit starts,
# REQ-GA-090) and TC-GA-075 (the status bar's edit state, REQ-GA-017 changed); IF-104 v3's interpretation of an editor's `change_header` entry
# and of the first header field named, with golden 15 / TC-IF-104-32 extended and both v3 mocks following it; TR-EDIT-001, 004 and 007 (the
# exceptions); deferral TD-100 (D-680). Installs the drafts from specs/mia/amendments/A-213/.
#   bash tools/apply_amendment_a213.sh            show the diff (changes nothing); --report for the readable form
#   bash tools/apply_amendment_a213.sh --do       install, then run the changed checks; commit afterwards as "plan: A-213 installed (owner)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
D=specs/mia/amendments/A-213
copy $D/contracts/IF-104-graph-api.md contracts/IF-104-graph-api.md
copy $D/tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.py
copy $D/tests/helpers/mocks/if_104_v3_graph_api.mjs tests/helpers/mocks/if_104_v3_graph_api.mjs
copy $D/tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.py
copy $D/tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
copy $D/tests/acceptance/graph_edit_page.test.mjs tests/acceptance/graph_edit_page.test.mjs
copy $D/specs/mia/goals/G-V4.EDIT/test-requirements.md specs/mia/goals/G-V4.EDIT/test-requirements.md
copy $D/specs/mia/deferred.md specs/mia/deferred.md
finish

echo
echo "== IF-104 v3 suite (expected: all green on the mock, files and PostgreSQL; PostgreSQL skips with the reason where podman or the image is missing)"
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/contract/test_if_104_v3_graph_api.py 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED|Ran )|skipped" || true
node --test tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail|skipped)" || true
echo
echo "== EDIT's page checks (expected before T-08: TC-GA-074 and TC-GA-075 red, the other 11 green)"
node --test tests/acceptance/graph_edit_page.test.mjs 2>&1 | grep -E "^not ok|^# (pass|fail)" || true
