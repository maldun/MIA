#!/usr/bin/env bash
# Amendment A-291 (G-V4.BUILDER, 2026-11-29): the interfaces of N-6 with their mocks and contract suites (D-531, D-534, D-536, D-537).
# contracts/IF-106-builder-routes.md v0 (the build route: start, result; proposals saved as items marked proposed; missing categories and
# relation types added to the header; 401/403; refusals) and contracts/IF-107-builder-result.md v0 (the record of a builder run);
# the mocks if_106_builder_routes.py (+ .mjs twin for the editor) and if_107_builder_result.py; the contract suites
# test_if_106_builder_routes.py (TC-IF-106-01 to 07) and test_if_107_builder_result.py (TC-IF-107-01 to 05); contract.py knows both mocks
# and skips the real side until N-2.1 and N-6 are integrated; decomposition.yaml: N-6.2 renamed 'Builder command' (the page is gone,
# D-534), IF-106 consumed by N-6 and N-5.
# Drafts in specs/mia/amendments/A-291/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a291.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a291.sh --do      install and run both suites; commit afterwards as "plan: A-291 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-291

copy "$A/decomposition.yaml" specs/mia/decomposition.yaml
copy "$A/contracts/IF-106-builder-routes.md" contracts/IF-106-builder-routes.md
copy "$A/contracts/IF-107-builder-result.md" contracts/IF-107-builder-result.md
copy "$A/tests/helpers/contract.py" tests/helpers/contract.py
copy "$A/tests/helpers/mocks/if_106_builder_routes.py" tests/helpers/mocks/if_106_builder_routes.py
copy "$A/tests/helpers/mocks/if_106_builder_routes.mjs" tests/helpers/mocks/if_106_builder_routes.mjs
copy "$A/tests/helpers/mocks/if_107_builder_result.py" tests/helpers/mocks/if_107_builder_result.py
copy "$A/tests/acceptance/contract/test_if_106_builder_routes.py" tests/acceptance/contract/test_if_106_builder_routes.py
copy "$A/tests/acceptance/contract/test_if_107_builder_result.py" tests/acceptance/contract/test_if_107_builder_result.py
finish

echo
echo "== the two new suites (expected: OK, the real side skipped) and the IF-104/IF-105 suites (unchanged, green)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/contract/test_if_106_builder_routes.py tests/acceptance/contract/test_if_107_builder_result.py tests/acceptance/contract/test_if_104_graph_api.py tests/acceptance/contract/test_if_105_evaluation_access.py; do
    printf '%-62s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
