#!/usr/bin/env bash
# Amendment A-332 (G-V4.REVIEWCTX; specs/mia/amendments/A-332-note.md): two protected acceptance tests follow the new skill versions:
#   tests/acceptance/test_graph_loader.py     (TC-GTB-049, TC-GTB-052)
#   tests/acceptance/test_migration_import.py (TC-WFM-209)
# Staged copy: specs/mia/amendments/A-332/<path>.
#   bash tools/apply_amendment_a332.sh             look: shows the differences (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a332.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-332
FILES="tests/acceptance/test_graph_loader.py tests/acceptance/test_migration_import.py"

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
