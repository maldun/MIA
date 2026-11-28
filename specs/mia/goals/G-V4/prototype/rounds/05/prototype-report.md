# Prototype report: G-V4, round 05 (G-V4.EDIT, MVP)

Status: Prototype (reviewable draft, no product guarantees until parts are `real`) · Location: `specs/mia/goals/G-V4/prototype/rounds/05/` · Code: worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4`, branch `prototype/g-v4`
Scope: the outcomes of G-V4.EDIT not tried in round 02 (`run.md`) · Budget: 5 checkpoints of about an hour · State: closed at CP23 by D-606 (2026-11-28), **reopened for CP24 and CP25 by D-609** (2026-11-28, under this round's authorized `run.md`): CP24 done on the current `prototype/g-v4` code (round 06 included); CP25 is `validation.md`, for the owner

## Question
Can one editor, which knows no kind of graph, build its forms, checks and choices from a description of the graph's kind that the backend gives (FR-92, D-403, D-404, D-471 (2)), refuse to change graphs of kinds it cannot edit (FR-72, FR-73, D-602), copy a step only within its kind (FR-94), and fit into VIEW's frame in a layout the owner chooses (FB-1)?

## Hard requirements (top-level only)
FR-68 to FR-74, FR-91, FR-92, FR-94, NFR-18 of `specs/mia/goals/G-V4.EDIT/top-level-spec.md`; OC-5, OC-7, OC-9 of `specs/mia/goals/G-V4.EDIT/goal.md`.

## What was built
- **Merge of `goal/v4`** at `5dd1ca13` (RULES, VIEW and TRANSFER merged) into `prototype/g-v4` (`58473fb3`). Conflicts in `graph_model.py` and `record_tables.py` taken from `goal/v4`. The prototype's `graph_rules_proto.check` now calls the product's `graph_rule_set.rule_report`, so round 05 uses the real rule set. cp8, cp9, cp10 and cp19 pass on the merged code.
- **CP21: the profile from the backend.**
  - `graph_profiles_proto.py` holds the editor profile per kind. For each kind it lists whether it is editable (and the reason when it is not), its node types with their fields and start content, and its connection fields. The rules and "runs" come from the product registry, `graph_rule_set.kinds()`.
  - Workflow carries the three types and the fields that round 02 hard-coded. Context is answered as not editable: "Editing context graphs comes with G-V4.CONTEXT." (D-602). A kind of the registry without a profile is answered as not editable too, so a new kind never opens an editor that knows nothing about it.
  - New route `GET /api/v2/kinds` (any logged-in account). The existing `GET /api/v2/toolbox` serves the choice list.
  - `graph_app_v2/edit-model.js` and `edit-panel.js` no longer name a type, field or role. Start content, form, checks, the tool picker's filter, the "add a step" choices and the connection fields all come from the profile. A field is `text`, `json`, `number` or `choice` (fixed options, or the toolbox with a filter). Nested fields use a path (`stop.max_seconds`), and `need_one_of` covers "a loop-controlling step needs a limit".
  - `app.js` loads the kinds answer with the toolbox answer. It disables "Edit this graph" with the reason for a kind that cannot be edited, and fills the edit bar's choices from the profile.
- **CP22: kinds the editor cannot change.**
  - `proto_checks/cp22_check.py` stores a context graph in two versions. It also writes a graph of kind `plan` (two versions) directly into the store's files, as a store of a newer program would hold it.
  - Both open with their kind named. Keep and restore sent anyway are refused, and nothing is written.
  - One guard in the prototype backend (`kind_refusal`) reads the same kinds answer as the page. It answers `422 unknown_kind` with the kind for a kind the registry does not have, and `422 not_editable` with the kind and the reason for a known kind whose profile is not editable.
  - The page disables "Edit this graph" (CP21) and hides the restore button and the copy form for such a graph.
  - Checked before the fix (6 of 13 failed), then 13 pass.
- **CP23: copy within the kind.**
  - `copy-step` compares the kinds of both graphs. Different kinds are refused with `422 kinds_differ`, naming `from_kind` and `to_kind`. The same kind that the editor cannot change gets CP22's refusal (`not_editable` or `unknown_kind`). Nothing is written in either graph.
  - The copy form offers only graphs of the source graph's kind, and says why a copy was refused.
  - `proto_checks/cp23_check.py`: 8 of 13 failed before the change, 13 pass after. `cp23.test.mjs` adds 2 checks. Round 02's `cp10` (independent copy, own history, names, rules, owner only, live store) is rerun: 20 pass.
  - The fixtures of CP22 moved to `proto_checks/cp22_check_fixtures.py`, so both checks share them.

- **CP24: the editing panel in VIEW's frame, two layouts** (D-609; `graph_app_edit/`, page `/edit/?layout=A|B`).
  - The page is VIEW's product page (`graph_app/`: frame, drawing, tokens, theme) with a copy of its `viewer.js` that has five hooks for the editor (`graph_app_edit/viewer.js`, marked `CP24`). The editor (`graph_app_edit/editor.js`) uses round 05/06's modules unchanged (`edit-model.js`, `edit-panel.js`, `undo-stack.js`, `change-log.js` of `graph_app_v2/`); the backend serves `graph_app_edit/`, then `graph_app/`, then `graph_app_v2/` under `/edit/` (`graph_proto_app.py`).
  - **Layout A, in place:** the actions row holds Edit, add step, connect, Categories and relations (context only), Undo, Redo, Keep, Discard, Save arrangement and Restore (on an older version). In edit mode the left column holds the rule report on top, the form, and the changes to keep with their reasons; the step list stays below them.
  - **Layout B, side panel:** in edit mode a third column right of the picture holds the rule report, add step, connect, the header button, the form, the changes, Keep and Discard; the actions row keeps Edit, Undo, Redo, Save arrangement and Restore; the left column stays read-only (a hint says where the form is).
  - A prototype switch in the actions row (`#layout-switch`, also `?layout=`) moves the same controls between the places, so the working copy, the form and the undo history survive a switch.
  - Both layouts edit a workflow graph and a context graph (round 06's categories as kinds of step, relations offered between categories, the source note, the header editor). Light and dark follow the main app's tokens.
  - Checks: `proto_checks/cp24.test.mjs` (6, fake DOM of the product's JS tests, read only) and `proto_checks/cp24_browser.py` (19, headless Firefox: AC-1 in a context graph, a workflow graph in edit mode, restore, in A light and B dark, and the switch). Screenshots `cp24-A-light-context.png`, `cp24-A-light-workflow.png`, `cp24-B-dark-context.png`, `cp24-B-dark-workflow.png`, `cp24-B-light-switched.png`.
  - Not placed: the copy of a step (G-V4.EDITPLUS since D-608; round 02's copy form stays on the old prototype page).

## Findings
1. **The round 02 forms come out of the profile unchanged.** Same fields, labels, start contents and messages for the three workflow types. The only visible difference is the internal field name of the stop limits (`stop.max_repetitions` instead of `max_repetitions`), which `cp8.test.mjs` now uses.
2. **A kind the program has never seen works from its description alone** (`cp21.test.mjs`: a made-up kind `demo` with a required text, a whole number, a fixed choice and a connection field `relation`). No word of the workflow kind appears in its panel. This is the evidence for D-403's "a new kind is a new profile, not a new editor".
3. **The start content of every workflow type keeps the rules of the step itself** (`step_kind`, `stop_limit`), and each tool field's filter finds entries in the toolbox (74 processing tools, 3 controllers).
4. **Inventory: places that still name the workflow kind** (for Plan; nothing protected was changed):

| Place | What it assumes | For Plan |
|---|---|---|
| `graph_app/step-marks.js` (product, VIEW) `WORKFLOW` shapes and words, the trust marks for `transform`/`master` | the shapes, words and marks of workflow types | shape, words and marks per type from the kinds answer. Today a context graph is drawn with workflow shapes (TC-GA-025, A-175); EDIT can take it from the profile, or leave it to CONTEXT |
| `graph_app/panel.js` (product, VIEW) the left column's `toolbox_id` row and trust rows for `transform`/`master` | a node has a tool | "a type with a tool field" from the profile; also the place of TD-93 |
| `graph_api_v2.py` (product, VIEW) `steps` of route 4: trust only for `transform`/`master`, `code` from the role `code` | the workflow types and role | stays workflow-only by nature (trust is about tools), or reads "has a tool field" from the same registry; for Plan with REQ-API-027 |
| `graph_app_v2/step-marks.js`, `adapter.js`, the drawing in `app.js` (prototype page) | as the product page | not carried: the product page replaces the prototype page |
| `graph_proto_app.py` `steps_info` (prototype backend) | as `graph_api_v2.py` | not carried |

5. **One question for IF-104 v3:** in the prototype the kinds answer is open to any logged-in account, because a guest's viewer could use the words and shapes too (finding 4, row 1). The editor itself is the owner's. Plan decides whether `kinds` is a read route (session) or an owner route.

6. **Without a guard, a context graph can be changed through the write routes.** Before CP22 the prototype kept a changed context graph as version 3 and restored version 1 as version 4, because the context rules held. VIEW's product backend (`graph_api_v2.py`, IF-104 v2 routes 9 and 10) behaves the same: it checks the rules of the graph's kind, not whether the editor may change that kind. The page offers no editor for it, so this is reachable only by calling the API directly. **For Plan (IF-104 v3):** a `not_editable` refusal on the backend, tied to the profile so that CONTEXT lifts it by adding the context profile; or the page only.
7. **A stored graph of an unknown kind cannot be opened: 500.** `graph_model.read_graph` (product, CORE) looks the member tables up by kind and raises `KeyError` for a kind it does not know. VIEW's `GraphReader` calls it, so FR-48 ("an unknown kind is shown read-only") does not hold for a stored graph today. VIEW's TC-GA-025 checks the page against the JS mock only. Such a graph only appears in a store written by a newer program, because the Storage layer refuses to store the header (cp19's finding). The prototype reads each member from whichever known table holds its record. **For Plan:** a change of CORE's read path (or a TD record), since EDIT's FR-72 and FR-73 need to open the graph before refusing.
8. **The refusals of an unknown kind were not one answer.** Before CP22 a keep gave `422 rules_broken` with the rule `unknown_kind`, and a restore gave `422 refused` with `schema_break`/`kind`. Now both give `422 unknown_kind` with the kind, which is what FR-72 and FR-73 ask ("refused with the reason unknown kind"). **For IF-104 v3:** two error rows, `unknown_kind` and `not_editable`, on routes 9, 10 and `copy-step`.
9. **Open for the owner:** saving the arrangement of a graph the editor cannot change is still allowed (FR-74: the arrangement is not a version and the same for everyone). Allow it (the owner can tidy a context graph's picture) or refuse it with the same guard?

10. **A workflow step could be copied into a context graph.** Before CP23 the copy was kept as a new version of `ctx.one`, because the context rules do not look at step types. A context step copied into a workflow graph was refused only through the rule `step_kind`, which says nothing about kinds. VIEW's product backend has no `copy-step` route (it is IF-104 v3, EDIT's), so this exists only in the prototype. **For IF-104 v3:** the `kinds_differ` row with both kinds, checked before the rules.
11. **The field checks of a profile live only in the page.** The rules check the graph, but nothing on the backend checks a node against its type's fields: a keep or a copy sent directly can carry, for example, a processing step without a tool, or a stop limit of `-1`. The run sheet asked that a copy keep the target profile's checks. Within one kind the content is the same as in the source graph, which the same keep path accepted, so CP23 adds nothing here. **For Plan:** whether the backend checks the fields of the profile on keep and copy (one more refusal, `invalid` with the field), or the page alone. Today the rule set is the only backend check (FR-70).
12. **Round 02's copy form offered context graphs as targets** (`cp10.test.mjs` expected `ctx.main`); D-403 came after round 02. The expectation was changed, with a second workflow target `plan.b` in the fixture so the form's checks still test two targets.

13. **The profile language may not fit context graphs (the owner's question, D-606).** In the stored form a context node's type is one of its graph's *categories*, each with a JSON schema the node must match (`graph_tables._context_node_refusal`, REQ-GTB-024). The profile of CP21 describes *fixed* node types per kind with simple fields. A context profile would need types read from the graph's categories and a form built from a JSON schema. CP21's made-up kind proved generality only for kinds of the fixed shape. **For CONTEXT's Plan:** how a node type and its fields are described (a per-graph list from the categories, forms from JSON schema), then EDIT's profile language and IF-104 v3 `kinds` follow it. The layouts proposed for CP24, for EDIT's Plan when it resumes: **A in place**: the actions row holds Edit, add step, connect, Undo, Redo, Keep, Discard, Save arrangement; the left column becomes the form with the rule report on top and the changes to keep below. **B side panel**: in edit mode a third column right of the picture holds rule report, add step, connect, form, changes, Keep and Discard; the actions row keeps Edit, Undo, Redo, Save arrangement; the left column stays read-only.

14. **The rule report scrolled out of view with a long form** in both layouts (first look at the screenshots, CP24). Fixed in the prototype: the rule report sticks at the top of its place, and in B Keep and Discard stick at the bottom. **For Plan:** the rule report and Keep stay in view while the form scrolls, in the chosen layout.
15. **A: the actions row takes three lines while editing** (add step, connect with its relation and source note, then the buttons) at 1500 px width, and the picture loses that height. The left column holds a long form (a tool list) together with the step list. Seen in `cp24-A-light-*.png`.
16. **B: the side panel takes a third of the width** (picture 684 px of 1500 in `cp24-B-dark-context.png`), and the left column is nearly empty while editing (the hint and the step list). The form has room, and the picture stays as high as when viewing.
17. **A: the left column keeps its heading "Selection"** while it holds the editor. **For Plan:** the heading says what the column holds in edit mode.
18. **Text typed for one graph stayed in the connect inputs for the next** (a context graph's source note became a workflow connection's `as`). Fixed in the prototype: Edit clears the inputs. **For Plan:** each Edit starts with empty inputs.
19. **The viewer needs an interface for the editor.** The copy of VIEW's `viewer.js` differs in five places: the selection goes to the editor while editing, the editor hears when a graph or version was opened, a working copy is drawn where the steps are, the places are read for the arrangement save, and the graph is opened again after a keep. **For Plan (EDIT):** these hooks become part of VIEW's product `viewer.js` (a change of VIEW's page in EDIT's task; VIEW's checks must stay green), not a second viewer.
20. **Tab order in B:** the side panel first came after the history and the status bar, because it was added last. Fixed: it sits after the picture in the page, the grid places it on the right. **For Plan:** the Tab order follows the reading order of the chosen layout.
21. **The prototype backend has no `store` route of IF-104 v2;** the CP24 page reads the store state from `/api/v2/status`. Not for Plan (the product backend has the route).

## Assumptions and choices the prototype made
| ID | Choice | Alternative | Why |
|---|---|---|---|
| ASM-9 | the profile lives in the backend, next to the registry of kinds; the page has no copy | a profile file shipped with the page | one place for kinds (D-404); a new kind needs no page release |
| ASM-10 | field names are paths into the node's data (`stop.max_seconds`) | a nested field type | keeps the form flat and the stored shape unchanged |
| ASM-11 | a kind of the registry without a profile is not editable | edit it with text fields only | an editor without a description could write content its rules never saw |
| ASM-12 | the kind guard comes before the conflict and shape checks of a keep | after them | the kind decides whether anything can be kept at all, so its reason is the one worth telling |
| ASM-18 | CP24: Restore sits in the actions row in both layouts, shown only on an older version of an editable kind | in the history row beside the version | the actions row is where the owner looks for what changes the graph |
| ASM-19 | CP24: the step list stays visible in edit mode in both layouts | hidden while editing | it is the keyboard path to a step's form (REQ-GA-041) |

## Prototype tests (run once here; the carry-over decision decides what happens)
| Check | Command | Result |
|---|---|---|
| CP21 kinds answer, profile consistency, the JSON copy | `/home/maldun/prog/Python/venvs/mia312/bin/python proto_checks/cp21_check.py` | 15 pass, 2026-11-27, Fedora host |
| CP21 profile-driven editor, a made-up kind | `node --test proto_checks/cp21.test.mjs` | 4 pass, 2026-11-27 |
| CP23 copy across kinds and within a kind the editor cannot change | `/home/maldun/prog/Python/venvs/mia312/bin/python proto_checks/cp23_check.py`; `node --test proto_checks/cp23.test.mjs` | 13 pass (8 failed before the change); 2 pass, 2026-11-28 |
| CP22 context and unknown kind: read, keep and restore refused, nothing written | `/home/maldun/prog/Python/venvs/mia312/bin/python proto_checks/cp22_check.py` | 13 pass (6 failed before the guard), 2026-11-28 |
| product tests touching the read path | `tests/test_graph_model_*.py` (4 files), `tests/acceptance/test_view_backend.py` | OK |
| round 02 and 04 regression after the merge | `cp8_check.py`, `cp9_check.py`, `cp10_check.py`, `cp11_check.py`, `cp19_check.py` | 24, 19, 20, 21, 14 pass |
| all prototype JS checks | `node --test "proto_checks/*.test.mjs"` | 66 pass (after CP23) |
| CP24 the two layouts on the fake DOM | `node --test proto_checks/cp24.test.mjs` | 6 pass, 2026-11-28 |
| CP24 browser walk, A light and B dark, the switch | `/home/maldun/prog/Python/venvs/mia312/bin/python proto_checks/cp24_browser.py` | 19 pass, 2026-11-28, Fedora host, headless Firefox |
| regression after CP24 | `node --test "proto_checks/*.test.mjs"`; `cp21`, `cp22`, `cp23`, `cp27`, `cp28`, `cp29` checks; `cp28_browser.py`; `node --test "tests/js/graph-*.test.mjs"` | 86 pass; 15, 12, 13, 25, 20, 19 pass; 14 pass; 55 pass (2026-11-28) |
