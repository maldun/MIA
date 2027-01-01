#!/bin/bash
# Amendment A-400 (see specs/mia/amendments/A-400-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-400.patch
NOTE=specs/mia/amendments/A-400-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
node --test "tests/acceptance/contract/test_if_104_v4_graph_api.test.mjs"
# the three mock cases must pass; the real variants are red until the backend is built (route 15, the key limits)
"$PY" tests/acceptance/contract/test_if_104_v4_graph_api.py GraphApiV4Contract.test_create_makes_an_empty_graph_as_version_1_mock \
    GraphApiV4Contract.test_create_refusals_write_nothing_and_come_in_the_contracts_order_mock GraphApiV4Contract.test_me_names_the_limit_for_the_page_mock
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a400.sh
git commit -q -m "plan: amend A-400, IF-104 v4 create a graph and the label limit (approved by $APPROVER)"
echo OK
