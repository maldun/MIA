#!/bin/bash
# Amendment A-393 (see specs/mia/amendments/A-393-note.md). Without --do: show the change. With --do: apply, run the checks, commit.
set -euo pipefail
cd "$(dirname "$0")/.."
P=specs/mia/amendments/A-393.patch
NOTE=specs/mia/amendments/A-393-note.md
FILES=$(git apply --numstat "$P" | cut -f3)
PY="${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}"
if [ "${1:-}" != "--do" ]; then
    git apply --check "$P"; cat "$NOTE"; echo; git apply --stat "$P"; echo; echo "full diff: less $P"; echo "not applied; run with --do"; exit 0
fi
if git apply --reverse --check "$P" 2>/dev/null; then echo "already applied"; else git apply "$P"; fi
"$PY" -I tools/check_sysml_model.py .
echo "SysML check (can take a few minutes)"
bash tools/check_sysml.sh specs/mia/architecture.sysml
for t in tests/acceptance/test_skill_conversion.py tests/acceptance/test_toolbox.py tests/test_runner_internet_by_command.py tests/test_runner_interfaces.py; do
    PYTHONDONTWRITEBYTECODE=1 "$PY" "$t"
done
sed -i 's/Status: proposed (the owner installs[^)]*)\./Status: installed by the owner./' "$NOTE"
git add $FILES "$P" "$NOTE" tools/apply_amendment_a393.sh
git commit -q -m "plan: amend A-393, the checks count the core's skills and nodes (Verify F-12)"
echo OK
