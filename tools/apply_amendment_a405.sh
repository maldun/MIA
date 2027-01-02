#!/usr/bin/env bash
# Amendment A-405 (see specs/mia/amendments/A-405-note.md): TLS change of specs/mia/goals/G-V4.CTXQUALITY.
#   bash tools/apply_amendment_a405.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a405.sh --do       copy the draft over the installed file; commit afterwards by name
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/A-405/top-level-spec.md specs/mia/goals/G-V4.CTXQUALITY/top-level-spec.md
finish
