#!/usr/bin/env bash
# Amendment A-301 (G-V4.BUILDER, 2026-12-01, T-05, D-941): TC-CGB-050, the read stage inside a stored-form workflow. A new protected test
# (tests/acceptance/test_builder_read_stage.py), builder_common documents the read stage's output {event, text, items}, StoredContexts and
# build_read_context, and test-spec.md names the stored-form workflow and the slot {{context.text}}.
# Drafts in specs/mia/amendments/A-301/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a301.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a301.sh --do      install and run the read stage's tests
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-301
G=specs/mia/goals/G-V4.BUILDER

copy "$A/tests/acceptance/test_builder_read_stage.py" tests/acceptance/test_builder_read_stage.py
copy "$A/tests/acceptance/builder_common.py" tests/acceptance/builder_common.py
copy "$A/$G/test-spec.md" $G/test-spec.md
finish

echo
echo "== the read stage (TC-CGB-027 to 030, 050) and its unit tests"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/test_builder_read_stage.py tests/acceptance/test_builder_reading.py tests/acceptance/test_builder_red_team.py tests/test_context_builder.py; do
    printf '%-58s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
