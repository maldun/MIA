# Handover: G-V4.EDIT Plan done, Implement next (T-01 first) (2026-11-28)

For the session that implements G-V4.EDIT. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-28-g-v4-edit-step3-done-step4-next.md` for EDIT; `handover-2026-11-28-g-v4-context-plan-drafted.md` stays valid for CONTEXT, and the line handover `handover-2026-11-27-g-v4-line-transfer-deployed.md` for the other lines.

Ways of working: decisions as a questionnaire, recommended option first; full absolute paths; the owner signs and ticks, the agent never sets Approved; only the owner pushes (`git push -4`); grep the review log before asking (D-429 case). One task per session, test first, one commit per task (implement-phase).

## State
| Line | Branch, worktree | State |
|---|---|---|
| EDIT (the core) | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | Plan package complete: goal, high-level spec (HR-001 to 009), `requirements.md` (46 items), `test-spec.md`, `test-requirements.md` (TR-EDIT-001 to 010), `page-interface-note.md`, `plan.md` (T-01 to T-07, D-675); IF-104 v3 contract, mocks and suites installed (A-210, A-210b), A-211 installed, red tests at tag `plan-baseline-edit` (`dc68a738`); stubs in the branch (`graph_profiles.py`, routes 12 and 13 answering 501, `graph_app/editor.js`, the new `api.js` methods) |
| EDITPLUS | goal record only | plans after EDIT's merge; corrects golden 11, 12 (D-673) |
| CONTEXT | `goal/v4.context` | plan text approved (D-648); Implement after EDIT's core is merged |

## The owner's checks before Implement (the plan gate)
Each box and Status line is the owner's; the agent never sets them. In Emacs `C-c C-c` on a box.

| # | File (worktree `goal-v4-edit` unless named) | Line | What to do |
|---|---|---|---|
| 1 | `specs/mia/goals/G-V4.EDIT/requirements.md` | 441 | REQ-GA-073's criterion changed after its group review (D-662: `type` stays in the other-fields text, changing it switches the form). Read it; then its Status (line 443) |
| 2 | same | 467 | REQ-GA-075's criterion corrected to TC-API-074's toolbox (D-671). Read it; then its Status (line 469) |
| 3 | same | 307, 309 | REQ-GA-043 (changed): the Verified VIEW text "writes nothing" becomes "writes only on Keep and Restore". Approve the change at line 309 |
| 4 | same | every `- Status: Draft` (46 lines, from 56 to 657) | set Approved for the 46 requirements (all groups accepted, D-623 to D-629, D-660, D-661) |
| 5 | `specs/mia/goals/G-V4.EDIT/test-requirements.md` | 27 to 119 (10 Status lines) | set the Status of TR-EDIT-001 to 010; TR-EDIT-002, 004, 007, 010 changed after D-667 (D-669, D-670, D-671, D-674): read those four first |
| 6 | `specs/mia/goals/G-V4.EDIT/high-level-spec.md` | 49 to 119 (9 Status lines), 152 | set HR-001 to HR-009's Status; tick the approval box at line 152 |
| 7 | `specs/mia/amendments/A-211-note.md` | 12 | tick A-211's approval (approved in D-670) |
| 8 | `specs/mia/goals/G-V4.EDITPLUS/goal.md` | 54 | EDITPLUS's agreement to the split (D-608) |
| 9 | `specs/mia/goals/G-V4/goal.md` | 146 | the same agreement in the parent's table |
| 10 | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context/specs/mia/goals/G-V4.CONTEXT/plan.md` | 106 | CONTEXT's plan gate (D-648), on `goal/v4.context` |
| 11 | `specs/mia/goals/G-V4.EDIT/plan.md` | 106 | EDIT's plan gate, last: goal, high-level spec, requirements, checks and the test code at `plan-baseline-edit` |

Then: if RUN is merged into `goal/v4`, merge `goal/v4` into this branch; push (`cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit && git push -4 origin goal/v4.edit`; `goal/v4.context` likewise if changed).

## Implement: the tasks
`specs/mia/goals/G-V4.EDIT/plan.md`. Order T-01 to T-07; T-03 needs nothing before it and may run as its own session in parallel with T-01 and T-02 (different files: `graph_app/viewer.js`, `drawing.js`), if the owner wants.

| Task | Green when |
|---|---|
| T-01 Kinds and toolbox (REQ-API-069 to 073) | TC-IF-104-28, 29 real; TC-API-071 to 074 |
| T-02 Guard, header fields, `change_header`, read path (REQ-API-074 to 078, REQ-WFM-172) | TC-IF-104-30 to 32 real; TC-API-075 to 078; TC-WFM-192 |
| T-03 Viewer's editor interface, drawing (REQ-GA-064) | TC-GA-058; VIEW's checks green |
| T-04 Editor core (REQ-GA-056 to 063, 065 to 069, 043) | TC-GA-052, 053, 055 to 057, 059, 054, 060, TC-GA-039 |
| T-05 Restore, forms, kinds the editor cannot change (REQ-GA-070 to 078) | TC-GA-061 to 065 |
| T-06 Layout B, look, keyboard, owner only, text (REQ-GA-079 to 087) | TC-GA-066 to 071 |
| T-07 Walks, smoke, packaging (REQ-GA-088, 089) | TC-GA-072, 073; TC-API-079, 080; SMOKE-EDIT-001 local |

Things the implementing session must know:
- Protected (deny rules): `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `contracts/`, `specs/mia/test-requirements.md`. A protected check that looks wrong: stop and report (CLAUDE.md); a change is a plan amendment written outside the implementing session (TR-EDIT-007).
- Free: unit tests in `tests/js/` and `tests/test_*.py`; `tests/js/graph-drawing-scheme.test.mjs` line 54 changes test-first in T-03 (D-670).
- Page names are fixed by `page-interface-note.md` (D-668); the helper's assumptions are listed in the page agent's notes: `setField(root, name, value)` takes a field name or a whole selector; removing `step.write` gives `remove_connection e1`, `remove_connection e2`, `remove_step step.write` in this order; the editor's entries carry no `n`; selecting a step of the working copy goes through VIEW's `selectStep` via `onSelection`.
- Tab order (REQ-GA-083, D-672): the actions row comes before the picture in focus order; VIEW's DOM has it after the picture.
- `graph_profiles.kinds_answer()` must read `graph_rule_set.kinds()` at call time (TC-API-073 patches the registry).
- The JS mock implements three rules only (D-669); page checks use only `cycle`.
- TR-EDIT-006: each guard's "can fail" run is logged in `implementation-log.md` (create it at T-01, as other goals do).
- Before a long real model run nothing is needed: EDIT has no model step.

## Next free numbers
EDIT: D-676 (range D-660 to D-689), A-212. CONTEXT: D-649, A-227, TD-99 (shared). RUN uses D-494, D-495 (its own range).

## Start prompt (T-01)
> Implement G-V4.EDIT task T-01 in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-edit-plan-done-implement-next.md`, `specs/mia/goals/G-V4.EDIT/plan.md` (T-01), `requirements.md` (REQ-API-069 to 073), `test-spec.md` (TC-IF-104-28, 29, TC-API-071 to 074), `test-requirements.md` and `contracts/IF-104-graph-api.md` (v3). Check that the plan gate in `plan.md` is ticked; if not, stop and ask. Load dev-workflow and implement-phase. Check `ListAgents`. Test first; the protected tests are fixed at `plan-baseline-edit`. No model runs. One commit for the task; do not push, hand the owner `git push -4`.
