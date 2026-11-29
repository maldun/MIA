# A-230: CONTEXT's page and API red tests, EDIT's checks after the merge, TD-120's target (G-V4.CONTEXT Plan step 4 part 2, 2026-11-29)

Status: **drafted by the agent, for the owner's approval** (D-655, D-656; open questions Q-1 to Q-6 below). Drafts in `specs/mia/amendments/A-230/` in the layout of the repository; installed by `tools/apply_amendment_a230.sh` (look by default, `--report` runs the staged checks on a scratch copy, `--do` installs). Written outside the implementing session (plan-phase step 4). Number A-230 (D-655); decisions from D-657 (none taken here).

## Why
- **D-655:** since the merge of `goal/v4` with EDIT (`4d48f26c`) 12 protected checks of EDIT were red on this branch, as planned: CONTEXT's eight rules refuse EDIT's fixture `ctx.one` (no categories, relations, source notes), and golden 13 ("before CONTEXT's merge": `not_editable`) no longer fits a branch where CONTEXT is being built.
- **D-656:** TD-120's target is built in CONTEXT: route 8 also names the record check's refusal, so the page withholds Keep while editing.
- **Plan step 4 part 2:** the page and API red tests of T-04 to T-07 (TC-API-069, 070, TC-GA-042 to 051, SMOKE-CONTEXT-001).

## What the script writes (every path)
| Installed path | Change |
|---|---|
| `contracts/IF-104-graph-api.md` | v3: the `context` entry after CONTEXT's merge (REQ-API-067, the labels of round 06); route 8's `refused` (TD-120); golden 13 marked "replaced by golden 16 at CONTEXT's merge"; golden 16 with `ctx.one`'s header; golden 17 new; a version-history row (no new version) |
| `tests/helpers/edit_fixtures.py` | `ctx.one` with two categories, one relation (IF-301 v6) and a source note on every item |
| `tests/helpers/graph_edit_page.mjs` | the JS seed of `ctx.one` the same way |
| `tests/helpers/mocks/if_104_v3_graph_api.py` | the context entry of REQ-API-067; a context graph checked with the v6 mock's eight rules (`RuleSetV6Mock`); the record check of a workflow graph's steps (v6 mock's `check_record`): route 8 names it as `refused` when no rule is broken, save and restore refuse `422 refused` |
| `tests/helpers/mocks/if_104_v3_graph_api.mjs` | the same in JavaScript: `contextReport` (a port of the v6 mock's rule set, field language included), `recordRefusal` (an empty tool of `transform`/`master`), route 8 with `refused` |
| `tests/acceptance/contract/test_if_104_v3_graph_api.py` | `ctx.one` with its header; golden 9's context entry; TC-IF-104-30 is golden 16 (was golden 13); TC-IF-104-35 golden 17 (new); `RealV3.check` |
| `tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs` | the same on the JS mock |
| `tests/acceptance/test_edit_backend.py` | TC-API-073 without the context entry (TC-API-069 checks it); TC-API-075 on `demo.one` (a kind in the registry without a profile, REQ-API-071) instead of `ctx.one` |
| `tests/acceptance/graph_edit_page.test.mjs` | TC-GA-065 and TC-GA-075 on `demo.one` instead of `ctx.one` |
| `tests/smoke/smoke_edit.py` | SMOKE-EDIT-001 expects `context` `editable: true` (the release after CONTEXT's merge) |
| `tests/acceptance/graph_view_page.test.mjs` | VIEW's TC-GA-025 on `swarm.one` only (Q-2) |
| `specs/mia/deferred.md` | TD-120: trigger met, target checks named, `done` at CONTEXT's merge (Status stays `open` until then; `trace_check.py` knows only open, done, dropped) |
| `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md` | rows and scenarios of TC-IF-104-28, 30, TC-API-073, 075 as above (not protected; installed with the checks so text and check agree) |
| `specs/mia/nodes/N-5-graph-app/test-spec.md` | rows and scenarios of TC-GA-025, 065, 075 as above (not protected, same reason) |
| `tests/helpers/context_edit_page.mjs` (new) | `ctx.lookup`, `ctx.other` of round 06 as JavaScript (equal to `tests/helpers/context_graphs.py`, checked on the scratch copy), `contextPage(open, setup)` |
| `tests/acceptance/test_context_api.py` (new) | TC-API-069, TC-API-070 (with TD-120's API part) |
| `tests/acceptance/context_edit_page.test.mjs` (new) | TC-GA-042 to 049 (TC-GA-043 with TD-120's page part) |
| `tests/acceptance/test_context_browser.py` (new) | TC-GA-050, TC-GA-051 (Firefox) |
| `tests/smoke/smoke_context.py` (new) | SMOKE-CONTEXT-001, read only (`--files DIR`, `--database URL`, or the deployment's database through `tools/smoke_in_stack.sh`) |
| `specs/mia/goals/G-V4.CONTEXT/test-requirements.md` | TR-CONTEXT-001 adds TC-IF-104-30, 35; TR-CONTEXT-008 widened by A-230's files (both back to Draft with History) |

Not protected, edited in place in this commit: `graph_app/context-look.js` (the only stub: `LOOK = null`), `tests/js/graph-editor.test.mjs` (REQ-GA-056 on `odd.plan`), `tests/js/graph-app-files.test.mjs` (the new file listed), `specs/mia/goals/G-V4.CONTEXT/test-spec.md` (TC-IF-104-35 added; TC-API-070, TC-GA-043, 049, 050 with History lines), `requirements.md` (REQ-GA-047 and REQ-GA-053: a proposed criterion beside the approved one, which stays in force until Q-1 and Q-3 are decided; the generated model is unchanged), `plan.md` (T-04, "State at the red commit" part 2).

EDIT's and VIEW's test requirements that name the changed checks: TR-EDIT-001 (exact profile: golden 9's context entry changes), TR-EDIT-002 (the golden store: `ctx.one`'s header), TR-EDIT-003 (stores), TR-EDIT-004 (the JS mock's rules: for a context graph now the eight of IF-301 v6), TR-EDIT-007 (EDIT's exception list; on this branch the list of changed protected files is TR-CONTEXT-008, as the handover says), TR-EDIT-010 (SMOKE-EDIT-001), TR-VIEW-002 and 004 for TC-GA-025. None of them is changed here.

## Page interface (an addition to `specs/mia/goals/G-V4.EDIT/page-interface-note.md`; the owner approves it with A-230)
The checks of T-05 and T-06 use these names; EDIT's note stays in force.
- **Editor controller:** `copyDefinitions(fromGraphId, categoryIds, relationNames)`: copies into the working copy's header, as one change (one undo step, one `change_header` entry per changed field); resolves after the page has drawn and the check answered. `state().working` of a context graph also holds `categories`, `relations` and `budget` (as stored when present).
- **Types from the header:** for a profile with `types_from: "header"` the kinds of a new step (`select[data-add-type]`, value the category ID, text its name) are the working copy's categories in header order; a new step's start content is `{type: <category ID>}`; a step's form has its category's fields, then the profile's `node_fields` (EDIT's `[data-form-field]`, label from the field).
- **Relation choice:** `[data-connect-field="relation"]` offers an empty option and the header's relations whose `from` lists the first end's category and `to` the second's; recomputed when the ends change (also by `connect(from, to)`). `[data-connect-note]` in the `connect` part: "No relation of this graph allows this connection." when none fits, empty otherwise.
- **Header part:** `[data-part=header]` only for a context graph, after `connect` and before `form` (a workflow graph keeps EDIT's seven parts): `textarea[data-header-text]` (the JSON of `{categories, relations, budget}`, applied on `change`), `[data-header-error]` (the message beside it; a refused text changes nothing and sends no check), `select[data-copy-from]` (the other context graphs of the list), `input[data-copy-categories]` and `input[data-copy-relations]` (IDs and names separated by commas), `#copy-add`, `[data-copy-message]` (names what the header already has).
- **Record refusal (TD-120):** `[data-refused="<rule>"]` in the `rules` part with the text `<rule>: <detail>` when route 8 answers `refused`; no `[data-rules-ok]` then; Keep disabled with EDIT's `[data-keep-note]`.
- **Look and legend:** `graph_app/context-look.js` exports `LOOK = {categories: {<id>: {shape, color}}, default: {shape, color}}` (`color` the name of a design token); `adapter.pictureOf({graph, steps, problems, look})` gives each step of a context graph `shape` and `color` from the table (default for a category it does not list) and the label `<step ID>\n<category name>` (a workflow graph is unchanged, whatever the table); `[data-legend]` in the picture area while a context graph is shown, one `[data-legend-item="<id>"]` per category of the drawn steps (header order) with the category name as text and `data-shape`, `data-color`; hidden or absent for any other graph.

## State on a scratch copy with A-230 installed (`bash tools/apply_amendment_a230.sh --report`)
- **New checks, red for the right reason:** TC-API-069 (context entry `editable: false`), TC-API-070 (the save is `422 not_editable`; its first check already answers `[budget ["budget"]]`), TC-GA-042 to 049 (assertions on the missing behaviour or the hook named: `textarea[data-header-text]`, `[data-legend]`), TC-GA-050 (`[data-legend]` not found), TC-GA-051 ("Edit is not offered: Kind: context. ..."). No import or collection error.
- **EDIT's 12 after the fix:** the mock side of every case green; TC-API-075 green; golden 10, 14, 15 green on files and PostgreSQL. Red until T-04 (by assertion): golden 9 (context entry) and golden 16 (`not_editable`) on files and PostgreSQL, plus the new golden 17 (no `refused`) — so of the 12, 8 are green at once and 4 (golden 9 and the old golden 13, now 16, on files and PostgreSQL) wait for T-04.
- **Unchanged neighbours:** EDIT's page checks 13/13, VIEW's 15/15, the IF-104 v1 and v2 suites, the JS unit tests 279/279, all node checks of `tests/acceptance` and `contract` (347 pass; the 8 red are TC-GA-042 to 049); `trace_check.py` gives no error that HEAD does not.
- **Reachable (scratch only):** a stand-in of T-04 (the context entry; route 8 calling `GraphModel._first_refusal`, skipping kinds without member tables) makes TC-API-069, 070, the whole v3 suite (18 cases) and EDIT's backend checks green; a rough stand-in of T-05/T-06 in the page makes TC-GA-042 to 049 green, and in Firefox TC-GA-050 and 051 (AC-1 ends with versions 2 and 3; each of the eight rule graphs gives the same report from the start check, the refused keep and the refused restore). The JS mock's context rules equal the Python v6 mock and the real rule set on 14 graphs (the 8 rule graphs, golden 39, `ctx.lookup`, `ctx.other`, three malformed ones). SMOKE-CONTEXT-001: green on VIEW's fixture store, red on a store with a bare context graph and an empty tool (both named).
- Found by the stand-ins, for the tasks: T-04's record check must not fail on a kind without member tables (500 for `demo.one`); T-06 must draw a step ID used twice once for a context graph too (VIEW's rule; Firefox never settled otherwise).

## Recalculated by hand
- **TC-GA-044** (relations offered): `ctx.lookup`'s relations are `supports` (from `source` to `claim`) and `about` (from `claim` to `topic`). From the new claim to `t.water` (a topic): `supports` needs the start in `[source]`, no; `about` needs the start in `[claim]` and the end in `[topic]`, yes: `["about"]`. From `s.book` (source) to `c.boil` (claim): `supports` yes, `about` no: `["supports"]`. From `t.water` (topic) to `c.boil`: neither lists `topic` as a start: `[]`, with the sentence.
- **TC-API-070** (versions): `ctx.lookup` saved once is version 1. Adding `cites` changes only `relations`, so the derived record has one entry (`change_header relations`) and version 2; a body without the three fields keeps the stored ones, and the changed text of `c.freeze` makes version 3 with three relations and budget 800 (ctx.lookup's budget, not golden 37's 2000).

## Questions for the owner (recommended option first; the tests follow the recommendation)
- **Q-1 (REQ-GA-047, TC-GA-043):** EDIT's form never applies a value that does not fit (REQ-GA-074), so clearing a required source note shows its message but cannot make the rule name the item. (a) **Recommended:** the criterion reads "clearing it shows the field's message and leaves the working copy as it was; a new step and a new connection without a note are named by `source_note`" (proposed in `requirements.md` beside the approved criterion). (b) The context form applies an empty note so the rule names it (differs from EDIT's form for workflow graphs).
- **Q-2 (REQ-GA-028 against REQ-GA-052):** VIEW's REQ-GA-028 draws every graph that is not a workflow graph in one neutral box, and its protected TC-GA-025 checks that on `ctx.small` (context); REQ-GA-052 gives context steps the look of their category. (a) **Recommended:** REQ-GA-028 is narrowed to kinds other than workflow and context (its text changed in N-5 at CONTEXT's merge, a joint item with VIEW), TC-GA-025 keeps `swarm.one` only (staged in A-230). (b) Keep REQ-GA-028 and let the look table's default be a box for every category of `ctx.small` (fragile: `source` is a category of both graphs).
- **Q-3 (REQ-GA-053, TC-GA-049):** the product page has no workflow legend (VIEW's labels say the kind), so "a workflow graph shows the workflow legend" cannot be checked. (a) **Recommended:** "shows no category legend" (proposed in `requirements.md` beside the approved criterion). (b) T-06 also adds a workflow legend (new behaviour in VIEW's area).
- **Q-4 (TC-GA-050):** a text field is an `input` of one line, so the 300-character payload with a new line shows there without it (everything else shows it literally). (a) **Recommended:** accept for now and check the field without the new line (as staged); a multi-line text field is a later item (BUILDER fills context graphs from documents). (b) T-05 makes text fields of the context profile multi-line.
- **Q-5 (IF-104 route 8, TD-120):** (a) **Recommended:** `refused` only when no rule is broken (what Keep would answer; "one cause, one item"; the existing `{"rules": []}` answers stay exact). (b) `refused` beside a non-empty rule report too.
- **Q-6 (numbers):** the contract case of TD-120 is TC-IF-104-35 (golden 17; 33 and 34 are EDITPLUS's golden 11 and 12), the API and page parts sit in TC-API-070 and TC-GA-043 as D-656 names them. (a) **Recommended:** as staged. (b) Other numbers from CONTEXT's block (none free in TC-API or TC-GA).

Observation, no question: the rule `duplicate_connection` compares the ends with `role` and `as`, not `relation`, so two connections between the same steps with different relations count as one twice in a context graph (IF-301 v4's rule, unchanged by v6). Not touched here.

## Install (owner)
```
cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context
bash tools/apply_amendment_a230.sh --report
bash tools/apply_amendment_a230.sh --do
git add contracts/IF-104-graph-api.md tests/helpers/edit_fixtures.py tests/helpers/graph_edit_page.mjs tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs tests/acceptance/test_edit_backend.py tests/acceptance/graph_edit_page.test.mjs tests/smoke/smoke_edit.py tests/acceptance/graph_view_page.test.mjs specs/mia/deferred.md specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/test-spec.md specs/mia/nodes/N-5-graph-app/test-spec.md tests/helpers/context_edit_page.mjs tests/acceptance/test_context_api.py tests/acceptance/context_edit_page.test.mjs tests/acceptance/test_context_browser.py tests/smoke/smoke_context.py specs/mia/goals/G-V4.CONTEXT/test-requirements.md
git commit -m "plan: CONTEXT red tests, page (A-230 installed)"
git push -4
```

## Sign-off
- [ ] Q-1 to Q-6 decided (decision records from D-657)
- [ ] Page interface approved (adds to EDIT's page-interface-note.md)
- [ ] A-230 approved and installed by the owner
