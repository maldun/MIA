#!/bin/bash
# Amendment A-412 (see specs/mia/amendments/A-412-note.md). Without --do: show the change. With --do --approved-by "<name>": apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-412.patch
NOTE=specs/mia/amendments/A-412-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do --approved-by \"<name>\""; exit 0
fi
if [ "${2:-}" != "--approved-by" ] || [ -z "${3:-}" ]; then echo "an amendment needs a named approver: --do --approved-by \"<name>\""; exit 2; fi
APPROVER="$3"
if ! "$PY" -c 'from mia_kokoro.storage_constants import LONE_SURROGATE' 2>/dev/null; then echo "the installed core has no surrogate check yet: move the core pin and the venv first"; exit 2; fi
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
for t in tests/acceptance/contract/test_if_102_storage.py tests/acceptance/contract/test_if_102_v11_storage.py tests/acceptance/test_create_backend.py tests/acceptance/test_graph_ctxquality_browser.py tests/acceptance/test_editplus_browser.py; do
    echo "== $t"; "$PY" "$t" 2>&1 | grep -E '^(Ran|OK|FAILED|FAIL:|ERROR:)'
done
sed -i "s/^Status: proposed (the owner installs it; nothing is installed)\./Status: installed, approved by $APPROVER./" "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a412.sh
git commit -q -m "plan: amend A-412, the findings of Verify S1b (approved by $APPROVER)"
echo OK
