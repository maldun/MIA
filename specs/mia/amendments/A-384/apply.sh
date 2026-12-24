#!/usr/bin/env bash
# A-384: one key in TC-DEPS-008. Run by the owner; commits nothing.
set -eu
cd "$(dirname "$0")/../../../.."
# only onto the file the draft was made from
sha256sum --quiet -c - <<EOF || { echo "the file changed since the draft, or A-384 is installed already; nothing done"; exit 1; }
5a06a749cd191934fa3a1ea6d5a9ad6ae2e999f1735d961d5c9bdf81d61beb31  tests/acceptance/deps/test_deps_flaw_check.py
EOF
cp "specs/mia/amendments/A-384/tests/acceptance/deps/test_deps_flaw_check.py" "tests/acceptance/deps/test_deps_flaw_check.py"
echo "installed: A-384 (test_deps_flaw_check.py)"
