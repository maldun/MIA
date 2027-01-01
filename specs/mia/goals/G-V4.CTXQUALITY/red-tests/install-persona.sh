#!/bin/bash
# Installs the red acceptance tests of the persona comparison (G-V4.CTXQUALITY A-415, group PE) into the protected test folders (owner-applied).
# Refuses to overwrite; runs the tests afterwards (they must fail on import, not on assertions, until the modules exist); prints the commit line.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
R=specs/mia/goals/G-V4.CTXQUALITY/red-tests
FILES="acceptance/test_persona_sources.py acceptance/test_persona_comparison.py acceptance/test_persona_resume.py helpers/persona_fixture.py"
for f in $FILES; do [ -e "tests/$f" ] && { echo "tests/$f exists: nothing installed"; exit 1; }; done
for f in $FILES; do cp "$R/$f" "tests/$f"; echo "installed tests/$f"; done
PY=/home/maldun/prog/Python/venvs/mia312/bin/python
for t in test_persona_sources test_persona_comparison test_persona_resume; do echo "== $t"; $PY tests/acceptance/$t.py 2>&1 | grep -E '^(FAIL|ERROR):|^Ran|^FAILED|^OK|ModuleNotFoundError' || true; done
echo
echo "commit with: git add $(for f in $FILES; do printf 'tests/%s ' "$f"; done)&& git commit -m \"test: acceptance tests for the persona comparison of G-V4.CTXQUALITY (red)\""
