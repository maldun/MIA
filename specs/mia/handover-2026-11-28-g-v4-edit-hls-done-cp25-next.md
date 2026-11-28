# Handover: G-V4.EDIT Plan resumed; split, A-210 agreed, high-level spec reviewed; CP25 done, layout B (2026-11-28)

For the session that continues G-V4.EDIT's Plan. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-28-g-v4-edit-paused-context-next.md` for EDIT; `handover-2026-11-28-g-v4-context-plan-drafted.md` stays valid for CONTEXT, and the line handover `handover-2026-11-27-g-v4-line-transfer-deployed.md` for the other lines.

Ways of working: decisions as a questionnaire, recommended option first; full absolute paths; the owner signs and ticks, the agent never sets Approved; only the owner pushes (`git push -4`); reviews by thematic group; grep the review log before asking (D-429 case).

## State
| Line | Branch, worktree | State |
|---|---|---|
| EDIT (the core) | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | fast-forwarded to `goal/v4.context` (D-607); step 0 updated for the split (D-608); A-210 drafted, decided and agreed (D-611 to D-613); high-level spec HR-001 to HR-009 accepted by group (D-614, D-615). Not pushed |
| EDITPLUS | (no branch yet; goal record `specs/mia/goals/G-V4.EDITPLUS/goal.md`) | Proposed; plans after EDIT's merge (D-608) |
| CONTEXT | `goal/v4.context` | plan text approved (D-648); A-226 §4 corrected (D-613, `f8248ecb`); red tests wait for RUN and EDIT's core |
| Prototype | `prototype/g-v4`, `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4` | round 05 reopened (D-609): CP24 done (`c144a153`, `f2ed4d61`, `46d3c991`); CP25 waits for the owner |

## Done this session (2026-11-28)
| Item | Where | Decision |
|---|---|---|
| CONTEXT plan gate for the plan text | `goal/v4.context` review log | D-648 |
| EDIT records from CONTEXT (fast-forward), numbers | `goal/v4.edit` | D-607 |
| Split: EDIT = the core (OC-1, 2, 4, 5, 6, 9), new sibling G-V4.EDITPLUS (OC-3, 7, 8, 10 moved) | `goals/G-V4.EDIT/goal.md`, `goals/G-V4.EDITPLUS/goal.md`, `goals/G-V4/goal.md` | D-608 |
| Layout by CP24 and CP25 | prototype round 05 | D-609 |
| A-210 (IF-104 v3 with A-226): routes `kinds`, `toolbox`, `copy-step`; context header in the body; `change_header`; `unknown_kind`, `not_editable`, `kinds_differ`; golden 9 to 16 | `specs/mia/amendments/A-210-note.md`, `A-210/IF-104-graph-api.md` | D-610, D-611; agreed by VIEW, REPLAY, CONTEXT, EDITPLUS (D-612); Joint amendments row in `goals/G-V4/goal.md` |
| A-226 §4 corrected (restore already answers `rules_broken` in v2) | both branches | D-613 |
| High-level spec | `goals/G-V4.EDIT/high-level-spec.md` | questions D-614 (field lists in EDIT's profile until v6; EDIT fixes the unknown-kind read; no hard bounds), items D-615 |
| CP24: both layouts in VIEW's frame, findings 14 to 21, the CP25 sheet | prototype `rounds/05/prototype-report.md`, `rounds/05/validation.md` | – |

## Waiting for the owner
- [x] **CP25** done (D-616, layout B; D-617 draw connections in the picture; D-618 the fixed-step bug; D-619 Restore in the history list). Was: try both layouts in Firefox and fill `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4/specs/mia/goals/G-V4/prototype/rounds/05/validation.md` (start commands in the sheet; log in at http://127.0.0.1:8801/ as `owner` / `secret`, then http://127.0.0.1:8801/edit/?layout=A and `?layout=B`). Choose the layout, decide F14, F17, F19 and the carry-over (F5, F9 already decided by D-611).
- [ ] Tick: the plan gate in `goal/v4.context`'s `specs/mia/goals/G-V4.CONTEXT/plan.md` (D-648); the EDITPLUS agreement boxes (`goals/G-V4/goal.md`, `goals/G-V4.EDITPLUS/goal.md`); the Status lines HR-001 to HR-009 and the approval box of EDIT's high-level spec.
- [ ] Push:
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit && git push -4 -u origin goal/v4.edit`
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context && git push -4 -u origin goal/v4.context`
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4 && git push -4`

## Next steps
1. Done: CP25 recorded (D-616 to D-618), round 05 closed (`prototype/g-v4` at `f037e3bd`, findings 22 to 24).
2. **Done 2026-11-28:** `goals/G-V4.EDIT/requirements.md` (46 items, nine groups, D-620 to D-622) and the editor core in the model (`27a497d5`); all groups accepted (D-623 to D-629, D-660, D-661); the owner sets the Status lines. Was: Plan step 1b and 2: `goals/G-V4.EDIT/requirements.md` with groups (editor core, forms from the profile, layout, backend v3 routes and guard, `change_header`, read path of an unknown kind, security), IDs REQ-GA from 056, REQ-API from 069, REQ-WFM from 172 (REQ-GTB from 073 if any); the model in `specs/mia/architecture.sysml` (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`). Layout B (D-616) with findings 14, 16, 20, F14, F19, ASM-18, ASM-19; the editor in light and dark (NFR-14); drawing a connection by dragging (D-617); a placed or saved step can be dragged again (D-618, red browser test first; VIEW's `fixed` tests change with it); Restore beside each older version in the history list (D-619).
3. **Done 2026-11-28:** step 3 (`test-spec.md`, `test-requirements.md` TR-EDIT-001 to 010), all accepted (D-662 to D-667); D-662: `type` stays editable in the other-fields text. Was: Step 3: `test-spec.md` with scenarios, `test-requirements.md` (TR-EDIT-…), batched review.
4. An owner-run script to apply A-210 to `contracts/IF-104-graph-api.md` (like `tools/apply_amendment_a225.sh`), before step 4; step 4 writes the v3 mocks and suites red; step 5 `plan.md`.

## Next free numbers
EDIT: D-668 (range D-660 to D-689; D-600 to D-629 used up), A-211 (A-210 used); next check IDs TC-GA-052, TC-API-071, TC-WFM-192, TC-IF-104-28 as named in `requirements.md`. CONTEXT: D-649, A-227, TD-99. Prototype: CP26 is round 06's; next round-05 IDs per its report (findings from 25, ASM-20). Requirement IDs as in step 2.

## Start prompt (EDIT, after CP25)
> Continue the Plan of G-V4.EDIT in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-edit-hls-done-cp25-next.md`, the goal record and high-level spec in `specs/mia/goals/G-V4.EDIT/`, `specs/mia/amendments/A-210-note.md`, and the filled CP25 sheet `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4/specs/mia/goals/G-V4/prototype/rounds/05/validation.md` with the round 05 report. Load dev-workflow and plan-phase. Check `ListAgents`. Round 05 is closed (D-616 to D-618); write the requirements (step 1b) with the model (step 2), group by group for the owner's review. No model runs. Do not push; hand the owner `git push -4`.
