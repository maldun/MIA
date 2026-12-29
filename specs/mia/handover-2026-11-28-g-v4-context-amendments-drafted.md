# Handover: G-V4.CONTEXT Plan, round 06 decided, A-225 and A-226 drafted (2026-11-28)

For the session that continues the Plan of G-V4.CONTEXT. Read `CLAUDE.md`, this file, and `handover-2026-11-28-g-v4-context-round06-validation.md` (ways of working, earlier decisions; its steps 1 and 2 are done except the owner's outcome rows).

## Done in this session
| ID | What |
|---|---|
| D-639 | Round 06 F2 to F11, all as recommended: `toolbox_id` not empty; no migration, checked at Deploy; eighth rule `header` first; `change_header` entry; category look from a page-side table (CONTEXT); categories open, workflow types closed; JSON text plus copy now, the form with BUILDER |
| D-640 | Round 06 carry-over accepted as proposed (JSON header editor: adapt) |
| A-225 | `specs/mia/amendments/A-225-note.md` and `A-225/IF-301-graph-tables.md`: IF-301 v6 on RUN's v5 draft (`goal/v4.graphapi.run` at `362180c7`): header extras, field language (`fields_to_schema`, `category_schemas`), the eight context rules, `toolbox_id` not empty, golden 37 to 42, decision 21 |
| A-226 | `specs/mia/amendments/A-226-note.md`: CONTEXT's part of IF-104 v3 (the `kinds` route, the header in the graph body, `change_header`, restore with the rule report), to be merged into EDIT's A-210 |
| D-641 | Review points of A-225 and A-226, all as recommended |

Prototype: `prototype/g-v4` has a commit "round 06 carry-over decided (D-640)" (report only). `rounds/06/validation.md` holds the owner's own edit (Validated by, date) plus the agent's decision column (D-639). It is **left uncommitted** because it mixes the two; the owner commits it after the outcome rows.

## Next steps
1. Owner: the four outcome rows of `rounds/06/validation.md` (start commands in the sheet), then commit the sheet.
2. Agreement of A-225 (and A-226 with A-210) by VIEW, EDIT and the run at G-V4: rows in the Joint amendments table of `goals/G-V4/goal.md`, asked as a questionnaire. A-225 is applied only after RUN's merge (v5).
3. Plan step 1a/1b of CONTEXT: high-level spec, then requirements (candidates in the round 06 report, "Drafts for Plan"; plus the Workflow management keeping the header extras, prototype finding 3).

## Waiting for the owner
- [ ] Outcome rows of round 06, and the commit of `validation.md`.
- [ ] Push:
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context && git push -4 -u origin goal/v4.context`
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4 && git push -4`

## Next free numbers
CONTEXT D-642, A-227; prototype CP31, ASM-18.

## Start prompt for the next session
> Continue Plan of G-V4.CONTEXT in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` (branch `goal/v4.context`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-context-amendments-drafted.md`. Load dev-workflow, plan-phase, agent-app, agent-app-plan. Ask the consumers' agreement to A-225 and A-226 as a questionnaire (grep the review log first), then start step 1a (high-level spec) and 1b (requirements). No model runs. Do not push; hand the owner `git push -4`.
