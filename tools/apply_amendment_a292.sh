#!/usr/bin/env bash
# Amendment A-292 (G-V4.BUILDER, 2026-11-29): the red tests of part 1 and the test requirements (D-871 to D-875).
# Installs: specs/mia/goals/G-V4.BUILDER/test-requirements.md (TR-BUILDER-001 to 010, approved D-871); the helpers builder_fixtures.py,
# builder_http.py and builder_oracle/ (spike C's option1.py, option_df.py, checks.py and the 13 sample documents at 3bebc69f, unchanged);
# the acceptance tests builder_common.py (the interface of context_builder) and test_builder_steps, _checks, _limits, _reading, _command,
# _red_team (TC-CGB-005 to 030, 039 to 048, 052). Red until the tasks build context_builder.py and tools/build_context.py (stubs committed).
# Part 2 (after CONTEXT's merge): the stored workflow (TC-CGB-001 to 004), the route (TC-API-090 to 095), the editor (TC-GA-200 to 207),
# TC-CGB-024, 049 to 051 and SMOKE-BUILDER-001.
# Drafts in specs/mia/amendments/A-292/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a292.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a292.sh --do      install and run the tests (expected red); commit as "test: G-V4.BUILDER acceptance tests part 1 (red)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-292
[ "$do_it" = 1 ] && mkdir -p tests/helpers/builder_oracle/docs

copy "$A/test-requirements.md" specs/mia/goals/G-V4.BUILDER/test-requirements.md
copy "$A/tests/helpers/builder_fixtures.py" tests/helpers/builder_fixtures.py
copy "$A/tests/helpers/builder_http.py" tests/helpers/builder_http.py
copy "$A/tests/helpers/builder_oracle/checks.py" tests/helpers/builder_oracle/checks.py
copy "$A/tests/helpers/builder_oracle/docs/arxiv_2005.11401.txt" tests/helpers/builder_oracle/docs/arxiv_2005.11401.txt
copy "$A/tests/helpers/builder_oracle/docs/arxiv_2312.10997_intro.txt" tests/helpers/builder_oracle/docs/arxiv_2312.10997_intro.txt
copy "$A/tests/helpers/builder_oracle/docs/arxiv_2410.05779.txt" tests/helpers/builder_oracle/docs/arxiv_2410.05779.txt
copy "$A/tests/helpers/builder_oracle/docs/Citation.txt" tests/helpers/builder_oracle/docs/Citation.txt
copy "$A/tests/helpers/builder_oracle/docs/Knowledge_graph.txt" tests/helpers/builder_oracle/docs/Knowledge_graph.txt
copy "$A/tests/helpers/builder_oracle/docs/Meta_analysis.txt" tests/helpers/builder_oracle/docs/Meta_analysis.txt
copy "$A/tests/helpers/builder_oracle/docs/mia_readme_core_2a.txt" tests/helpers/builder_oracle/docs/mia_readme_core_2a.txt
copy "$A/tests/helpers/builder_oracle/docs/Ontology_information_science.txt" tests/helpers/builder_oracle/docs/Ontology_information_science.txt
copy "$A/tests/helpers/builder_oracle/docs/Peer_review.txt" tests/helpers/builder_oracle/docs/Peer_review.txt
copy "$A/tests/helpers/builder_oracle/docs/Prompt_injection.txt" tests/helpers/builder_oracle/docs/Prompt_injection.txt
copy "$A/tests/helpers/builder_oracle/docs/Retrieval_augmented_generation.txt" tests/helpers/builder_oracle/docs/Retrieval_augmented_generation.txt
copy "$A/tests/helpers/builder_oracle/docs/Systematic_review.txt" tests/helpers/builder_oracle/docs/Systematic_review.txt
copy "$A/tests/helpers/builder_oracle/docs/wikinews.txt" tests/helpers/builder_oracle/docs/wikinews.txt
copy "$A/tests/helpers/builder_oracle/__init__.py" tests/helpers/builder_oracle/__init__.py
copy "$A/tests/helpers/builder_oracle/option1.py" tests/helpers/builder_oracle/option1.py
copy "$A/tests/helpers/builder_oracle/option_df.py" tests/helpers/builder_oracle/option_df.py
copy "$A/tests/helpers/builder_oracle/__pycache__/checks.cpython-312.pyc" tests/helpers/builder_oracle/__pycache__/checks.cpython-312.pyc
copy "$A/tests/helpers/builder_oracle/__pycache__/option1.cpython-312.pyc" tests/helpers/builder_oracle/__pycache__/option1.cpython-312.pyc
copy "$A/tests/helpers/builder_oracle/__pycache__/option_df.cpython-312.pyc" tests/helpers/builder_oracle/__pycache__/option_df.cpython-312.pyc
copy "$A/tests/acceptance/builder_common.py" tests/acceptance/builder_common.py
copy "$A/tests/acceptance/test_builder_steps.py" tests/acceptance/test_builder_steps.py
copy "$A/tests/acceptance/test_builder_checks.py" tests/acceptance/test_builder_checks.py
copy "$A/tests/acceptance/test_builder_limits.py" tests/acceptance/test_builder_limits.py
copy "$A/tests/acceptance/test_builder_reading.py" tests/acceptance/test_builder_reading.py
copy "$A/tests/acceptance/test_builder_command.py" tests/acceptance/test_builder_command.py
copy "$A/tests/acceptance/test_builder_red_team.py" tests/acceptance/test_builder_red_team.py
finish

echo
echo "== the builder's tests (expected: red, NotImplementedError or AssertionError, never ImportError)"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
for f in tests/acceptance/test_builder_*.py; do
    printf '%-48s ' "$f"; "$PY" "$f" 2>&1 | tail -1
done
