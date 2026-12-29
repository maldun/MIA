# bash side.sh OUTDIR IMAGE: the whole test set of TC-DEPS-012 with localhost/mia:latest = IMAGE, the old tag put back at the end.
# Run from the checkout under test; OUTDIR absolute; nothing else may edit the checkout meanwhile.
set -u
OUT=$1; IMG=$2; PY=/home/maldun/prog/Python/venvs/mia312/bin/python; T=$(cd "$(dirname "$0")" && pwd)
cd "$T" && cd "$(git rev-parse --show-toplevel)"
mkdir -p "$OUT"
OLD=$(podman image inspect --format '{{.Id}}' localhost/mia:latest); echo "$OLD" > "$OUT/latest_before.txt"
trap 'podman tag "$OLD" localhost/mia:latest' EXIT
podman tag "$IMG" localhost/mia:latest
find . -name __pycache__ -type d -not -path './.git/*' -prune -exec rm -rf {} +
"$PY" "$T/record.py" "$OUT/unit.tsv" discover > "$OUT/unit.log" 2>&1
for f in $(find tests/acceptance -name 'test_*.py' | sort); do
  b=$OUT/acc_$(echo "$f" | tr / _).log
  timeout 1200 "$PY" "$T/record.py" "$OUT/acceptance.tsv" "$f" > "$b" 2>&1
  echo "$f rc=$? $(grep -E '^(Ran|OK|FAILED)' "$b" | tr '\n' ' ')" >> "$OUT/acceptance.txt"
done
node --test --test-reporter=tap "tests/js/*.test.mjs" > "$OUT/js_unit.tap" 2>&1
node --test --test-reporter=tap "tests/acceptance/*.test.mjs" "tests/acceptance/contract/*.test.mjs" > "$OUT/js_acc.tap" 2>&1
MIA_DB_PYTHON=$PY timeout 1800 bash tools/contract_postgres.sh > "$OUT/contract_postgres.log" 2>&1; echo "contract_postgres rc=$?" >> "$OUT/acceptance.txt"
git status --short > "$OUT/git_status_after.txt"
echo DONE
