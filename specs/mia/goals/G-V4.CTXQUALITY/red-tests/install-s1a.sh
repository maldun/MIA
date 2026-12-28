#!/bin/bash
# Installs the red acceptance tests of G-V4.CTXQUALITY slice S1a into the protected test folders (owner-applied, P9).
# Refuses to overwrite; runs the tests afterwards (they must fail on assertions, not on imports); prints the commit line.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
R=specs/mia/goals/G-V4.CTXQUALITY/red-tests
FILES="acceptance/test_review_search_steps.py acceptance/test_read_step.py acceptance/test_review_core_term_and_measure.py helpers/fake_openalex.py helpers/real_runs.py"
for f in $FILES; do [ -e "tests/$f" ] && { echo "tests/$f exists: nothing installed"; exit 1; }; done
for f in $FILES; do cp "$R/$f" "tests/$f"; echo "installed tests/$f"; done
PY=/home/maldun/prog/Python/venvs/mia312/bin/python
for t in test_review_search_steps test_read_step test_review_core_term_and_measure; do echo "== $t"; $PY tests/acceptance/$t.py 2>&1 | grep -E '^(FAIL|ERROR):|^Ran|^FAILED|^OK' || true; done
echo
echo "commit with: git add $(for f in $FILES; do printf 'tests/%s ' "$f"; done)&& git commit -m \"test: acceptance tests for G-V4.CTXQUALITY S1a (red)\""
