#!/usr/bin/env bash
# Amendment A-210, part b (G-V4.EDIT Plan step 4, red tests): the IF-104 v3 mocks (Python, JavaScript; they extend the unchanged v2 mocks)
# and EDIT's cases of the v3 contract suites (golden 9, 10, 13, 14, 15; TC-IF-104-28 to 32), from specs/mia/amendments/A-210/.
# The contract text itself came with tools/apply_amendment_a210.sh. Golden 11, 12 (copy) and 16 (context header) are added later by
# G-V4.EDITPLUS and G-V4.CONTEXT.
# The mock cases are green at once; the real cases (files, PostgreSQL) stay red until EDIT builds the routes `kinds`, `toolbox` and the guard.
#   bash tools/apply_amendment_a210b.sh            show the diff (changes nothing); --report for the readable form
#   bash tools/apply_amendment_a210b.sh --do       install, then run both suites; commit afterwards as "plan: A-210 v3 mocks and suites installed (owner)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
D=specs/mia/amendments/A-210
copy $D/tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.py
copy $D/tests/helpers/mocks/if_104_v3_graph_api.mjs tests/helpers/mocks/if_104_v3_graph_api.mjs
copy $D/tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.py
copy $D/tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
finish
[ "$do_it" = 1 ] || exit 0

echo
echo "== the v3 suites (expected: JS 5 pass, 5 skipped; Python 15 tests: 5 mock cases pass, 10 real cases fail (files and PostgreSQL;"
echo "   PostgreSQL skips with a reason where podman, postgres:16 or psycopg 3 is missing) until EDIT builds the v3 routes and the guard)"
node --test tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs 2>&1 | grep -E "^# (pass|fail|skipped)" || true
/home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/contract/test_if_104_v3_graph_api.py 2>&1 | tail -1 || true
echo
echo "next: git add tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs"
echo "      git commit -m \"plan: A-210 v3 mocks and suites installed (owner)\""
