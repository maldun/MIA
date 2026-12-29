#!/usr/bin/env bash
# Amendment A-318 (G-V4.BUILDER, Deploy findings 1 to 3; specs/mia/amendments/A-318-note.md): SMOKE-BUILDER-001 and SMOKE-CONTEXT-001 put
# tests/helpers on sys.path (mia_agent, A-322), and the docstring of the builder smoke names its run on the living MVP (https front, local CA).
# Staged copies: specs/mia/amendments/A-318/<path>.
#   bash tools/apply_amendment_a318.sh            look: show the diff of the files (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a318.sh --do       install
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-318
for f in tests/smoke/smoke_builder.py tests/smoke/smoke_context.py specs/mia/goals/G-V4.BUILDER/test-requirements.md; do copy "$A/$f" "$f"; done
finish
