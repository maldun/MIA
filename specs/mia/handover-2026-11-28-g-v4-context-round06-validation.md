# Handover: G-V4.CONTEXT Plan, step 0 decided, prototype round 06 run, owner's validation open (2026-11-28)

For the session that continues the Plan of G-V4.CONTEXT. Read `CLAUDE.md`, this file, and the line handover `handover-2026-11-27-g-v4-line-transfer-deployed.md` (still valid for everything not named here). `handover-2026-11-28-g-v4-edit-paused-context-next.md` is done.

Ways of working:
- decisions as a questionnaire, recommended option first;
- full absolute paths for files;
- the owner signs and ticks; the agent never sets Approved;
- only the owner pushes (`git push -4`);
- CONTEXT's decisions are asked, not taken (D-423);
- before a questionnaire, grep the whole review log for earlier decisions on each topic (D-429 had been missed at the start).

## State
| Line | Branch, worktree | State |
|---|---|---|
| CONTEXT | `goal/v4.context` at `53cd1ba2`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` (from `goal/v4` at `1a0aefed`) | Plan open. Step 0 decided (D-630 to D-637); the TLS amendments are applied (D-638). The goal record's Plan row is updated. Not pushed, not merged |
| Prototype | `prototype/g-v4` at `e4eae741`, `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4` | Round 06 ran CP26 to CP29; CP30 is drafted (report and validation sheet). `goal/v4.context` was merged in at `fde2ef73`. **Uncommitted owner edit:** `rounds/06/validation.md` ("Validated by" and date, filled early; leave it to the owner). Not pushed |
| EDIT | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | Plan paused (D-606). It resumes after CONTEXT's Plan and builds the editor core against the profile language CONTEXT drafts (D-631) |
| RUN | `goal-v4-run` | T-04 model runs finished (message from session `goal-v4-c8`, 2026-11-28); Ollama is stopped again |

## Decided at step 0 (`specs/mia/review-log.md`)
| ID | Decision |
|---|---|
| D-630 | Plan start. Numbers: D-630 to D-659 and A-225 to A-239. D-429 (2026-11-22) had not been applied to the CONTEXT records; D-631 to D-637 apply it |
| D-631 | EDIT builds the editor core. CONTEXT specifies the context profile, the rules and the header form, and drafts the profile language and IF-104 v3 `kinds` as a shared item frozen at G-V4. CONTEXT's Implement starts after EDIT's core is merged |
| D-632 | Categories (and the budget) live in each graph's header, versioned with the graph. Re-use is by copying; there is no shared catalogue and no starter set |
| D-633 | CP21's field list is the profile language (the owner chose it over the agent's JSON-schema proposal). The schema is derived from it and checked on the backend |
| D-634 | Seven rules for the context kind: identity, ends, duplicates, category plus fields, budget, source note, and typed relations (a relation list in the header) |
| D-635 | FR-97 and OC-2 move to a later VIEW slice. The goal stays G-V4.CONTEXT, as the first slice of BUILDER |
| D-636 | Prototype round 06 before the requirements |
| D-637 | CONTEXT agrees to A-189 |
| D-638 | Amendments applied: CONTEXT TLS (scope, FR-97 out, risk rows); VIEW TLS (FR-97 as a later slice); VIEW goal record (a later-slice note); BUILDER goal record (CONTEXT as its first slice) |

## Prototype round 06 (report: `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4/specs/mia/goals/G-V4/prototype/rounds/06/prototype-report.md`)
**Built:**
- `graph_context_proto.py`: the header extras, `fields_to_schema`, the seven rules, and `ContextGraphModel`, which wraps the product modules (they are unchanged).
- The context profile in `graph_profiles_proto.py`: `types_from: "header"`, `node_fields` (the source note), and `list: "relations"`.
- The page (`graph_app_v2/edit-model.js`): `profileFor`, `relationsBetween`, `setHeader`, `copyDefinitions`, plus the header editor.
- A fix to the restore route: a refused restore now names the rules.

**Checks** (all pass):
- `cp26` to `cp29` (`_check.py`): 18, 25, 20, 19
- `cp28.test.mjs` and `cp29.test.mjs`: 9 and 5
- `cp28_browser.py` (headless Firefox, AC-1 from start to end): 14
- earlier rounds' checks, 80 JS tests, and the product graph-model tests

**Open for the owner** (`validation.md`, with start commands tested by the agent): the four outcome rows, decisions F2 to F11, and the carry-over table in the report. The agent's recommendations:

| # | Decision | Recommended |
|---|---|---|
| F2 | an empty tool | tighten `TYPE_SCHEMAS` (`toolbox_id` not empty) |
| F4 | context graphs kept before this design (no categories) | no migration, checked at Deploy |
| F6 | a header problem named first | an eighth rule `header`, first in the context set (extends D-634) |
| F7 | header changes in the record of changes | a `change_header` entry (IF-302) |
| F9 | shape, words and colour per category in the picture | CONTEXT, from a page-side table (D-429 (6)) |
| F10 | categories open, workflow types closed | yes |
| F11 | how much category editing is CONTEXT's | JSON text plus copy now; the form with BUILDER |

## Next steps
1. The owner validates round 06 (`validation.md`), decides F2 to F11 and the carry-over. The agent then applies the answers: decision rows from D-639, the report's carry-over, and the goal record.
2. Draft the IF-301 amendment (from A-225: header extras, `check_record` reading categories from the header, the kinds registry, `TYPE_SCHEMAS` if F2) and the `kinds` part of IF-104 v3 (shared with EDIT's A-210). Both go to the parent as a joint amendment (D-631).
3. Plan step 1a/1b of CONTEXT: high-level spec, then requirements, following plan-phase and agent-app-plan.

## Waiting for the owner
- [ ] Validation of round 06 and decisions F2 to F11 (see above).
- [ ] Push:
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context && git push -4 -u origin goal/v4.context`
  - `cd /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4 && git push -4`
- [ ] Optional: the two fingerprint boxes in round 06's `run.md`. Emacs `requirement-sign-name` is "Mal'Dun Finsterschreck", so `C-c r S` refuses cells naming "Stefan Reiterer": tick by hand, or set the name.

## Next free numbers
CONTEXT D-639, A-225; prototype CP31, ASM-18.

## Start prompt for the next session
> Continue Plan of G-V4.CONTEXT in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` (branch `goal/v4.context`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-context-round06-validation.md`, then the round 06 report and validation sheet in `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4/specs/mia/goals/G-V4/prototype/rounds/06/`. Load dev-workflow, plan-phase, agent-app, agent-app-plan. If the owner has filled `validation.md`, apply the answers (outcome rows, F2 to F11, the carry-over) as decision rows from D-639 and in the goal record; any decision still open is asked as a questionnaire, recommended option first. Then draft the IF-301 amendment and the `kinds` part of IF-104 v3. No model runs are needed. Do not push; hand the owner `git push -4`.
