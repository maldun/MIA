# A-343 – REVIEWCTX checks after S1a of G-V4.CTXQUALITY

Proposed by the agent of G-V4.CTXQUALITY, 2026-12-20; decided by the owner in chat on 2026-12-20 (questionnaire). Status: proposed until installed with `apply.py --do --approved-by "<name>"`.

## Why

Two protected checks of the merged goal G-V4.REVIEWCTX went red on `goal/v4.ctxquality`:

| Check | Why red | Decision |
|---|---|---|
| TC-RCX-012, subtest review_keywords | it runs the *current* keyword pipeline and expects it to differ from `review.keywords@2` only by REVIEWCTX's two graph paragraphs; T-S1a-05 (REQ-CTQ-054) added the core-term line in `review.keywords@4` | pin the "new" side to `review.keywords@3`, REVIEWCTX's own version, so the check keeps testing what REVIEWCTX changed |
| TC-RCX-013, the branch test | it fails when a branch changes any product file against its merge base with `goal/v4`; that was REVIEWCTX's rule for its own branch, but it runs on every branch (red on CTXQUALITY since 66c711f3) | retire the branch test; REVIEWCTX is merged and was verified with it; the script test (the check can fail) stays |

The cross-goal search of the red-test step (plan-phase step 4.3) should have found both before the red commit; it was missed.

## Changes

1. `tests/helpers/reviewctx_fixtures.py`: new `CURRENT = {"review_keywords": "review.keywords@3"}`.
2. `tests/acceptance/test_reviewctx_routes.py`: TC-RCX-012's first run uses `pipeline=fx.CURRENT.get(name)`; the method `test_the_branch_changes_no_program_file` is removed.
3. `specs/mia/goals/G-V4.REVIEWCTX/test-spec.md`: notes on TC-RCX-012 and TC-RCX-013.
4. `specs/mia/goals/G-V4.REVIEWCTX/requirements.md`: REQ-RCX-029 history.
5. `specs/mia/goals/G-V4.REVIEWCTX/test-requirements.md`: TR-RCX-009 text, the branch part retired.

No product requirement changes; no requirement is relaxed (REQ-RCX-029 was met and verified on REVIEWCTX's branch).
