#!/usr/bin/env bash
# Amendment A-290 (G-V4.BUILDER, 2026-11-29): the context-graph builder N-6 in the decomposition (D-531) and the deferral TD-150 (D-525 (2)).
# decomposition.yaml: N-6 (high, child of N-0) with N-6.1 workflow and node types and N-6.2 page; IF-106 builder routes (provider N-2 via N-2.1,
# consumer N-6 via N-6.2, stateful fake, complexity 3) and IF-107 record of a builder run (provider N-6 via N-6.1, consumer N-2 via N-2.1, stub,
# complexity 1); N-6 consumes IF-102; N-2.1's leaf exception names the two new interfaces; integration: N-0 step_06 = N-6 (an add-on like N-5),
# N-6 step_01 N-6.1, step_02 N-6.2. The texts, mocks and contract suites of IF-106 and IF-107 follow in A-291 after Plan step 1b.
# deferred.md: TD-150, spotlighting of the builder's prompt deferred.
# Drafts in specs/mia/amendments/A-290/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a290.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_amendment_a290.sh --do      install; commit afterwards as "plan: A-290 installed"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-290

copy "$A/decomposition.yaml" specs/mia/decomposition.yaml
copy "$A/deferred.md" specs/mia/deferred.md
finish

echo
echo "== decomposition check (expected: one new error, IF-106 has no requirement text in N-2 yet; it is written in Plan step 1b)"
python3 ~/.claude/skills/decomposition/scripts/decomp_check.py --record specs/mia/decomposition.yaml --root . 2>&1 | grep -E "IF-106|IF-107|N-6|error\(s\)" | head -8
