#!/usr/bin/env bash
# Amendment A-312 (G-V4.BUILDER, 2026-12-05, D-948, the owner's wish while marking TC-CGB-054): the builder says per passage whether it is verbatim
# (IF-107 v1 `passage_match`, REQ-CGB-048) and records one `quote_check` event per run (REQ-CGB-049). A passage with words left out stays refused.
# Files: requirements.md, test-spec.md (REQ-CGB-048, 049, TC-CGB-057, 058, TC-IF-107-06), contracts/IF-107-builder-result.md (v1), the stub
# tests/helpers/mocks/if_107_builder_result.py and the contract suite tests/acceptance/contract/test_if_107_builder_result.py.
# Drafts in specs/mia/amendments/A-312/: requirements.md and test-spec.md are built on A-313's drafts (which are built on A-311's): INSTALL A-311, then
# A-313, then A-312 (--do refuses otherwise). A-310 is independent (test files only).
# The real side of the builder tests goes RED until Implement (T-10): TC-CGB-003 (test_builder_workflow), RT-020 to 024 (test_builder_red_team),
# test_builder_checks call problems() on the real record.
#   bash tools/apply_amendment_a312.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a312.sh --do      install and run the contract suite
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-312
G=specs/mia/goals/G-V4.BUILDER

if [ "$do_it" = 1 ] && ! grep -q "^### REQ-CGB-050" $G/requirements.md; then
    echo "A-313 is not installed yet: run  bash tools/apply_amendment_a313.sh --do  first (A-312's drafts contain A-311's and A-313's changes)"; exit 2
fi
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/test-spec.md" $G/test-spec.md
copy "$A/contracts/IF-107-builder-result.md" contracts/IF-107-builder-result.md
copy "$A/tests/helpers/mocks/if_107_builder_result.py" tests/helpers/mocks/if_107_builder_result.py
copy "$A/tests/acceptance/contract/test_if_107_builder_result.py" tests/acceptance/contract/test_if_107_builder_result.py
finish

echo
echo "== TC-IF-107-01 to 06 (stub side; the real side skips until the builder gives the field)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/contract/test_if_107_builder_result.py 2>&1 | tail -1
