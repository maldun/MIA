#!/bin/bash
# Amendment A-390 (T-24: protected checks find the files that moved to the core). Without --do: show the diff. With --do: apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-390.patch
if [ "${1:-}" != "--do" ]; then git apply --check "$P"; cat "$P"; echo; echo "not applied; run with --do"; exit 0; fi
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
FILES=$(sed -n 's/^+++ b\///p' "$P")
failed=0
for t in $FILES; do
    case "$t" in tests/acceptance/test_*.py) "$PY" "$t" >/dev/null 2>&1 && echo "ok   $t" || { echo "FAIL $t"; failed=1; } ;; esac
done
[ "$failed" = 0 ] || { echo "checks failed; the patch is applied, nothing is committed"; exit 1; }
sed -i 's/Status: proposed (the owner installs)\./Status: installed by the owner./' specs/mia/amendments/A-390-note.md
git add $FILES "$P" specs/mia/amendments/A-390-note.md tools/apply_amendment_a390.sh
git commit -q -m "plan: amend A-390, protected checks find the files that moved to the core (T-24)"
echo OK
