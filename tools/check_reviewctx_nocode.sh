#!/usr/bin/env bash
# TC-RCX-013 (REQ-RCX-029, G-V4.REVIEWCTX): the branch changes no file the product runs.
#
# Lists the files that differ from the merge base with goal/v4 (committed, changed in the working tree, or new) and fails when one of them is a Python,
# JavaScript, shell or style file (.py .js .mjs .sh .css) outside the folders tests/, tools/, eval/ and specs/. Library data (library/), skill files (skills/)
# and documents are the work of this subgoal; specs/ also holds the staged copies of test files (specs/mia/amendments/), which the product never runs.
#
#   bash tools/check_reviewctx_nocode.sh [--root DIR] [--base REF]
# --root: the repository (default: the one holding this script); --base: the commit to compare with (default: the merge base of HEAD and goal/v4,
# else 81f49212, the commit the branch started from). Exit 0 = no product file changed, 1 = at least one (the files are printed), 2 = cannot run.
set -eu
root="$(cd "$(dirname "$0")/.." && pwd)"
base=""
while [ $# -gt 0 ]; do
    case "$1" in
        --root) root="$2"; shift 2 ;;
        --base) base="$2"; shift 2 ;;
        *) echo "usage: $0 [--root DIR] [--base REF]" >&2; exit 2 ;;
    esac
done
git -C "$root" rev-parse --git-dir >/dev/null 2>&1 || { echo "no git repository at $root" >&2; exit 2; }
if [ -z "$base" ]; then
    base="$(git -C "$root" merge-base HEAD goal/v4 2>/dev/null || true)"
    [ -n "$base" ] || base="81f49212"
fi
git -C "$root" rev-parse --verify --quiet "$base^{commit}" >/dev/null || { echo "no commit $base in $root" >&2; exit 2; }

changed="$( { git -C "$root" diff --name-only "$base"; git -C "$root" ls-files --others --exclude-standard; } | sort -u )"
found="$(printf '%s\n' "$changed" | grep -E '\.(py|js|mjs|sh|css)$' | grep -Ev '^(tests|tools|eval|specs)/' || true)"
count="$(printf '%s\n' "$changed" | grep -c . || true)"
if [ -n "$found" ]; then
    echo "TC-RCX-013 red: product files changed since $base:"
    printf '  %s\n' $found
    exit 1
fi
echo "TC-RCX-013 green: $count changed file(s) since $base, none of them a product file"
