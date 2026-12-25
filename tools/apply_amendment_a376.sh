#!/usr/bin/env bash
# Amendment A-376 (G-V4.KOKORO.REPO): the core as node N-7 with IF-406 to IF-411. Notes: specs/mia/amendments/A-376-note.md.
#   bash tools/apply_amendment_a376.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a376.sh --do       install; commit together with T-23
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
F=specs/mia/decomposition.yaml
copy specs/mia/amendments/A-376/$F $F
finish
