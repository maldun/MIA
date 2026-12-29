#!/usr/bin/env bash
# Amendment A-295 (G-V4.BUILDER, 2026-11-29): the eval material of the equivalence (D-878). The suite EV-builder_equiv (78 cases, no
# truth labels: the oracle computes the reference in the run), the marked runs of spike C at 3bebc69f as the reference of REQ-CGB-029
# (tests/helpers/builder_oracle/runs/), and tests/acceptance/test_builder_equivalence.py (TC-CGB-024, stage 4, only with MIA_BUILDER_EQUIV=1).
# Drafts in specs/mia/amendments/A-295/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a295.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a295.sh --do      install; the test only skips without MIA_BUILDER_EQUIV=1; commit as "test: G-V4.BUILDER eval suite builder_equiv"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-295
[ "$do_it" = 1 ] && mkdir -p eval/suites/builder_equiv tests/helpers/builder_oracle/runs/option1-run tests/helpers/builder_oracle/runs/option1-run-n6 tests/helpers/builder_oracle/runs/nfr23-a-light-df tests/helpers/builder_oracle/runs/nfr23-b-full-items

copy "$A/eval/suites/builder_equiv/suite.json" eval/suites/builder_equiv/suite.json
copy "$A/eval/suites/builder_equiv/cases.jsonl" eval/suites/builder_equiv/cases.jsonl
copy "$A/tests/acceptance/test_builder_equivalence.py" tests/acceptance/test_builder_equivalence.py
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/arxiv_2005.11401.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/arxiv_2005.11401.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/arxiv_2312.10997_intro.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/arxiv_2312.10997_intro.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/arxiv_2410.05779.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/arxiv_2410.05779.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Citation.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Citation.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Knowledge_graph.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Knowledge_graph.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Meta_analysis.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Meta_analysis.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/mia_readme_core_2a.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/mia_readme_core_2a.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Ontology_information_science.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Ontology_information_science.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Peer_review.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Peer_review.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Prompt_injection.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Prompt_injection.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Retrieval_augmented_generation.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Retrieval_augmented_generation.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/Systematic_review.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/Systematic_review.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-a-light-df/wikinews.json" tests/helpers/builder_oracle/runs/nfr23-a-light-df/wikinews.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/arxiv_2005.11401.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/arxiv_2005.11401.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/arxiv_2312.10997_intro.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/arxiv_2312.10997_intro.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/arxiv_2410.05779.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/arxiv_2410.05779.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Citation.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Citation.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Knowledge_graph.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Knowledge_graph.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Meta_analysis.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Meta_analysis.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/mia_readme_core_2a.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/mia_readme_core_2a.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Ontology_information_science.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Ontology_information_science.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Peer_review.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Peer_review.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Prompt_injection.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Prompt_injection.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Retrieval_augmented_generation.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Retrieval_augmented_generation.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/Systematic_review.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/Systematic_review.json
copy "$A/tests/helpers/builder_oracle/runs/nfr23-b-full-items/wikinews.json" tests/helpers/builder_oracle/runs/nfr23-b-full-items/wikinews.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/arxiv_2005.11401.json" tests/helpers/builder_oracle/runs/option1-run/arxiv_2005.11401.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/arxiv_2410.05779.json" tests/helpers/builder_oracle/runs/option1-run/arxiv_2410.05779.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Citation.json" tests/helpers/builder_oracle/runs/option1-run/Citation.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Knowledge_graph.json" tests/helpers/builder_oracle/runs/option1-run/Knowledge_graph.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Meta_analysis.json" tests/helpers/builder_oracle/runs/option1-run/Meta_analysis.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run-n6/arxiv_2312.10997_intro.json" tests/helpers/builder_oracle/runs/option1-run-n6/arxiv_2312.10997_intro.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run-n6/mia_readme_core_2a.json" tests/helpers/builder_oracle/runs/option1-run-n6/mia_readme_core_2a.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run-n6/wikinews.json" tests/helpers/builder_oracle/runs/option1-run-n6/wikinews.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Ontology_information_science.json" tests/helpers/builder_oracle/runs/option1-run/Ontology_information_science.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Peer_review.json" tests/helpers/builder_oracle/runs/option1-run/Peer_review.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Prompt_injection.json" tests/helpers/builder_oracle/runs/option1-run/Prompt_injection.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Retrieval_augmented_generation.json" tests/helpers/builder_oracle/runs/option1-run/Retrieval_augmented_generation.json
copy "$A/tests/helpers/builder_oracle/runs/option1-run/Systematic_review.json" tests/helpers/builder_oracle/runs/option1-run/Systematic_review.json
finish

echo
echo "== the equivalence test without the switch (expected: OK (skipped=1))"
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
"$PY" tests/acceptance/test_builder_equivalence.py 2>&1 | tail -1
