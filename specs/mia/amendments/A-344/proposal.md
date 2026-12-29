# A-344 – the skill review_core_term in the oracle checks of G-V4.GRAPHAPI.RUN / RULES

Proposed by the agent of G-V4.CTXQUALITY, 2026-12-21; the owner chose the second-look step for the core term in chat on 2026-12-21 (questionnaire, REQ-CTQ-054 hardening). Status: proposed until installed with `apply.py --do --approved-by "<name>"`.

## Why

REQ-CTQ-054: the first answer of `review_keywords` keeps the aspect in the core term ("DevOps capabilities"). A narrow second step, the new skill `skills/review_core_term.md` (pipeline `review.core_term@1`, one light step, no tools), looks at the first answer again and returns the term alone; a code check in `review_models.checked_core_term` accepts it only as a phrase of at most 2 words found in the question.

A new skill file makes three protected checks red on the branch (the skill has no answer in the oracle recorded at goal/v4, and the skill count is fixed):

| Check | Why red |
|---|---|
| TC-GTB-052 (`test_graph_loader.py`) | the list of converted skills differs from the oracle's list |
| TC-WFM-186 (`test_run_graph_order.py`) | `KeyError: 'review_core_term.md'`, no recorded order |
| TC-RUN-040 (`test_rules_measures.py`) | 18 converted skill graphs, `SKILL_COUNT` is 17 |

Same remedy as A-300 and A-310 (context_build skills): the helper names the skill as added since the oracle, so the oracle checks skip it; the readiness check (TC-RUN-040) still covers it through the new count.

## Changes

1. `tests/helpers/rules_graphs.py`: `ADDED_SINCE_ORACLE` gets `"review_core_term.md"`; `SKILL_COUNT` 17 becomes 18; the comment names A-344.

No test body changes; no requirement is relaxed. The graph of the new skill is still checked by TC-RUN-040 (breaks no rule, ready once its input is given).

## After the install

Run the three tests above and `tests/test_review_core_term_narrow.py`.
