# Implementation log: G-V4.REVIEWCTX

Goal: G-V4.REVIEWCTX   Line of work: goal/v4.reviewctx   Supervision: supervised
Start (2026-12-13): A-331 installed (601043b9): `test_reviewctx_routes.py` 17 of 22 red, `test_reviewctx_editor.py` 2 of 5 red. The plan gate box in `plan.md` was not yet ticked when the tasks ran, on the owner's word "go on with T-01" and "continue if you not really need confirmation".

| Task | Status | Commit | Tests green (my runs, feedback only) | Notes |
|---|---|---|---|---|
| T-01 review_full | done | eb3c08f5 | TC-RCX-002 to 006, the review_full subtests of 007, 008, 010, 011, 012 | data only |
| T-02 other three review skills | done | 4fee18b9 | TC-RCX-008 and the rest of 006, 007, 010 to 012 | data only |
| T-03 research | done | 02ecffc8 | all 27 tests of A-331 green | new node id `view.research_plan_ctx@1` (D-987) |
| T-04 collateral tests | done, A-332 waits for the owner | c00bd03a | `test_review_skills.py`; staged copies of `test_graph_loader.py` and `test_migration_import.py` green | the installed protected files still fail 3 checks until A-332 is installed |
| T-05 planted defects | done | 20e690b4 | `plant_defects.py defects.json`: 11 defects, 0 NOT CAUGHT | `other` not first is not plantable in a data file of the product (the registry order lives in the owner's store and in the protected fixture) |
| T-06 records | in progress | | | this file, test protocols |

## What was done
- Per review skill: a new node version (two headings and `{{review}}`, `{{field}}` in front of the old template), a new pipeline version with the reads `rev`, `reg`, `fld` in front and the two wires on the step, the skill file with version + 1, pipeline + 1 and `steps` + 3. `tools`, `max_safety`, `seconds` and every previous file are untouched.
- research: new pipeline `research.escalate@4` (the three reads at the head of the `escalate` branch's `then`), new node `view.research_plan_ctx@1`; `view.research_plan` is not touched (finding S-6, D-987); the skill `research` is version 4 with `steps` 153.
- Product files changed: none (`bash tools/check_reviewctx_nocode.sh` exit 0).

## Deviations and open points
- Plan gate unsigned while the tasks ran (see above); the owner confirms D-987 at the gate.
- `tests/test_review_skills.py` (not protected) follows the new `pipeline:` lines. The three protected checks TC-GTB-049, TC-GTB-052 and TC-WFM-209 fail on the installed files until the owner installs A-332 (`bash tools/apply_amendment_a332.sh --do` in the worktree).
- Not run: the relax checkpoint of the plan found nothing to relax for the fixed set; no real-model run in this phase (SMOKE-REVIEWCTX-002 and the slice protocols come with the owner's graphs).
- The living MVP shows the new skills only after the owner's graphs exist (slice 1) and the next refresh.
