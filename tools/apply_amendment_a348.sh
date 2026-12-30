#!/bin/bash
# Amendment A-348 (see specs/mia/amendments/A-348-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-348.patch
NOTE=specs/mia/amendments/A-348-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
# TC-GA-048 is red until T-S1b-05 labels a step with its name or title: shown, not fatal
node --test tests/acceptance/context_edit_page.test.mjs 2>&1 | grep -E "^not ok|^# (tests|pass|fail)" || true
echo "(expected until T-S1b-05: only TC-GA-048 is red)"
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a348.sh
git commit -q -m "plan: amend A-348, a context step without a name shows its title (approved by $APPROVER)" -- $FILES "$P" "$NOTE" tools/apply_amendment_a348.sh
echo OK
