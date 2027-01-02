#!/bin/bash
# Amendment A-403 (see specs/mia/amendments/A-403-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-403.patch
NOTE=specs/mia/amendments/A-403-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
# the files that must stay green
node --test tests/js/graph-context-look.test.mjs tests/js/graph-picture.test.mjs tests/js/graph-view.test.mjs tests/js/graph-theme.test.mjs tests/acceptance/builder_edit_page.test.mjs
# TC-GA-048 is red until the adapter labels a step with its name: shown, not fatal
node --test tests/acceptance/context_edit_page.test.mjs || echo "(expected: TC-GA-048 of context_edit_page.test.mjs is red until the Implement phase)"
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a403.sh
git commit -q -m "plan: amend A-403, the label of a context step is its name (approved by $APPROVER)"
echo OK
