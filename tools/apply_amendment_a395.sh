#!/bin/bash
# Amendment A-395 (see specs/mia/amendments/A-395-note.md). Without --do: show the change. With --do: apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-395.patch
NOTE=specs/mia/amendments/A-395-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do"; exit 0
fi
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
"$PY" -I tools/check_sysml_model.py .
"$PY" tests/acceptance/kokoro/test_kokoro_defaults.py
MIA_DB_PYTHON="$PY" bash tools/contract_postgres.sh
sed -i 's/Status: proposed (the owner installs[^)]*)\./Status: installed by the owner./' "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a395.sh
git commit -q -m "plan: amend A-395, KOKORO's amendment batch (Verify F-4, F-6, F-7, F-9)"
echo OK
