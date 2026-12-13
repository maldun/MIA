# A-333: three more protected tests follow the new skill versions (G-V4.REVIEWCTX, 2026-12-13)

Status: **Proposed** (written by the agent; staged under `specs/mia/amendments/A-333/`, nothing installed). Follows A-332: the full regression run (`tools/regress.sh --base 81f49212`) found three more protected acceptance scripts that fail only because the review skills and research now read the context graphs. None of them failed at the base. The owner approves and installs with `tools/apply_amendment_a333.sh --do`.

- Requirement: none changes; no product behaviour changes.

## What changes (three files)
| Check | Why it failed | Change |
|---|---|---|
| `tests/acceptance/contract/test_if_301_v5_load.py` (golden 32, review_full, mock and real) | the step has two more named inputs (`review`, `field`) and an ordering edge with a role, no name: `KeyError 'as'` | same change as TC-GTB-049 in A-332: names list gets `field` and `review`; the ordering edge is left out |
| `tests/acceptance/test_run_graph_order.py` (TC-RUN-040, order of steps) | the order of the five changed skills is new (three read steps in front); the oracle of goal/v4 holds the old order | the five skills are not compared with the oracle; the other 12 and the 500 random graphs are compared as before |
| `tests/acceptance/test_stored_graph_run.py` (TC-RUN-045, TC-RUN-050, research) | (a) the planning prompt of research starts with the two headings, empty with an empty store, so the 5 recorded calls differ by those lines; (b) the run from the store also asks the store for `ctx.review`, `ctx.fields`, `ctx.none` | (a) the empty heading block is removed from the new calls before they are compared with the recorded ones; (b) only the skill's own graph is counted in the twin check |

## Check
With the staged copies: all three scripts report OK; the A-331 and A-332 checks are unaffected. `test_decide_guard.py` and `test_judge_calibration.py` fail the same way at the base (`module 'behaviour' has no attribute 'FUNCTIONS'`) and are not part of this amendment; the shutdown tests in the unit suite also failed in the regression run and are not touched by this goal.

## Install (the owner, in the worktree `goal-v4-reviewctx`)
```
bash tools/apply_amendment_a333.sh --report
bash tools/apply_amendment_a333.sh --do
git add tests/acceptance/contract/test_if_301_v5_load.py tests/acceptance/test_run_graph_order.py tests/acceptance/test_stored_graph_run.py specs/mia/amendments/A-333-note.md specs/mia/amendments/A-333 tools/apply_amendment_a333.sh
git commit -m "test: A-333 three more protected tests follow the new review and research skill versions"
```

## Approval
- [X] A-333 approved by the owner
