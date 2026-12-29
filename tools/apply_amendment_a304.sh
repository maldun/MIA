#!/usr/bin/env bash
# Amendment A-304 (G-V4.BUILDER, 2026-12-01, T-09 first step, D-943): the three end-to-end checks written from their approved scenarios, REQ-GA-209
# and TC-GA-209. New protected files: tests/acceptance/test_builder_end_to_end.py (TC-CGB-049, Firefox), tests/acceptance/test_builder_host_only.py
# (TC-CGB-051, stack container; needs MIA_BUILDER_NETCHECK=1), tests/smoke/smoke_builder.py (SMOKE-BUILDER-001),
# tests/acceptance/builder_edit_connections.test.mjs (TC-GA-209); changed: requirements.md (REQ-GA-209, Draft), test-spec.md, test-requirements.md of the goal. See specs/mia/amendments/A-304-note.md.
# Drafts in specs/mia/amendments/A-304/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a304.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a304.sh --do      install and run what needs no real model (nothing here starts Ollama)
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-304
G=specs/mia/goals/G-V4.BUILDER

copy "$A/tests/acceptance/test_builder_end_to_end.py" tests/acceptance/test_builder_end_to_end.py
copy "$A/tests/acceptance/test_builder_host_only.py" tests/acceptance/test_builder_host_only.py
copy "$A/tests/smoke/smoke_builder.py" tests/smoke/smoke_builder.py
copy "$A/tests/acceptance/builder_edit_connections.test.mjs" tests/acceptance/builder_edit_connections.test.mjs
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/$G/test-requirements.md" $G/test-requirements.md
finish

echo
echo "== TC-GA-209 (red until REQ-GA-209 is built), TC-CGB-049 (Firefox, scripted replies: red where the code is not there yet), TC-CGB-051 (skips without MIA_BUILDER_NETCHECK=1), SMOKE-BUILDER-001 (exit 2 without a target)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/test_builder_end_to_end.py tests/acceptance/test_builder_host_only.py; do
    printf '%-58s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
printf '%-58s ' tests/smoke/smoke_builder.py; env -u MIA_USER -u MIA_PASSWORD "$PY" tests/smoke/smoke_builder.py | tail -1
printf '%-58s ' tests/acceptance/builder_edit_connections.test.mjs; node --test tests/acceptance/builder_edit_connections.test.mjs 2>&1 | grep -E "^# (pass|fail)" | tr '\n' ' '; echo
