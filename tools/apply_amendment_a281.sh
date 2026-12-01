#!/usr/bin/env bash
# Amendment A-281 (G-V4.TINY, 2026-11-29, proposed by the agent in T-02): TC-RUN-060 gives the skill summarize its input `sentences`.
# The pipeline summarize@1 wires "$input.sentences"; without it the run stops before any model call ("unknown reference $input.sentences"), so TC-RUN-060 is red for
# every implementation. One line: {"text": ...} -> {"text": ..., "sentences": 2} (as tests/test_library.py:486). Scenario and requirement unchanged.
# Draft in specs/mia/amendments/A-281/. INSTALL IT ON THE LINE OF WORK goal/v4.tiny (the owner, Accepted by of G-V4.TINY).
#   bash tools/apply_amendment_a281.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a281.sh --do      install and run it (expected after T-02: OK); commit afterwards as "plan: amend A-281, TC-RUN-060 passes the input sentences"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-281

copy "$A/tests/acceptance/test_tiny_profile.py" tests/acceptance/test_tiny_profile.py
finish

echo
echo "== the acceptance tests of TINY (expected after T-02: OK, 11 tests)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_tiny_profile.py 2>&1 | tail -1
