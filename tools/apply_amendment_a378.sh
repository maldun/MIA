#!/bin/bash
# Amendment A-378 (TC-KOK-010 compares record contents). Without --do: show the diff. With --do: apply, run the check, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-378.patch
git apply --check "$P"
if [ "${1:-}" != "--do" ]; then cat "$P"; echo; echo "not applied; run with --do"; exit 0; fi
git apply "$P"
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
"$PY" tests/acceptance/kokoro/test_kokoro_references.py
sed -i 's/Status: proposed (the owner installs)\./Status: installed by the owner./' specs/mia/amendments/A-378-note.md
git add tests/acceptance/kokoro/test_kokoro_references.py specs/mia/goals/G-V4.KOKORO/test-spec.md "$P" specs/mia/amendments/A-378-note.md tools/apply_amendment_a378.sh
git commit -q -m "plan: amend A-378, TC-KOK-010 compares record contents (G-V4.KOKORO Verify F-1)"
echo OK
