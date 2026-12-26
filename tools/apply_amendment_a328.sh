#!/usr/bin/env bash
# Amendment A-328 (G-V4.KOKORO, Plan, quality baseline NFR-034): the configuration of the core's quality gate (HR-012, REQ-KOK-046, REQ-KOK-047,
# TR-KOKORO-013): ruff.toml, pyrightconfig.json, tools/quality_gate.sh and requirements-core.txt. New files only. Notes: specs/mia/amendments/A-328-note.md.
#   bash tools/apply_amendment_a328.sh            show the files (changes nothing)
#   bash tools/apply_amendment_a328.sh --do       install them; commit afterwards as "plan: A-328 quality gate configuration of the core"
# After --do: add the four files to the protected set of the project's settings (see the note); the agent does not edit settings.
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-328
copy $A/ruff.toml ruff.toml
copy $A/pyrightconfig.json pyrightconfig.json
copy $A/tools/quality_gate.sh tools/quality_gate.sh
copy $A/requirements-core.txt requirements-core.txt
finish

echo
echo "== the gate (expected now: 'no package folder mia_kokoro', exit 2: the package is built by KOKORO.FOLDER)"
rc=0; bash tools/quality_gate.sh || rc=$?; echo "exit $rc"
