#!/bin/bash
# Amendment A-394 (see specs/mia/amendments/A-394-note.md). Without --do: show the change. With --do: apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-394.patch
NOTE=specs/mia/amendments/A-394-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do"; exit 0
fi
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
"$PY" -I tools/check_sysml_model.py .
"$PY" tests/acceptance/kokoro/test_kokoro_version.py
"$PY" tests/acceptance/deps/test_deps_files.py
sed -i 's/Status: proposed (the owner installs[^)]*)\./Status: installed by the owner./' "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a394.sh
git commit -q -m "plan: amend A-394, one copy of the core's requirements, in node N-7 (Verify F-17)"
echo OK
