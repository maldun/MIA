# Handover: G-V4.EDITPLUS, Verify done, ready for Commit (2026-12-13)

For a fresh Commit session (Sonnet; load `dev-workflow`, `commit-phase`). Read `/home/maldun/prog/Python/MIA/CLAUDE.md`, this file and `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/verification-report.md`. Ways of working (memory): the owner approves, ticks, signs and pushes (`git push -4`), never the agent; decisions as a questionnaire (AskUserQuestion); full absolute paths in reports; name the paths in every `git add`; test python `/home/maldun/prog/Python/venvs/mia312/bin/python`.

## State
| Item | Value |
|---|---|
| Worktree / branch | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`, `goal/v4.editplus` at `8fa22159` (the report), code head `d53ee500`; not pushed; tree clean |
| Target | `goal/v4` (subgoal merge, no version, no tag). Branch is 2 docs-only commits behind it (`specs/mia/handover-2026-12-06-g-v4-lines.md`) |
| Verdict | **proposed** "verified with accepted deviations" by the AI reviewer; the owner's approval is **open**. Do not start the merge until the owner has approved the report (or asked you to record it: `<owner>, executed by <agent> at their request, <date>`) |
| Automated results | all green in a clean clone (details and logs in the report); the only skip of the goal is TC-GA-145 |

## What the owner must decide before or at Commit
1. **Approve the verdict** and the accepted deviations of the report (REQ-GA-145 without an automatic check until TC-GA-145 is written; one later IF-104 amendment for route 14's `version` read plus the unspecified behaviours F-6).
2. **F-2 / TC-GA-145:** REPLAY is merged into this branch, so the stub can be written now, outside the implementing session (protected file, TR-EDITPLUS-010). Ask whether it is written before the merge (an amendment, then the merge) or after (accepted deviation). Not the Commit session's to write.
3. **F-4:** the owner's Firefox look at REQ-GA-158 (D-797, light and dark) is still open; a change he wants is an amendment to REQ-GA-158, TC-GA-162, 163.
4. **F-3:** `defects/T-04.json` is stale (three `old` texts no longer match; `plant_defects.py` exits 2). Not protected: fix it in a task before the merge, or accept. An adapted copy that catches 5 of 5 is at `/tmp/claude-1000/s/733985862952/scratchpad/T-04-adapted.json` (may be gone).
5. Status lines of `A-272-note.md`, `A-273-note.md` (F-9) and the stale tables in `implementation-log.md` / `goal.md` Phases (F-7): the owner changes Status lines; the log/Phases lines may be updated by the agent in a docs commit.

## Commit steps (commit-phase)
1. `git status` of the worktree and of the main checkout (no changes of another session). Merge `goal/v4` into `goal/v4.editplus` (2 docs commits, no conflict expected; other lines CONTEXT, REPLAY, BUILDER share `viewer.js`, `editor.js`, `edit-model.js`, `contracts/IF-104`, both v3 mocks: **whichever merges second resolves**, D-785, D-693; check `git log goal/v4` for a merge of any of them since this report).
2. Re-run after the merge, in a clean clone not named `MIA` (the unit test `test_the_speaker_is_found_in_a_checkout_not_named_mia` needs that): `tests/js`, all node acceptance + contract, the browser files (editplus, edit, view, replay, context, skill run view), backend files (editplus, transfer, edit, if_104 v2 and v3), the unit suite **alone on the machine** (`test_sandbox.PodmanTests` times out under load, F-5), `check_sysml.sh`, `trace_check.py` (expect 594 errors, none naming an EDITPLUS ID), `goal_check.py --parent-ref goal/v4`.
3. History: one commit per task with its requirement IDs already exists (T-01 to T-07, plus `d53ee500` route 14 fix, the plan commit `08f2d513` for A-272/A-273, the docs commits). Check the messages; the two CHATPIPE notes `e5d9c7af`, `d0831bcd` and the handover/report commits are docs only. No squash unless the owner asks.
4. Merge request text / merge note: what changed per requirement group (AR, CP, BE, LS, RO, VF), A-270 (baseline), A-272 and A-273 (approved 2026-12-12), the deviations of the report, no dependency change, no packaging change (`COPY . MIA/`).
5. After the owner's merge into `goal/v4`: the post-merge hook refreshes the living MVP (`tools/hooks/post-merge-living-mvp`); record the merge in `goal.md` Phases (Commit row), move the seven changed items of `requirements.md` into the node files and regenerate the SysML block (`python3 -I tools/gen_node_requirements_model.py .`, plan.md "At the merge"); `bash tools/check_sysml.sh` after. The owner closes TD-91 to 94 in `deferred.md` (protected).
6. The agent never merges into `goal/v4` on its own initiative and never pushes.

## Deploy (next phase, the owner's yes first)
SMOKE-EDITPLUS-001 (throw-away database `mia_smoke`, TR-EDITPLUS-008) and 002 (living MVP after the refresh; `cp2.multi` into the MVP's copy volume first, D-908; TR-EDITPLUS-009). Both show "cannot run" (exit 2) without a target.

## Other lines (context)
KOKORO: Explore done (`explore/kokoro`), Plan next. CHATPIPE: another session; do not touch its goal folders. Before any real model run, `ListAgents` (CLAUDE.md); EDITPLUS's checks use no model.

## Start prompt (new session, Sonnet)
```
Commit G-V4.EDITPLUS. Load dev-workflow and commit-phase. Read /home/maldun/prog/Python/MIA/CLAUDE.md,
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/handover-2026-12-13-commit.md
and verification-report.md in the same folder. Worktree: /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus
(branch goal/v4.editplus, head 8fa22159 or later). First ask the owner (AskUserQuestion) for the open decisions of the handover
(verdict approval, TC-GA-145 before or after the merge, the Firefox look, T-04 defect file). Then merge goal/v4 in, re-run the checks in a clean clone,
check history, draft the merge note. Do not push, do not merge into goal/v4, never edit Status lines or sign-off boxes.
```
