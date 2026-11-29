# Handover: G-V4 lines EDIT, CONTEXT, REPLAY, CODE (2026-11-29)

For the next coordinating session. Read `CLAUDE.md` and this file. It replaces, for these four lines, `handover-2026-11-28-g-v4-edit-plan-done-implement-next.md` and the T-01, T-02 and T-04 handovers of EDIT; each line's own handover (named below) holds its start prompt. The other lines (RUN merged, MIGRATION planned in the RUN session `G-V4.GRAPHAPI.RUN`, TRANSFER deployed) are in their own handovers.

Ways of working (memory): decisions as a questionnaire, recommended option first, then the steps that apply each answer; full absolute paths; the owner signs and ticks, the agent never sets Approved; only the owner pushes (`git push -4`, `-u` for a new branch; the owner's shell is zsh); grep the review log before asking (D-429 case); one task per session, test first, one commit per task; implementing sessions never touch protected material (amendments are staged under `specs/mia/amendments/A-nnn/` and installed by the owner's script). Before a long real model run, message the running sessions (`ListAgents`); none of the work below needs a model. Do not start or stop the shared Ollama server (a session did so once on 2026-11-28 for local-coder).

Lesson of this session: when handing the owner an install commit, name every path the script writes (`tests`, `tools` **and** `contracts`, the note, the test requirements), or check `git status` after the install yourself.

## State per line
| Line | Branch, worktree | State | Next |
|---|---|---|---|
| EDIT | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | **Implement done** (T-01 to T-07, `c3c676ba` .. `f3e022ec`, recorded `8880b2d2`); D-676 to D-679; A-212 installed (`0dc5bc6e`); REQ-GA-067 and TR-EDIT-007 re-approved; pushed | **Verify** in a fresh, independent session: start prompt in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit/specs/mia/handover-2026-11-29-g-v4-edit-implement-done-verify-next.md` |
| CONTEXT | `goal/v4.context`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` | `goal/v4` merged (`2d7e7503`); backend red tests A-225 and fixture amendment A-227 installed by the owner (`d73f714f`); D-649 to D-651; tag `plan-baseline-context` set locally on `d73f714f` (not pushed). **Two leftovers, see below** | after the leftovers: **T-01** (IF-301 v6 in the graph tables), then T-02, T-03; T-04 on after EDIT is merged into `goal/v4`, and step 4 part 2 (page red tests) then too |
| REPLAY | `goal/v4.replay`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay` | Plan step 0 drafted (`57dd3c76`), owner's answers D-690 to D-695 (`e4a30d6e`): goal and scope approved; playback and comparison in the page, no interface change; any span; Implement after EDIT's merge beside EDITPLUS; no prototype round; the `data-later=REPLAY` line stays; pushed | owner ticks the Agreement box in `goals/G-V4.REPLAY/goal.md`; then **Plan step 1a** (high-level spec), start prompt in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay/specs/mia/handover-2026-11-29-g-v4-replay-plan-step0.md` (apply D-690 to D-695 first) |
| CODE | `goal/v4.graphapi.code`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code` | Plan step 0 and a high-level spec drafted ahead (`ca4e5839`), owner's 13 answers D-720 to D-732 (`2c871790`), all as recommended; pushed | owner ticks the Agreement box in `goals/G-V4.GRAPHAPI.CODE/goal.md`; then apply the answers to `goal.md`, re-check the high-level spec and THR-013 against them, group review of the HLS; start prompt in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code/specs/mia/handover-2026-11-29-g-v4-code-plan-step0.md` |

## CONTEXT leftovers (the owner, before T-01)
1. `contracts/IF-301-graph-tables.md` was written by the install (it equals `specs/mia/amendments/A-225/IF-301-graph-tables.md`) but not committed, so the tag points to a commit without IF-301 v6.
2. TR-CONTEXT-008's Status (line 105 of `specs/mia/goals/G-V4.CONTEXT/test-requirements.md`) still says Draft; the A-227 approval box is ticked.

```
cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context
# in Emacs: line 105 of specs/mia/goals/G-V4.CONTEXT/test-requirements.md -> "- Status: Approved", save
git add contracts/IF-301-graph-tables.md specs/mia/goals/G-V4.CONTEXT/test-requirements.md
git commit -m "plan: IF-301 v6 text installed (A-225), TR-CONTEXT-008 approved (owner)"
git tag -f plan-baseline-context
git push -4 origin goal/v4.context
```
Then start CONTEXT's T-01 in the background (the owner asked for it on 2026-11-29): `plan.md` T-01, REQ-GTB-061 to 067, TC-GTB-055 to 062, TC-IF-301-41, 42, 46; the 30 read-backs TC-WFM-165, 169, 177 stay red until T-03 (D-651), and `tests/test_graph_model_rule_set.py`'s one check belongs to T-02. T-01 works in `graph_tables.py` and does not collide with EDIT, REPLAY or CODE.

## Points for the coming phases
- EDIT Verify: the open questions per task in `implementation-log.md`; especially T-05 point 3 (after a `type` change the old type's values stay in the step; the closed types refuse them at the next check) and T-06 (the status bar says "read-only" while editing; the `data-later=EDIT` line stays by D-677). The look in Firefox: `/home/maldun/prog/Python/venvs/mia312/bin/python /home/maldun/.claude-work/jobs/380e92d6/tmp/look_edit.py anna light` (temporary file; the page needs a login, which the script does through Playwright; T-06's console instructions in the log do not work).
- After EDIT's merge into `goal/v4`: EDITPLUS plans (corrects golden 11, 12, D-673), REPLAY's Implement and CONTEXT's T-04 and page red tests may start; whichever merges second first merges `goal/v4` into its branch.
- A-240 (IF-203 v4, MIGRATION): CONTEXT agreed by the owner (recorded in MIGRATION's log as D-568); both notes are in the draft (D-567).
- Not yet asked: G-V4.GRAPHAPI.SWITCH's Plan (goal Proposed, 0 requirements: scope first); the TRANSFER gate "live store to the database" (D-460 (1)) is still open.

## Number ranges
| Line | Decisions | Amendments | Next free |
|---|---|---|---|
| EDIT | D-660 to D-689 | A-210 to A-213 | D-680, A-213 |
| CONTEXT | from D-649 (no fixed end; stay below D-660) | A-225 to A-228 | D-652, A-228 |
| REPLAY | D-690 to D-719 | A-250 to A-259 | D-696, A-250 |
| CODE | D-720 to D-749 | A-260 to A-269 | D-733, A-260 (proposed: A-260 IF-104, A-261 REQ-RUN-017, A-262 IF-203, A-263 IF-302, A-264 `rt_edit`) |
| shared | TD from TD-100, RT from RT-015 | | |
