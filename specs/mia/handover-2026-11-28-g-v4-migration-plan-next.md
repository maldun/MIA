# Handover: G-V4 after RUN, next G-V4.GRAPHSTORE.MIGRATION Plan (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-commit-ready.md` for the graph line (kept as history). The owner chose MIGRATION as the next step on the graph line (2026-11-28, questionnaire after RUN's merge) and delegates it (D-560): the agent decides on its own recommendations and records each choice as taken by delegation; the owner is needed only at the plan gate (boxes, install script), for the real-data run and the removal of old tables, at the Verify verdict, and for merge and push.

## State of G-V4
- Merged into `goal/v4`: GRAPHSTORE.CORE, GRAPHSTORE.TRANSFER, GRAPHAPI.RULES, VIEW, GRAPHAPI.RUN (`1392e5ff`, second merge `e3286ec4` with TR-RUN and the stored-graph baselines; goal record `f16c5437`). RUN's Deploy is deferred: SMOKE-RUN-001 runs with the next deployable G-V4 build, as RULES' smoke check does.
- In another session: CONTEXT is planned before EDIT (D-606); EDIT's Plan is paused. Leave `goal/v4.context` and `goal/v4.edit` alone.
- Not started: MIGRATION (Plan open), SWITCH (Proposed, the owner's agreement box is empty; after RUN, D-474), CODE, REPLAY (after EDIT's plan), BUILDER.
- Checks on `goal/v4` (2026-11-28): traceability 585 ERROR lines, all known (none about RUN apart from TD-99 on REQ-RUN-042, which `trace_check.py` cannot express next to TD-96). `goal_check.py`: the GL2 lines of moved RUN and RULES items at G-V4, and GL3/GL10 of EDIT's Plan state. `agent_check.py`: 2 A8 errors on THR-011 (D-494, known) and 3 on THR-009 (EDIT's threat-model change).

- TRANSFER after its merge (D-553, 2026-11-29): the live store moves to the database only after MIGRATION is merged into `goal/v4` (rebuild, backup, `files-to-db`, `store: database` with copy and AutoSync; the script is written then). The IF-102 row of G-V4's `goal.md` is updated. TRANSFER's sign-off dates stay optional; Validate stays parked (G-V5).

## What MIGRATION starts from
- Goal record `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/goal.md` (Agreed 2026-11-20; Explore done; OC-1 to OC-3; group spec FR-61, FR-62; D-361, D-373, D-374). Line of work `goal/v4.graphstore.migration` (the branch does not exist yet).
- **Cut with RUN (D-473 (1)):** RUN built the path from a stored graph to a run (load, one loaded graph, the order, rules and run on it; a skill with a graph `<pipeline name>@<pipeline version>` in the store runs from its newest version, REQ-RUN-042 to 048). MIGRATION stores the converted skills and switches each skill to its stored graph; the real import of the skills is MIGRATION's.
- **OC-3 is out of date in one point:** its note says "RUN removes the old runner". By D-474, SWITCH removes it. Correct this in Plan step 0 (the owner agrees).
- Deferrals that MIGRATION makes reachable, all triggered at SWITCH's Plan: TD-96 (a stored graph that is not used says nothing), TD-97 (a stored graph without its result step), TD-99 (a storage error while looking up the stored graph). When MIGRATION puts stored graphs into the live store, these cases can happen in use. Ask the owner in step 0 whether any must be settled before MIGRATION's merge.
- Useful from RUN: `tools/eval.py run <suite> --stored` (runs a skill from its graph in a throw-away store), the stored-graph baselines `eval/baselines/<suite>__stored__baseline.jsonl` (D-495, with `split:dev` tags), and the oracle and converted-graph fixtures of RUN's tests.

## Next steps
| Step | Who | What |
|---|---|---|
| 1 | agent (fresh session) | Create the worktree from `goal/v4`, start Plan step 0 for MIGRATION (goal update, scope, split check), and decide the open points by delegation (D-560), each recorded |
| 2 | agent | Plan steps 1a to 4 by delegation; stop for the owner only at the plan gate (boxes, install script) |
| 3 | agent, owner | Implement by delegation; the owner runs the real-data comparison and removes old tables; fresh session Verify; owner verdict, merge, push |

Numbers: each session works in its own block, because EDIT and CONTEXT number in parallel on their branches. Seen on 2026-11-28 across `goal/v4`, `goal/v4.edit` and `goal/v4.context`: decisions up to D-495 (RUN), D-500 to 504 (VIEW), D-540 to 552 (TRANSFER), D-600 to 667 (EDIT, CONTEXT); amendments up to A-199, A-210, A-211, A-224, A-225; deferrals up to TD-99. **Block for MIGRATION (D-560):** decisions D-561 to D-599, amendments A-240 and up, deferrals TD-100 and up. Check the other branches before using the first number of each block. Findings: F-1 and up in MIGRATION's own log.

## Start prompt
> Plan G-V4.GRAPHSTORE.MIGRATION. Create the worktree with `git worktree add .claude/worktrees/goal-v4-migration -b goal/v4.graphstore.migration goal/v4` and work there. Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-migration-plan-next.md`; load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`. Start with step 0 (the goal record, OC-3's note on the old runner, the deferrals TD-96, TD-97, TD-99) and decide the open points by delegation (D-560), recording each as such; search `review-log.md` for earlier decisions on each topic first. Stop for the owner only where D-560 or a stop rule of `CLAUDE.md` says so. Do not push; hand the owner `git push -4`.
