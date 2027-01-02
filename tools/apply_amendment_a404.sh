#!/usr/bin/env bash
# Amendment A-404 (see specs/mia/amendments/A-404-note.md): TLS change of specs/mia/goals/G-V4.EDIT.
#   bash tools/apply_amendment_a404.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a404.sh --do       copy the draft over the installed file; commit afterwards by name
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
copy specs/mia/amendments/A-404/top-level-spec.md specs/mia/goals/G-V4.EDIT/top-level-spec.md
finish
