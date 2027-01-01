#!/usr/bin/env bash
# The README of the core (MIA-Kokoro) shows route 1 without `limits`, which the core answers since 047b355 (IF-104 v4); TC-KOK-013 runs the README's examples
# and is red for example 12. Look first, then apply; this script never commits.
#   bash tools/apply_core_readme_limits.sh          checks that the patch applies (nothing is changed)
#   bash tools/apply_core_readme_limits.sh --do     applies it to the working tree and prints the commit command to run yourself
#   CORE=/path/to/MIA-Kokoro bash ...               another checkout of the core (default /home/maldun/prog/Python/MIA-Kokoro)
set -u
CORE="${CORE:-/home/maldun/prog/Python/MIA-Kokoro}"
PATCH="$(cd "$(dirname "$0")/.." && pwd)/specs/mia/amendments/core-patches/readme-limits.patch"
if [ -n "$(git -C "$CORE" status --porcelain)" ]; then
  echo "the core's working tree has changes; commit or set them aside first:"; git -C "$CORE" status --short; exit 2
fi
git -C "$CORE" apply --check "$PATCH" || { echo "the patch does not apply to $CORE ($(git -C "$CORE" log --oneline -1))"; exit 1; }
cat "$PATCH"
if [ "${1:-}" != "--do" ]; then echo "the patch applies; nothing was changed. To apply: bash $0 --do"; exit 0; fi
git -C "$CORE" apply "$PATCH" || exit 1
echo "applied (not committed). Commit with:"
echo "  git -C $CORE commit -m \"docs: the README shows route 1 with its limits (IF-104 v4)\" -- README.md"
