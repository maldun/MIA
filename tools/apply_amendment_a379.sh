#!/bin/bash
# Amendment A-379 (TC-KOK-020, red until T-24). Without --do: show the diff. With --do: apply, run the check, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-379.patch
git apply --check "$P"
if [ "${1:-}" != "--do" ]; then cat "$P"; echo; echo "not applied; run with --do"; exit 0; fi
git apply "$P"
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
"$PY" tests/acceptance/kokoro/test_kokoro_default_files.py || echo "red, as expected until T-24"
sed -i 's/Status: proposed (the owner installs)\./Status: installed by the owner./' specs/mia/amendments/A-379-note.md
git add tests/acceptance/kokoro/test_kokoro_default_files.py "$P" specs/mia/amendments/A-379-note.md tools/apply_amendment_a379.sh
git commit -q -m "plan: amend A-379, TC-KOK-020, the core brings its own files (red until T-24)"
echo OK
