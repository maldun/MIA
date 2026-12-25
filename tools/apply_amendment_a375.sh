#!/usr/bin/env bash
# Amendment A-375, first part (G-V4.KOKORO.REPO T-22): the gate, its configuration, TC-KOK-015 and the deny rules of MIA-Kokoro.
# Notes: specs/mia/amendments/A-375-note.md.      MIA_KOKORO_DIR names the clone (default: beside MIA).
#   bash tools/apply_amendment_a375.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a375.sh --do       install; commit afterwards in the clone as "chore: quality gate and its protection (A-375)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-375
K=${MIA_KOKORO_DIR:-/home/maldun/prog/Python/MIA-Kokoro}
[ -f "$K/kokoro_setup.py" ] || { echo "no clone of MIA-Kokoro at $K"; exit 1; }
[ "$do_it" = 0 ] || mkdir -p "$K/tools" "$K/tests/acceptance" "$K/.claude"
for f in ruff.toml pyrightconfig.json tools/quality_gate.sh .claude/settings.json; do
    copy "$A/$f" "$K/$f"
done
copy "$A/tests/acceptance/test_kokoro_quality.py.draft" "$K/tests/acceptance/test_kokoro_quality.py"
finish
