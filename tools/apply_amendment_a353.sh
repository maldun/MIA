#!/usr/bin/env bash
# Amendment A-353 (G-V4.KOKORO.SEAMS, T-02): two protected helpers change.
# 1. tests/helpers/contract.py: the real sides of IF-406 (kokoro_setup.build with an `echo` skill) and IF-407 (agent_registry, Storage with TableSets on a shared files
#    store) get adapters, so TC-IF-406-01..04 and TC-IF-407-01..04 run on the real core instead of skipping.
# 2. tests/helpers/kokoro_corpus.py: MIA's core is built with `registry=mia_registrations.registry()` (the core has no module default for MIA since D-973), as
#    the app does; without it TC-KOK-017 fails on check_speech (needs MIA's apply_rules). The references themselves are unchanged.
# Notes: specs/mia/amendments/A-353-note.md.
#   bash tools/apply_amendment_a353.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a353.sh --do       install and run the checks below; commit afterwards as "test: real sides of IF-406, IF-407; corpus hands MIA's registry (A-353)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-353
copy $A/tests/helpers/contract.py tests/helpers/contract.py
copy $A/tests/helpers/kokoro_corpus.py tests/helpers/kokoro_corpus.py
finish

if [ "$do_it" = 1 ]; then
    PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    for f in tests/acceptance/contract/test_if_406_core_setup.py tests/acceptance/contract/test_if_407_agent_registration.py tests/acceptance/kokoro/test_kokoro_references.py; do
        echo "== $f (expected: OK, nothing skipped)"; "$PY" "$f" 2>&1 | grep -E "^(Ran|OK|FAILED)"
    done
fi
