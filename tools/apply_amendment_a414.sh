#!/bin/bash
# Amendment A-414 (see specs/mia/amendments/A-414-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the check, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-414.patch
NOTE=specs/mia/amendments/A-414-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
# the trace check ends with an error code for the older findings; only these three names count here
REPORT=$(python3 "$HOME/.claude/skills/dev-workflow/scripts/trace_check.py" --spec-dir specs/mia --tests-dir tests 2>&1 || true)
echo "$REPORT" | grep -F 'error(s)' || { echo "the trace check gave no result; nothing committed"; exit 1; }
if echo "$REPORT" | grep -E 'ERROR \| (TC-IF-102-01[34]|TR-CTQ-027) '; then echo "the trace check still reports them; nothing committed"; exit 1; fi
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a414.sh
git commit -q -m "plan: amend A-414, TR-CTQ-027 moves to the file of its checks (approved by $APPROVER)"
echo OK
