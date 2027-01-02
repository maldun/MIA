#!/usr/bin/env bash
# The core change of G-V4.CTXQUALITY S1b (D-1084): the create route (IF-104 v4 route 15), limits.label_chars in route 1 and the ID rule, as a patch of the core
# repository MIA-Kokoro. Look first, then apply; this script never commits.
#   bash tools/apply_core_create_route.sh           checks that the patch applies to the core's working tree and shows what it changes (nothing is changed)
#   bash tools/apply_core_create_route.sh --do      applies it to the working tree (not the index) and prints the commit command to run yourself
#   CORE=/path/to/MIA-Kokoro bash ...               another checkout of the core (default /home/maldun/prog/Python/MIA-Kokoro)
# The patch is a diff against the core's commit 8c4ab0a (HEAD when it was made); a core with other changes in the touched files may refuse it.
set -u
CORE="${CORE:-/home/maldun/prog/Python/MIA-Kokoro}"
PATCH="$(cd "$(dirname "$0")/.." && pwd)/specs/mia/amendments/core-patches/create-route-core.patch"
[ -f "$PATCH" ] || { echo "no patch at $PATCH"; exit 2; }
[ -d "$CORE/.git" ] || { echo "no core repository at $CORE"; exit 2; }
if [ -n "$(git -C "$CORE" status --porcelain)" ]; then
  echo "the core's working tree has changes; commit or set them aside first:"; git -C "$CORE" status --short; exit 2
fi
git -C "$CORE" apply --check "$PATCH" || { echo "the patch does not apply to $CORE ($(git -C "$CORE" log --oneline -1))"; exit 1; }
git -C "$CORE" apply --stat "$PATCH"
if [ "${1:-}" != "--do" ]; then
  echo "the patch applies; nothing was changed. To apply: bash $0 --do"; exit 0
fi
git -C "$CORE" apply "$PATCH" || exit 1
echo "applied to the working tree of $CORE (not committed). Run its tests with the venv python, then commit:"
cat <<EOF
  cd $CORE && git add graph_edit.py graph_edit_constants.py graph_service.py graph_service_constants.py web/graph_api_v2.py tests/test_graph_create.py tests/test_graph_web_access.py tests/test_common_operations_characterization.py && git commit -m "feat(api): create route and graph limits of IF-104 v4 (G-V4.CTXQUALITY S1b, REQ-API-105 to 112)"
EOF
