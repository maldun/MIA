#!/usr/bin/env bash
# A-383: TC-OPR-011 checks the lock instead of requirements-db.txt. Run by the owner; commits nothing.
set -eu
cd "$(dirname "$0")/../../../.."
# only onto the files the drafts were made from
sha256sum --quiet -c - <<EOF || { echo "a file changed since the draft, or A-383 is installed already; nothing done"; exit 1; }
3c80197ca6aa556fdaa518c7c6bd34ea4b7cd919c724600a5b68700e00863dc1  tests/acceptance/test_view_backend.py
b6766d2e6bf9127dbe53f5b71bdcc578431fd1f6718bc2168c5d9271ef5b770d  specs/mia/nodes/N-4-evaluation-operation/nodes/N-4.2-operation/test-spec.md
EOF
for f in tests/acceptance/test_view_backend.py specs/mia/nodes/N-4-evaluation-operation/nodes/N-4.2-operation/test-spec.md; do cp "specs/mia/amendments/A-383/$f" "$f"; done
echo "installed: A-383 (test_view_backend.py, TC-OPR-011 in the test spec of N-4.2)"
