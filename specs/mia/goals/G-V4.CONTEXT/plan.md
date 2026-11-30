# Plan: G-V4.CONTEXT (context graphs with their own categories, relations and budget, edited in the graph app)

**Goal:** `specs/mia/goals/G-V4.CONTEXT/goal.md`   **Requirements:** `requirements.md` of this folder (REQ-GTB-061 to 072, REQ-WFM-169 to 171, REQ-API-067, 068, REQ-GA-046 to 055; changes of REQ-GTB-035 and REQ-WFM-156; approved by the owner 2026-11-28)   **Checks:** `test-spec.md` (37 checks, SMOKE-CONTEXT-001), `test-requirements.md` (TR-CONTEXT-001 to 010, approved)   **Contracts:** IF-301 v6 (A-225), IF-104 v3 with CONTEXT's part (A-226 inside EDIT's A-210)   **Status:** Approved (written by the agent 2026-11-28; plan gate ticked by the owner 2026-11-28, D-648)

Line of work `goal/v4.context` (worktree `.claude/worktrees/goal-v4-context`), merges into `goal/v4`; supervised; one line (D-646 (2)). Seven tasks. No new dependency, no new part: the graph tables, the rule set, the graph model and the API change; the page gets the part `contextEditing` on EDIT's editor core.

**Order of the lines (D-631, D-644, D-646).** IF-301 v6 is written on RUN's v5, so A-225 is installed after RUN's merge into `goal/v4`. CONTEXT's Implement starts after EDIT's editor core (with IF-104 v3, A-210 and A-226) is merged into `goal/v4`, and `goal/v4` is merged into this branch. The backend red tests can be staged before that; the page red tests only after it, because the page modules they call are EDIT's.

## Deployment and feedback (M51)
- Environment for the current-state deployment: the owner's host with the G-V4 stack, as VIEW and TRANSFER (deployment records of G-V4). SMOKE-CONTEXT-001 runs there before the release: the live store holds no context graph without categories or source notes and no empty tool (D-639 F2, F4).
- Feedback slices: none of its own; the owner tried the design on the prototype (round 06, D-645). The goal's Validate is the first test run of G-V5 (parked, D-386).
- Living prototype (M46): `specs/mia/goals/G-V4/prototype/status.md`; round 06 (`prototype/g-v4` at `079eb7e9`) is the reference for the rules, the header and the page functions carried over (D-640). The prototype page is not the product page (its own stylesheet, 2026-11-28); only the product page counts (TR-CONTEXT-006).
- Source of each fact (P26): `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` (`python3 -I tools/gen_node_requirements_model.py .`).

## Before the first task (the owner)
1. ~~Sign HR-008 and date the high-level spec~~: done 2026-11-28.
2. After RUN's merge into `goal/v4`: merge `goal/v4` into this branch; the agent rebases A-225's text on the merged v5 if it changed (D-644: unchanged so far).
3. Step 4, part 1, in a session of its own (start prompt in `handover-2026-11-28-g-v4-context-red-tests.md`): the backend red tests, staged in `specs/mia/amendments/A-225/tests/` (protected folders are denied to agents): the IF-301 v6 contract suite and mock, the changed files of TR-CONTEXT-008, the acceptance tests of TC-GTB-055 to 069 and TC-WFM-189 to 191, 174; the generator of TR-CONTEXT-003 with its recorded counts.
4. `bash tools/apply_amendment_a225.sh --do` (written in step 4 like A-187's script: IF-301 v6 text, suite, mock, the staged tests), commit "plan: A-225 installed (red tests of CONTEXT, backend)".
5. After EDIT's core is merged into `goal/v4` and `goal/v4` into this branch: step 4, part 2, in a session of its own: the page and API red tests (TC-API-069, 070, TC-GA-042 to 051) against EDIT's modules and the IF-104 v3 mock; installed by the owner the same way; commit "plan: CONTEXT red tests, page".
6. Tag `plan-baseline-context`; tick the plan gate below. Then Implement starts in a fresh session on this branch.

## Interface fixed by the red tests
- `graph_tables.fields_to_schema(type_id, fields, need_one_of=None, closed=False)` and `graph_tables.category_schemas(header)` as IF-301 v6 says; `check_record("graphs", …)` refuses a malformed context header as `schema_break` naming the first part (REQ-GTB-062); `TYPE_SCHEMAS` derived from the field lists of the three workflow types (REQ-GTB-067, HR-008).
- `graph_rule_set.kinds()["context"]["rules"]` = the eight of REQ-GTB-035; `rule_report` of a context graph reads `categories`, `relations`, `budget` at the top of the stored form.
- `GraphModel.save_graph(graph)` keeps `categories`, `relations`, `budget` of a context graph in the header (`HEADER` per kind); `read_graph(graph_id, version)` gives them at the top; each context step is checked against `category_schemas` of its own graph (REQ-WFM-169 to 171).
- The `context` entry of the `kinds` answer and the header fields of the graph body of IF-104 v3 (REQ-API-067, 068); the page functions are fixed by part 2 of step 4, on EDIT's modules.

## State at the red commit
To be filled at each install: which checks are red for the right reason (assertion, not import), which already pass (none expected), the counts of TR-CONTEXT-003 recorded before any schema change.

Part 1 (backend), staged 2026-11-28 in `specs/mia/amendments/A-225/tests/`, shown on a scratch copy with `tools/apply_amendment_a225.sh --do` (venv mia312):
- Red by assertion: TC-GTB-056, 061, 063 to 069; TC-WFM-174, 189 to 191; TC-IF-301-41, 43 to 46 (real side); TC-GTB-037 and TC-IF-301-27 (real side; the context list of eight).
- Red by `NotImplementedError` of the stubs `graph_tables.fields_to_schema` and `category_schemas`: TC-GTB-057, 058, 059, 060, 062; TC-IF-301-42 (real side). No import or collection error.
- Already green: TC-GTB-055 (today's header check accepts every header; it turns meaningful with TC-GTB-056); the mock side of TC-IF-301-41 to 46 and of the v4 suite; the v1, v2 and v5 suites.
- The same tests with the v6 mock laid over `graph_tables` and `graph_rule_set` (scratch only): TC-GTB-055 to 069 and TC-GTB-037 to 045 green, so the expected values are reachable.
- TR-CONTEXT-003: 1,500 steps; counts with TYPE_SCHEMAS of v5 recorded in TC-GTB-062 (`RECORDED_COUNTS`): data accepted 257, extra 50, parameters 193; transform accepted 181, extra 39, toolbox_id 280; master accepted 23, extra 39, stop 17, stop.max_repetitions 202, stop.max_seconds 70, task 24, toolbox_id 125.
- Settled by D-649 (A-227 drafted 2026-11-29, `specs/mia/amendments/A-227-note.md`, installed with A-225 by the same script): the older context fixtures get the header, relations and source notes of IF-301 v6. After the install, besides the reds above: the exact read-backs of `context.cp13` (TC-WFM-165, 169: 28 subtests; TC-WFM-177: 2) stay red until T-03 keeps the header (the owner's point in the note). TC-GTB-056's relation case uses `ctx.lookup`'s header and the unknown category `person` (D-650).

Part 2 (page and API), staged 2026-11-29 in `specs/mia/amendments/A-230/` (note `specs/mia/amendments/A-230-note.md`, D-655, D-656), shown on a scratch copy with `bash tools/apply_amendment_a230.sh --report` (venv mia312, node 22.22.0, Firefox 157 through Playwright):
- Red by assertion or a missing hook named: TC-API-069 (the context entry is still `editable: false`); TC-API-070 (the save is `422 not_editable`; its first check of `budget` 0 already answers as expected); TC-GA-042 to 049 (8 of 8: no types from the header, no relation choice, no header part, no `copyDefinitions`, no look table, no legend); TC-GA-050 (no `[data-legend]`), TC-GA-051 ("Edit is not offered: Kind: context ..."). No import or collection error; the only stub is `graph_app/context-look.js` (`LOOK = null`).
- EDIT's 12 checks (D-655) with the fixed fixture and golden: green on the mock side of every case, TC-API-075 green, and on files and PostgreSQL golden 10, 14, 15 green; red until T-04 on files and PostgreSQL: golden 9 (TC-IF-104-28, the context entry), golden 16 (TC-IF-104-30, `not_editable`) and the new golden 17 (TC-IF-104-35, no `refused` in route 8) — 6 cases. EDIT's 13 page checks, VIEW's 15, the JS unit tests (279), the IF-104 v1 and v2 suites: green.
- Reachable (scratch only, stand-ins of T-04 to T-06 in a second copy): with `graph_profiles._CONTEXT` set to REQ-API-067's entry and route 8 naming `GraphModel._first_refusal`, TC-API-069, 070, the whole v3 suite (18 cases on mock, files, PostgreSQL) and EDIT's backend checks are green; with a rough page stand-in (types from the header, relation choice, header part, copy, refusal, look table, legend) TC-GA-042 to 049 are green, and TC-GA-050 and 051 are green in Firefox (AC-1 to versions 2 and 3; the eight rule graphs give equal reports from the check, the refused keep and the refused restore). The JS mock's context rules give the same report as the Python v6 mock and the real rule set on 14 graphs. SMOKE-CONTEXT-001 is green on VIEW's fixture store and red (2 graphs named) on a store with a bare context graph and an empty tool.
- Free tests changed with it (not protected): `tests/js/graph-editor.test.mjs` (REQ-GA-056 on `odd.plan` instead of `ctx.one`), `tests/js/graph-app-files.test.mjs` (the file `context-look.js`).

## Tasks
| Task | Implements | Green when | Depends on |
|---|---|---|---|
| T-01 IF-301 v6 in the graph tables: header, field language, no empty tool | REQ-GTB-061 to 067 | TC-GTB-055 to 062; TC-IF-301-41, 42, 46 (both sides) | A-225 installed |
| T-02 The eight rules of the context kind | REQ-GTB-035, REQ-GTB-068 to 072 | TC-GTB-063 to 069; TC-IF-301-43 to 45; the ten runs of TR-CONTEXT-007; the check of `tests/test_graph_model_rule_set.py` red under the eight rules (D-651) | T-01 |
| T-03 The graph model keeps the header | REQ-WFM-169 to 171, REQ-WFM-156 | TC-WFM-189 to 191, TC-WFM-174; TC-WFM-165, 169, 177 (red from A-227's install until the header is kept, D-651) | T-02 |
| T-04 The API's context entries | REQ-API-067, 068; TD-120's target (D-656) | TC-API-069, 070; TC-IF-104-28, 30, 35 on files and PostgreSQL | T-03; EDIT's core merged; A-230 installed |
| T-05 Editing a context graph in the page | REQ-GA-046 to 051 | TC-GA-042 to 047 | T-04; page red tests installed |
| T-06 The look per category, content as text | REQ-GA-052 to 054 | TC-GA-048 to 050 | T-05 |
| T-07 AC-1 end to end and the smoke check | REQ-GA-055 | TC-GA-051; SMOKE-CONTEXT-001 runs read only on a copy of a store | T-06 |

### T-01: IF-301 v6 in the graph tables
- Implements: REQ-GTB-061 to REQ-GTB-067
- Tests to turn green: TC-GTB-055 to 062, TC-IF-301-41, 42, 46 (real side; the mock side is green at install)
- Touches: `graph_tables.py` (the field language from `graph_context_proto.py`, `fields_to_schema`, `category_schemas`, the context header check, `TYPE_SCHEMAS` from the field lists of the three workflow types); new unit tests `tests/test_graph_field_language.py`; `specs/mia/architecture.sysml` (the operations of `graph_tables.py`)
- Reuses: `graph_context_proto.py` (`fields_to_schema`, `header_problem`) and `graph_profiles_proto.py` (the workflow field lists) of `prototype/g-v4` at `079eb7e9`, rewritten test-first, not copied (plan-phase rule)
- Must not touch: protected material; `graph_rule_set.py` (T-02); `graph_model.py` (T-03)
- Demonstrator after this task: `python -c "import graph_tables as g; print(g.check_record('graph_nodes', {'id': 'g/t', 'data': {'type': 'transform', 'toolbox_id': ''}}))"` prints `schema_break toolbox_id`
- Done when: the listed tests green, the v1 to v5 suites green, TC-GTB-062 shows 0 differences on all 1,520 steps

### T-02: The eight rules of the context kind
- Implements: REQ-GTB-035 (changed), REQ-GTB-068 to REQ-GTB-072
- Tests to turn green: TC-GTB-063 to 069, TC-IF-301-43 to 45 (real side)
- Touches: `graph_rule_set.py` (the context entry of the registry; the rules `header`, `category`, `budget`, `source_note`, `relation` from `graph_context_proto.report`, with D-641's "one cause, one item"); unit tests `tests/test_graph_rule_set.py` (free; the expected list changes with A-225)
- Must not touch: protected material; the workflow rules and their order (REQ-GTB-034); `graph_model.py`
- Demonstrator: `python -c "import graph_rule_set as r; print(r.kinds()['context']['rules'])"` prints the eight names
- Done when: the listed tests green; each of the ten runs of TR-CONTEXT-007 (a rule or an exception removed) makes at least one check fail, logged in `implementation-log.md`

### T-03: The graph model keeps the header
- Implements: REQ-WFM-169 to REQ-WFM-171, REQ-WFM-156 (changed criterion)
- Tests to turn green: TC-WFM-189 to 191, TC-WFM-174
- Touches: `graph_model.py` (`HEADER` per kind; `_write` and `read_graph` with the header fields of a context graph; the context step check fed from `category_schemas` of the graph's own header), unit tests `tests/test_graph_model_context.py`
- Reuses: `ContextGraphModel` of round 06 as the reference for the behaviour, not its code (it copied 12 lines of `_write`, prototype finding 3)
- Must not touch: protected material; the routes (T-04)
- Done when: the listed tests green; the CORE and RULES suites green

### T-04: The API's context entries
- Implements: REQ-API-067, REQ-API-068; TD-120's target (D-656: route 8 names the record check's refusal when no rule is broken)
- Tests to turn green: TC-API-069, 070; TC-IF-104-28 (golden 9), 30 (golden 16) and 35 (golden 17) on files and PostgreSQL (A-230)
- Touches: the profile table of the `kinds` answer (EDIT's module, the `context` entry only), `graph_api_v2.py` (the header fields of a context graph in the body of check and save; route 8's record check, which skips a kind without member tables: a stand-in that did not skip answered 500 for `demo.one` in TC-API-075)
- Must not touch: protected material; EDIT's routes and the record of changes (`change_header` is EDIT's, D-646 (1))
- Done when: the listed tests green; EDIT's IF-104 v3 contract suite green

### T-05: Editing a context graph in the page
- Implements: REQ-GA-046 to REQ-GA-051
- Tests to turn green: TC-GA-042 to 047
- Touches: the page modules of EDIT's editor core where the context profile is read (types from the header, the source note, relations the ends allow), a header text editor and the copy from another graph (from round 06's `profileFor`, `relationsBetween`, `setHeader`, `copyDefinitions`, rewritten test-first); the part `contextEditing` in `specs/mia/architecture.sysml` gets its modules
- Must not touch: protected material; the workflow profile and EDIT's core behaviour (undo, keep, restore, conflicts)
- Done when: the listed tests green; EDIT's page tests and VIEW's page tests green

### T-06: The look per category, content as text
- Implements: REQ-GA-052 to REQ-GA-054
- Tests to turn green: TC-GA-048 to 050
- Touches: a page-side look table (shape, colour per category, a default), the drawing of a context graph and its legend (VIEW's `drawing.js` and `step-marks.js` read the table for the kind `context` only), the text paths of the context profile
- Must not touch: protected material; the workflow look and legend (VIEW's checks stay green)
- Done when: the listed tests green; TC-GA-050's check fails once on a page that sets `innerHTML` from one field (TR-CONTEXT-009, logged)

### T-07: AC-1 end to end and the smoke check
- Implements: REQ-GA-055
- Tests to turn green: TC-GA-051; SMOKE-CONTEXT-001 written as `tests/smoke/smoke_context.py` (installed with the page red tests) and run once on a copy of a store on the branch
- Touches: nothing of the product unless TC-GA-051 finds a difference; then the finding gets a test first (CLAUDE.md)
- Done when: TC-GA-051 green; the smoke check reports the graphs of a test store that break it and nothing on a clean one

## Open points before the gate
- ~~HR-008 still Draft~~: signed 2026-11-28.
- Numbers: CONTEXT took D-630 to D-647 and A-225, A-226; next free A-227; deferrals start at TD-99 (RUN took TD-96 to 98); the session `mia-69` may use D-648 and up (agreed 2026-11-28).
- EDIT's Plan resumes after this plan gate (D-606, D-631); its A-210 takes A-226 in, and REPLAY's agreement to A-226 is asked there (D-644).

## At the merge (Commit phase, not a task)
- Move the requirements into the node files: REQ-GTB-061 to 072 into N-3.2, REQ-WFM-169 to 171 into N-2.3, REQ-API-067, 068 into N-2.1, REQ-GA-046 to 055 into N-5; replace the text of REQ-GTB-035 and the criterion of REQ-WFM-156 with the approved changes; checks, scenarios and the smoke row into the node test specs; TR-CONTEXT-001 to 010 into `specs/mia/test-requirements.md` through an owner-run script; regenerate the model block.
- `contracts/IF-301-graph-tables.md` is v6 since the install of A-225; mark A-225 applied in `G-V4/goal.md` (Joint amendments).
- Notes for other subgoals: EDIT builds `change_header` and restore with the rule report (A-226); BUILDER decides the pinned context graph and stale testbenches (its goal record, Open points); a later VIEW slice takes FR-97.

## Plan gate
- [X] Plan package approved by maldun (owner): goal, high-level spec, requirements, checks and test code (backend red tests staged in `specs/mia/amendments/A-225/tests/`, page red tests after EDIT's core). Date: 2026-11-28
