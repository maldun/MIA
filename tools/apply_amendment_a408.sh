#!/bin/bash
# Amendment A-408 (see specs/mia/amendments/A-408-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-408.patch
NOTE=specs/mia/amendments/A-408-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
# the mock cases of the contract suite must be green (the real cases are red or skipped until the core builds route 15)
node --test tests/acceptance/contract/test_if_104_v4_graph_api.test.mjs
"$PY" -m py_compile tests/helpers/mocks/if_104_v4_graph_api.py tests/acceptance/contract/test_if_104_v4_graph_api.py tests/acceptance/test_create_backend.py
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a408.sh
git commit -q -m "plan: amend A-408, the ID rule is a safe character set (approved by $APPROVER)"
echo OK
