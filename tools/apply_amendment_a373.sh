#!/usr/bin/env bash
# Amendment A-373 (G-V4.KOKORO.REPO): TC-KOK-016 and its stage step. Notes: specs/mia/amendments/A-373-note.md.
#   bash tools/apply_amendment_a373.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a373.sh --do       install; commit afterwards as "plan: amend A-373, TC-KOK-016 and its stage step"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-373
copy $A/tests/acceptance/kokoro/test_kokoro_version.py tests/acceptance/kokoro/test_kokoro_version.py
copy $A/stages.yaml stages.yaml
finish
