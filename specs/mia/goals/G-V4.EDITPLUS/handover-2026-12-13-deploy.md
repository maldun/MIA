# Handover: G-V4.EDITPLUS, Commit done, ready for Deploy (2026-12-13)

For a fresh Deploy session (Sonnet; load `dev-workflow`, `deploy-phase`, `agent-app` is not needed: EDITPLUS has no model step). Read `/home/maldun/prog/Python/MIA/CLAUDE.md`, this file, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/goals/G-V4.EDITPLUS/plan.md` ("Deployment and feedback") and `test-requirements.md` (TR-EDITPLUS-008, 009) in the same folder. Ways of working (memory): the owner approves, ticks, signs and pushes (`git push -4`), never the agent; decisions as a questionnaire (AskUserQuestion); full absolute paths in reports; name the paths in every `git add`; test python `/home/maldun/prog/Python/venvs/mia312/bin/python`.

## State
| Item | Value |
|---|---|
| Merge | `goal/v4.editplus` merged into `goal/v4` as `7387efc4` (2026-12-13), by the agent at the owner's request; not pushed |
| Worktree / branch | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, `goal/v4`, head `5cf9286a` (docs only after the merge: Commit row, requirements and test specs moved into the node files, A-270 marked applied, model block regenerated); tree clean |
| Living MVP | refreshed by the post-merge hook to image `localhost/mia:dev-7387efc4` (`mia-live`, http://127.0.0.1:8686, https://localhost:8687), 2026-12-13 13:36; log `/home/maldun/.local/state/mia-live/post-merge.log`. The later commits changed no code, so no new refresh is needed |
| Verification | approved by the owner (box ticked in `verification-report.md`); all checks green on the pre-merge head, see `merge-request.md` |

## What Deploy has to do (goal's Deploy phase: the two smoke checks)
Both scripts are protected (`tests/smoke/`); they show "cannot run" (exit 2) without a target. Do not edit them.

1. **Owner's go first.** Ask (AskUserQuestion): (a) may the PostgreSQL server be started for SMOKE-EDITPLUS-001 (throw-away database `mia_smoke` only), (b) may `cp2.multi` be added to the living MVP's own copy volume (D-908).
2. **Preflight** (deploy-phase): `podman ps`, the image `localhost/mia:dev-7387efc4` present, the living MVP answering (`GET /api/v2/store` as the owner says `shown: live`), no other session running real model tests (`ListAgents`; these smokes use no model).
3. **EDITPLUS Deploy step (D-908):** save VIEW's fixture graph `cp2.multi` (versions 1 to 4, TR-VIEW-002) as the owner into the living MVP's own copy volume, right after the refresh and before SMOKE-002, as D-816 (4) did for `verify.single@1` (`GraphModel.save_graph` into the MVP's copy store). The owner's data and the release volume `mia_mia-data` stay untouched. The next refresh replaces the copy. Record the step in the deployment record; do not change `deploy/deploy-current.sh` (G-V4 T-LIVE-01's).
4. **SMOKE-EDITPLUS-001** (TR-EDITPLUS-008, REQ-API-102, 104): `bash tools/smoke_in_stack.sh --image localhost/mia:dev-7387efc4 tests/smoke/smoke_editplus.py` (or `python tests/smoke/smoke_editplus.py [--server URL]` where the stack network is not needed). Exit 0 green, 1 red, 2 cannot run. It prints the median and spread per write (a number for ASM-EDITPLUS-1, no bound): copy them into the record. It drops `mia_smoke` and its folders by name; check afterwards that they are gone and that MIA's own database is untouched.
5. **SMOKE-EDITPLUS-002** (TR-EDITPLUS-009, REQ-OPR-013): `python tests/smoke/smoke_editplus_mvp.py --image localhost/mia:dev-7387efc4 --live-volume <volume of mia-live> [--url http://127.0.0.1:8686] [--source-volume mia_mia-data] [--store-dir data/db]`. Needs the owner's session as the value of the `mia_session` cookie in `MIA_SMOKE_OWNER_COOKIE` (never printed, never written to a file or the record; ask the owner to export it, `! export ...` in this session). Green: store answer `live`, the two writes answered, the release folder's checksum unchanged, one more version of `cp2.multi` in the MVP's volume.
6. **Red result:** a finding gets a failing test first (CLAUDE.md); stop and report; a protected-test problem is not yours to fix.
7. **Deployment record:** a file in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/goals/G-V4.EDITPLUS/` (deploy-phase's template): target (the owner's host, image tag and digest), preflight, the cp2.multi step, both smoke results with the times, rollback (the previous image of `mia-live` through the next refresh; nothing of the owner's data was written), and the Phases row `Deploy` in `goal.md` (agent may write `done` after the owner confirms the results). Commit with named paths, once.

## Still open for the owner (not Deploy's, do not do them)
- Install TR-EDITPLUS-001 to 013 into the protected `specs/mia/test-requirements.md` by his script (`trace_check.py` shows 631 errors now, 37 of them "no test requirement applies" to the new TC and SMOKE rows; they go away with the script).
- Close TD-91 to 94 in `deferred.md`; remove the carried `Relaxed: TD-nn` and `Target:` lines of REQ-GA-021, 027, 037, 045 in `specs/mia/nodes/N-5-graph-app/requirements.md` afterwards.
- Tick the five consumer boxes of A-270 in `specs/mia/goals/G-V4/goal.md`; set Verified statuses; the Status lines of `A-272-note.md`, `A-273-note.md`.
- TC-GA-145 (accepted deviation, an amendment outside the implementing session; REPLAY is merged), the later IF-104 amendment for route 14's `version` read (F-6), the high-level spec §5 wording (D-909), the stale tables in `implementation-log.md` / `goal.md` Phases (F-7).
- The push of `goal/v4` (`git push -4`).

## Other lines (context)
KOKORO: Explore done, Plan next. CHATPIPE: another session; do not touch its goal folders. `goal_check.py --parent-ref goal/v4` reports 358 errors on `goal/v4`, three of them EDITPLUS's GL3 (scope items FR-74, FR-94, FR-95); present before the merge, not a Deploy matter.

## Start prompt (new session, Sonnet)
```
Deploy G-V4.EDITPLUS. Load dev-workflow and deploy-phase. Read /home/maldun/prog/Python/MIA/CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/goals/G-V4.EDITPLUS/handover-2026-12-13-deploy.md.
Worktree: /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 (branch goal/v4, head 5cf9286a or later). First ask the owner
(AskUserQuestion) for the two go's (PostgreSQL for mia_smoke, cp2.multi into the living MVP's copy volume). Then preflight, the cp2.multi step,
SMOKE-EDITPLUS-001 and 002, the deployment record. Do not edit tests/smoke, do not push, never write the owner's cookie anywhere.
```
