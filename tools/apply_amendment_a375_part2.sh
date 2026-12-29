#!/usr/bin/env bash
# Amendment A-375, second part (G-V4.KOKORO.REPO T-23): MIA's side of the checks that moved to the core's repository.
# Notes: specs/mia/amendments/A-375-note.md.      MIA_KOKORO_DIR names the clone of MIA-Kokoro (default: beside MIA).
#   bash tools/apply_amendment_a375_part2.sh            show the diff and what is removed (changes nothing)
#   bash tools/apply_amendment_a375_part2.sh --do       install; commit in MIA as "plan: amend A-375, checks that moved to the core", and in the clone
#                                                       tests/test_core_package.py as "test(kokoro): the package install checks move here (A-375)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-375
K=${MIA_KOKORO_DIR:-/home/maldun/prog/Python/MIA-Kokoro}

# a check is removed here only where it runs in the clone: the gate's configuration is the same there and its test is there
[ -f "$K/tests/acceptance/test_kokoro_quality.py" ] || { echo "MIA-Kokoro at $K lacks the quality test (part 1 first)"; exit 1; }
for f in ruff.toml pyrightconfig.json; do
    [ ! -e "$f" ] || cmp -s "$f" "$K/$f" || { echo "$f differs from $K/$f: not removed"; exit 1; }
done

copy "$A/stages.yaml" stages.yaml
for f in kokoro/test_kokoro_description.py kokoro/test_kokoro_own_tests.py deps/test_deps_files.py deps/test_deps_flaw_check.py; do
    copy "$A/tests/acceptance/$f" "tests/acceptance/$f"
done
copy "$A/kokoro/tests/test_core_package.py.draft" "$K/tests/test_core_package.py"

# moved to MIA-Kokoro (A-375 part 1, installed there): TC-KOK-015, the gate and its configuration
for f in tests/acceptance/kokoro/test_kokoro_quality.py tools/quality_gate.sh ruff.toml pyrightconfig.json; do
    [ -e "$f" ] || continue
    echo "── $f   REMOVED (runs in MIA-Kokoro)"
    changed=$((changed + 1))
    if [ "$do_it" = 1 ]; then git rm -q "$f"; compared+=("removed   $f"); else compared+=("REMOVE    $f (--do runs git rm)"); fi
done
finish
