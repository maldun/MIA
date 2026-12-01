# Handover: G-V4.CONTEXT Plan step 4, part 2, the page and API red tests (2026-11-29)

For a **session of its own** (plan-phase: the red tests are not written by a session that implements). Read `CLAUDE.md` and this file. Part 1 (backend) is installed (A-225, `plan-baseline-context`); T-01 to T-03 are done (`specs/mia/goals/G-V4.CONTEXT/implementation-log.md`). This part fixes the page functions and the API entries that T-04 to T-07 implement.

Ways of working: decisions as a questionnaire, recommended option first, then the steps per answer; full absolute paths; the owner signs and ticks, never the agent; only the owner pushes (`git push -4`); grep the review logs before asking.

## Preconditions (check before writing anything; stop if one fails)
1. Done 2026-11-29: EDIT is merged into `goal/v4` (`25bf33b6`), and `goal/v4` into `goal/v4.context` (`4d48f26c`). For that merge see the conflict notes in `handover-2026-11-29-g-v4-context-t04.md` (order, step 2); it can be done at the start of this session if the owner asks, as a commit of its own before any test is written.
2. On the merged branch: `graph_profiles.py`, `tests/helpers/mocks/if_104_v3_graph_api.py` and `.mjs`, `tests/helpers/graph_edit_page.mjs`, `tests/acceptance/graph_edit_page.test.mjs` and `tests/acceptance/test_graph_edit_browser.py` exist, and IF-104 v3 carries A-213's `change_header` interpretation (`contracts/IF-104-graph-api.md`).

## What to write (staged, not installed)
Inputs: `specs/mia/goals/G-V4.CONTEXT/test-spec.md` (rows TC-API-069, 070, TC-GA-042 to 051, SMOKE-CONTEXT-001, and their scenarios), `test-requirements.md` (TR-CONTEXT-001, 002, 004, 005, 006, 009, 010), `requirements.md` (REQ-API-067, 068, REQ-GA-046 to 055), `specs/mia/amendments/A-226-note.md` (CONTEXT's part of IF-104 v3), EDIT's `specs/mia/goals/G-V4.EDIT/page-interface-note.md` (the hooks the page tests may use; with D-685's `showEditState` and `[data-rules-unchecked]` added at EDIT's merge).

1. **API (TC-API-069, 070):** acceptance tests on the v3 backend over a throw-away files store (TR-CONTEXT-004), in the style of EDIT's `tests/acceptance/test_edit_backend.py`; `ctx.lookup` from `tests/helpers/context_graphs.py` (part 1). TC-API-070's save of a new relation goes through the route's `change_header` as A-213 states it.
2. **Page (TC-GA-042 to 049):** checks on the IF-104 v3 mock (TR-CONTEXT-005), in the style of `tests/acceptance/graph_edit_page.test.mjs` and its helper `tests/helpers/graph_edit_page.mjs`. They fix the page functions of T-05 and T-06 (types from the header, the source note, relations the ends allow, the header text editor, the copy from another graph, the look table, the legend); name each function or hook the first time a test needs it, and list them in a short interface section for the owner (they extend EDIT's note, so the owner approves them with this amendment).
3. **Browser (TC-GA-050, 051):** Firefox checks in the style of `tests/acceptance/test_graph_edit_browser.py` (TR-CONTEXT-006); TC-GA-050 with the payloads of TR-CONTEXT-009.
4. **Smoke (SMOKE-CONTEXT-001):** `tests/smoke/smoke_context.py`, read only on the live store (TR-CONTEXT-010); runnable with `tools/smoke_in_stack.sh`; on the branch it runs only against a copy of a store (plan.md T-07).
5. Mock changes, if the v3 mock lacks CONTEXT's part (the `context` entry of `kinds`, the header fields in the body): staged beside the tests, so mock and real side agree (as A-213 did).
6. Minimal stubs only where an import would fail; run everything: red for the right reason (assertion or a missing hook named by the check), never an import or collection error. Show that the expected values are reachable (as part 1 did with the v6 mock, scratch only).
7. Recalculate one expected value by hand and show it to the owner.

Protected folders are denied to agents: stage everything under `specs/mia/amendments/<A-number>/` in the tree layout of the repository and write `tools/apply_amendment_<a-number>.sh` after `tools/apply_amendment_a213.sh` on the merged branch (look by default, `--do` installs, `--report` runs the staged checks). Number: CONTEXT's block was A-225 to A-228, A-229 is used (D-653); the number is **A-230** (D-655). Next free decision D-656 (CONTEXT stays below D-660).

Use the `local-coder` skill to have the local model type test files once fixtures and every assertion are fixed in its instruction; diff its output against `test-spec.md`.

## Also in this amendment: EDIT's 12 red checks (D-655)
Since the merge of `goal/v4` with EDIT (`4d48f26c`), 12 protected checks of EDIT are red on this branch, **as planned** (D-655): 11 cases of `tests/acceptance/contract/test_if_104_v3_graph_api.py` (files, mock, postgres) and TC-API-075 in `tests/acceptance/test_edit_backend.py`. One cause: CONTEXT's eight rules refuse EDIT's fixture `ctx.one` (`tests/helpers/edit_fixtures.py`, copied into the suite's golden store): no categories, relations or source notes. The amendment of this step (**A-230**, named in D-655) fixes them together with the page and API tests:
- `ctx.one` gets a valid IF-301 v6 header and a source note on every item (fixture and the suite's golden store, both v3 mocks if they seed it);
- IF-104 v3's golden 13 ("before CONTEXT's merge": `not_editable`) gives way to golden 16 ("after CONTEXT's merge": a header change makes a version) in the contract text, the suites (Python and JS) and TC-IF-104-30; TC-API-075's expectation follows;
- EDIT's test requirements that name these checks (TR-EDIT-007's exception list is EDIT's; on this branch the list of changed protected files goes into TR-CONTEXT-008) are named in the note;
- done when: the 12 are green again with the amendment installed, and the IF-104 v1 to v3 and EDIT's backend suites are green.

## Decisions to ask (one questionnaire, before writing tests)
- **TD-120's trigger** (EDIT's D-680, D-684; signed `e98798a5`): route 8 reports only the rule set, so a record refusal (also an empty `toolbox_id`, REQ-GTB-067, and a context step that misses a required field of its category) shows first on Keep. CONTEXT's page edits context graphs through the same route. Options: build the target now (route 8 also reports the record check; then TC-API-070 / TC-GA-043 or a new check covers it, and T-04 implements it), or keep TD-120 open with a new trigger (e.g. EDITPLUS's Plan). Record the answer as a decision, and in TD-120 (protected: staged).
- Anything the scenarios leave open once written against EDIT's real modules (grep `specs/mia/review-log.md` first).

## Then
- Commit the staged files ("test: CONTEXT red tests, page and API (staged for A-xxx)") with a note `specs/mia/amendments/A-xxx-note.md` (what, why, the diffs, the red state); fill part 2 of "State at the red commit" in `plan.md`.
- Hand the owner, naming every path the script writes: `bash tools/apply_amendment_<a-number>.sh --report`, then `--do`, the `git add` line, the commit "plan: CONTEXT red tests, page" and the push.
- Then T-04 in a fresh session (start prompt in `handover-2026-11-29-g-v4-context-t04.md`).

## Start prompt
```
Write the page and API red tests of G-V4.CONTEXT (Plan step 4, part 2) in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context
(branch goal/v4.context). Read CLAUDE.md and specs/mia/handover-2026-11-29-g-v4-context-red-tests-page.md, then the inputs it names;
load dev-workflow, plan-phase and local-coder. Check the preconditions first (EDIT merged into goal/v4, goal/v4 into this branch);
stop if not. Ask the owner the questionnaire of the handover before writing tests. Next free decision D-656; the amendment is A-230. Do not push.
```
