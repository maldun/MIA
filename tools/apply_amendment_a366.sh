#!/usr/bin/env bash
# Amendment A-366 (G-V4.KOKORO.FOLDER): stages.yaml paths and the modules lists of architecture.sysml name the modules in mia_kokoro.
# Notes: specs/mia/amendments/A-366-note.md.
#   bash tools/apply_amendment_a366.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a366.sh --do       install and run the check; commit afterwards as "docs: stages and architecture name the modules in mia_kokoro (A-366)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-366
copy $A/stages.yaml stages.yaml
copy $A/specs/mia/architecture.sysml specs/mia/architecture.sysml
finish
if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    echo "== model ids (expected: no problem)"; python3 -I tools/check_sysml_model.py . | tail -3
    echo "== SysML syntax and semantics (expected: clean; some minutes)"; bash tools/check_sysml.sh | tail -5
fi
