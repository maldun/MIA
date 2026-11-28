# Handover: G-V4.CONTEXT Plan drafted through step 5; red tests wait for RUN and EDIT (2026-11-28)

For the sessions that continue G-V4.CONTEXT and the G-V4 line. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-28-g-v4-context-round06-validation.md` and `handover-2026-11-28-g-v4-context-amendments-drafted.md`; the line handover `handover-2026-11-27-g-v4-line-transfer-deployed.md` stays valid for the other lines.

Ways of working: decisions as a questionnaire, recommended option first; full absolute paths; the owner signs and ticks (requirement-mode: `requirement-sign-all`, then save the buffer; the agent never sets Approved); only the owner pushes (`git push -4`); reviews by thematic group (accept, waiver, discuss); grep the review logs before asking (D-429 case).

## State
| Line | Branch, worktree | State |
|---|---|---|
| CONTEXT | `goal/v4.context`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` | Plan steps 0 to 3 done and signed; step 5 drafted (`plan.md`, gate open); step 4 (red tests) waits for RUN's merge (backend) and EDIT's core (page) |
| Prototype | `prototype/g-v4`, `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4` | round 06 closed (D-645); the prototype page has its own stylesheet (`0fbb3425`) |
| RUN | `goal/v4.graphapi.run` | Verify next; not merged into `goal/v4` (still at `1a0aefed` on 2026-11-28) |
| EDIT | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | Plan paused (D-606); resumes after CONTEXT's plan gate (D-631) |

Another session (`mia-69`) worked on this branch once (`a1ccd30f`: D-642 to D-644) and agreed to use D-648 and up, TD from TD-99 for CONTEXT (RUN took TD-96 to 98). Ask `ListAgents` before writing on this branch.

## Done in Plan (2026-11-28)
| Item | Where | State |
|---|---|---|
| Round 06 decisions F2 to F11, carry-over, validation | D-639, D-640, D-645 | done |
| A-225, IF-301 v6 (header, field language, eight context rules, no empty tool, golden 37 to 42) | `specs/mia/amendments/A-225-note.md`, `A-225/IF-301-graph-tables.md` | review points D-641; agreed by VIEW, EDIT, the run (D-642 to D-644); applied after RUN's merge; empty tool checked against the v1 to v5 suites (point 5) |
| A-226, CONTEXT's part of IF-104 v3 | `specs/mia/amendments/A-226-note.md` | goes into EDIT's A-210 (D-643); REPLAY's agreement asked there |
| High-level spec HR-001 to HR-008 | `goals/G-V4.CONTEXT/high-level-spec.md` | approved and signed (D-646, D-647) |
| Requirements (27 new, 2 changed: REQ-GTB-035, REQ-WFM-156) | `goals/G-V4.CONTEXT/requirements.md` | approved by group, signed; Verified by filled |
| Model | `specs/mia/architecture.sysml` | CONTEXT parts, `ContextGraphContent` (untrusted), generated block; both checks pass |
| Checks (37 + SMOKE-CONTEXT-001), test requirements TR-CONTEXT-001 to 010 | `goals/G-V4.CONTEXT/test-spec.md`, `test-requirements.md` | approved by group, TRs signed |
| Task plan T-01 to T-07 | `goals/G-V4.CONTEXT/plan.md` | draft, plan gate open |
| BUILDER open point: pinned context graph and stale testbenches (FR-41, FR-44) | `goals/G-V4.BUILDER/goal.md`, "Open points" | noted on the owner's request |

## Next steps
1. **After RUN's merge into `goal/v4`:** merge `goal/v4` into `goal/v4.context` (check A-225 against the merged v5), then the red-test session, part 1 (backend): `specs/mia/handover-2026-11-28-g-v4-context-red-tests.md` has its start prompt. The owner runs `bash tools/apply_amendment_a225.sh --do` afterwards.
2. **EDIT's Plan resumes** (D-631): it builds the editor core and IF-104 v3 with A-226 merged into A-210 (D-643, D-646 (1): EDIT builds the routes, `change_header`, restore with the rule report). EDIT takes its IDs after CONTEXT's: REQ-GTB from 073, REQ-WFM from 172, REQ-API from 069, REQ-GA from 056, TC-GA from 052, TC-API from 071.
3. **After EDIT's core is merged:** the red-test session, part 2 (page and API, TC-API-069, 070, TC-GA-042 to 051, the smoke script), then the plan gate and Implement T-01 to T-07.

## Waiting for the owner
- [ ] Plan gate in `plan.md` (the plan text can be approved now; the test code comes later, as RUN did).
- [ ] Push:
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context && git push -4 -u origin goal/v4.context`
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4 && git push -4`

## Next free numbers
D-648, A-227, TD-99; prototype CP31, ASM-18; REQ and TC as in step 2 above.

## Start prompt (CONTEXT, after RUN's merge)
> Continue G-V4.CONTEXT in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` (branch `goal/v4.context`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-context-plan-drafted.md`. Load dev-workflow and plan-phase. Check `ListAgents`. If RUN is merged into `goal/v4`, merge `goal/v4` into this branch, compare IF-301 v5 with the base of A-225 and report any difference; then hand the owner the red-test session's start prompt (`specs/mia/handover-2026-11-28-g-v4-context-red-tests.md`), which runs in a session of its own. If RUN is not merged, say so and stop. Do not push; hand the owner `git push -4`.

## Start prompt (EDIT, when its Plan resumes)
> Resume the Plan of G-V4.EDIT in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-28-g-v4-edit-paused-context-next.md`, and on `goal/v4.context`: `specs/mia/handover-2026-11-28-g-v4-context-plan-drafted.md`, `specs/mia/amendments/A-226-note.md`, the decisions D-631, D-643, D-646 in `specs/mia/review-log.md`. Merge `goal/v4.context`'s records as the owner decides. Load dev-workflow, plan-phase. Write A-210 (IF-104 v3) with A-226 merged in and ask REPLAY's agreement; take IDs after CONTEXT's. Do not push.
