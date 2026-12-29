# Plan: G-V4.EDIT (the editor core in the graph app)

**Goal:** `specs/mia/goals/G-V4.EDIT/goal.md`   **Requirements:** `requirements.md` of this folder (REQ-API-069 to 078, REQ-WFM-172, REQ-GA-056 to 089, REQ-GA-043 changed; all groups accepted, D-623 to D-629, D-660, D-661, corrections D-662, D-671)   **Checks:** `test-spec.md` (TC-IF-104-28 to 32, TC-API-071 to 080, TC-WFM-192, TC-GA-052 to 073, TC-GA-039 changed, SMOKE-EDIT-001, VAL-EDIT-01), `test-requirements.md` (TR-EDIT-001 to 010)   **Page names:** `page-interface-note.md` (D-668)   **Contracts:** IF-104 v3 (A-210, installed `fc5fd66b`; mocks and suites `69993b7a`)   **Status:** Approved (2026-11-28, written by the agent, for the owner's plan gate)

Line of work `goal/v4.edit` (worktree `.claude/worktrees/goal-v4-edit`), merges into `goal/v4`; supervised. Seven tasks, backend first, then the page from the viewer's interface outwards (D-622). No new dependency, no new part beyond `editorCore` of N-5 (in the model since step 2).

**Order of the lines (D-608, D-631).** EDIT's core merges into `goal/v4` alone; CONTEXT's Implement and G-V4.EDITPLUS's Plan start after it. RUN's merge into `goal/v4` may come first; then `goal/v4` is merged into this branch before T-01 (IF-301 v5 does not change what EDIT uses).

## Deployment and feedback (M51)
- Environment for the current-state deployment: the owner's host with the G-V4 stack (deployment records of VIEW and TRANSFER). SMOKE-EDIT-001 runs there after the release is started, with two sessions the owner made in the browser (D-674).
- Feedback slices: the owner tried the editor on the prototype (round 05, CP21 to CP25, D-616 to D-619). After T-06 the owner can try layout B on the branch (optional, not a gate). The goal's Validate (VAL-EDIT-01, NFR-18) is the first test run of G-V5 (parked, D-386).
- Living prototype (M46): `specs/mia/goals/G-V4/prototype/status.md`; round 05 (`prototype/g-v4` at `4e9b9777`) is the reference for the profile, the guard and the editor modules carried over (D-616 carry-over), rewritten test-first, never copied.
- Source of each fact (P26): `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` (`python3 -I tools/gen_node_requirements_model.py .`) once the owner has set the requirements Approved.

## Before the first task (the owner)
1. Set the Status lines: the requirements (REQ-GA-073 and 075 again, D-662, D-671), TR-EDIT-001 to 010, HR-001 to HR-009 and the high-level spec's approval box; tick A-211's box.
2. If RUN is merged into `goal/v4` by then: merge `goal/v4` into this branch.
3. Tick the plan gate below. Then Implement starts in a fresh session on this branch (start prompt in the handover).

## Interface fixed by the red tests
- Backend: `graph_profiles.kinds_answer()` read at call time from `graph_rule_set.kinds()` (TC-API-073 patches the registry); routes 12 `kinds` (session, no store) and 13 `toolbox` (session) of `graph_api_v2.create_app`; the kind guard on routes 9 and 10 before the body; `change_header` derived and required; `graph_model.GraphModel.read_graph` of an unknown kind.
- Page: `graph_app/editor.js` `createEditor({document, viewer, api})` and its controller; the viewer's editor interface; the hooks and `window.graphEditTest` of `page-interface-note.md`; `api.js` `kinds`, `toolbox`, `check`, `save`, `restore`; the drawing's `setConnecting`, `onConnect`.

## State at the red commit (`dc68a738`, tag `plan-baseline-edit`)
| Checks | State |
|---|---|
| TC-IF-104-28 to 32 | mock cases green (Python 5, JS 5); real cases red (files and PostgreSQL: route missing or 501, guard missing, 500 on reading `odd.plan`, no `change_header`) |
| TC-API-071 to 078, TC-WFM-192 | red by assertion (501; 500 / `KeyError 'plan'`; a context graph restored as version 3; header fields taken; no `change_header`; `changes_do_not_match` not given) |
| TC-API-079, TC-API-080 | green already (VIEW refuses another account and gives the same rules on check, keep and restore); kept as regression checks of HR-008, HR-009 |
| TC-GA-052, 053, 055 to 057, 059, 061 to 065 | red: `not written` at `createEditor` |
| TC-GA-054, 060, 066 to 073, TC-GA-039 (changed) | red: `#edit-start not found` within 5 s |
| TC-GA-058 | red by assertion (a dropped step stays fixed) |
| SMOKE-EDIT-001 | red on a local server (kinds 501), GET only |

## Tasks
| Task | Implements | Green when | Depends on |
|---|---|---|---|
| T-01 Kinds and toolbox | REQ-API-069 to 073 | TC-IF-104-28, 29 (real); TC-API-071 to 074 | – |
| T-02 The guard, header fields, `change_header`, the read path | REQ-API-074 to 078, REQ-WFM-172 | TC-IF-104-30 to 32 (real); TC-API-075 to 078; TC-WFM-192 | T-01 |
| T-03 The viewer's editor interface and the drawing | REQ-GA-064; the interface of finding 19 | TC-GA-058; VIEW's checks green | – |
| T-04 The editor core | REQ-GA-056 to 063, 065 to 069, REQ-GA-043 (changed) | TC-GA-052, 053, 055 to 057, 059; TC-GA-054, 060; TC-GA-039 (changed) | T-02, T-03 |
| T-05 Restore, forms from the profile, kinds the editor cannot change | REQ-GA-070 to 078 | TC-GA-061 to 065 | T-04 |
| T-06 Layout B, look, keyboard, owner only, text | REQ-GA-079 to 087 | TC-GA-066 to 071 | T-05 |
| T-07 AC-1 and AC-2 end to end, the smoke check, packaging | REQ-GA-088, 089 | TC-GA-072, 073; TC-API-079, 080 still green; SMOKE-EDIT-001 green on a local server; the release image holds the new modules | T-06 |
| T-08 Fixes of Verify: one check at Edit, the status bar's edit state (A-213) | REQ-GA-090, REQ-GA-017 (changed) | TC-GA-074, 075; TC-IF-104-32 stays green on every side; all of EDIT's and VIEW's checks still green | T-07; A-213 installed by the owner |

### T-01: Kinds and toolbox
- Implements: REQ-API-069 to REQ-API-073
- Tests to turn green: TC-IF-104-28, 29 (real side, files and PostgreSQL), TC-API-071 to 074
- Touches: `graph_profiles.py` (the profile table: the workflow entry of TR-EDIT-001, D-614 (2); `context` fixed until CONTEXT, D-602; a kind without a profile not editable, ASM-11; read from `graph_rule_set.kinds()` at call time), `graph_api_v2.py` (routes 12, 13 replacing the 501 stubs; `kinds` answers without the store), unit tests `tests/test_graph_profiles.py`; `specs/mia/architecture.sysml` (`graphApiV2` modules)
- Reuses: `graph_profiles_proto.py` of `prototype/g-v4` at `4e9b9777`, rewritten test-first (D-663: the `master` tool message corrected)
- Must not touch: protected material; `graph_rule_set.py`; the v2 routes
- Demonstrator: `curl` as any logged-in account: `GET /api/v2/kinds` shows `workflow` editable, `context` not
- Done when: the listed tests green; the IF-104 v1 and v2 suites and VIEW's backend checks green

### T-02: The guard, header fields, `change_header`, the read path
- Implements: REQ-API-074 to REQ-API-078, REQ-WFM-172
- Tests to turn green: TC-IF-104-30 to 32 (real side), TC-API-075 to 078, TC-WFM-192 (files and PostgreSQL)
- Touches: `graph_api_v2.py` (one guard on save and restore reading `kinds_answer()`, before the body, ASM-12; header fields refused for a kind without them; `change_header` in the derived entries and in the play-back of the editor's list), `graph_model.py` (`read_graph` and the listing of a graph of an unknown kind: each member from the known table that holds its record, round 05 finding 7), unit tests
- Must not touch: protected material; the rules (`graph_rule_set.py`); IF-302 (`graph_changes` checks only that `entries` is a list)
- Done when: the listed tests green; TR-EDIT-006's runs for TC-API-075, 078 and 080 (guard removed, header entries not compared, the rules of another kind) each fail at least one check, logged in `implementation-log.md`; CORE's and VIEW's suites green

### T-03: The viewer's editor interface and the drawing
- Implements: REQ-GA-064; the viewer's editor interface (`page-interface-note.md` section 2, finding 19, D-616 F19)
- Tests to turn green: TC-GA-058; unit tests of the interface in `tests/js/` (free)
- Touches: `graph_app/viewer.js` (`onOpened`, `onSelection`, `drawWorking`, `positions`, `reopen`, `guardLeaving`, `decorateHistory`, `areas`), `graph_app/drawing.js` (no `fixed` on a dropped step; a saved place released once the picture has settled, D-670; `setConnecting`, `onConnect`); `tests/js/graph-drawing-scheme.test.mjs` line 54 changed test-first (not protected, D-670)
- Must not touch: protected material (VIEW's TC-GA-026 stays as it is); what the viewer shows without an editor
- Done when: TC-GA-058 green; VIEW's node and browser checks green (TC-GA-017 to 039, TC-GA-039 as before A-211's addition)

### T-04: The editor core
- Implements: REQ-GA-056 to REQ-GA-063, REQ-GA-065 to REQ-GA-069, REQ-GA-043 (changed)
- Tests to turn green: TC-GA-052, 053, 055, 056, 057, 059 (page); TC-GA-054, 060 and TC-GA-039 (changed) (browser)
- Touches: `graph_app/editor.js` (edit mode, working copy, entries with reasons, the check after each change, Keep with `expected_version`, conflict and refusals, Discard and leaving with the in-page confirmation, `beforeunload`), `graph_app/edit-model.js`, `graph_app/undo-stack.js` (new, round 05's modules rewritten test-first), `graph_app/api.js` (`check`, `save`, `restore` replacing the stubs), `graph_app/app.js`; unit tests in `tests/js/`
- Must not touch: protected material; the profile (T-05 reads it; T-04 uses the workflow types through the kinds answer only, HR-001)
- Done when: the listed tests green; TR-EDIT-006's runs for TC-GA-055, 057, 059, 060 logged; VIEW's checks green

### T-05: Restore, forms from the profile, kinds the editor cannot change
- Implements: REQ-GA-070 to REQ-GA-078
- Tests to turn green: TC-GA-061 to 065
- Touches: `graph_app/editor.js`, `graph_app/edit-model.js` (forms, checks and `need_one_of` from the profile, the other-fields text with `type`, D-662; the tool choice from the toolbox answer), `graph_app/edit-panel.js` (new, round 05's rewritten test-first), `graph_app/api.js` (`kinds`, `toolbox`); unit tests
- Must not touch: protected material; any kind, type or field name in the page code (HR-001)
- Done when: the listed tests green; TR-EDIT-006's run for TC-GA-064 (one workflow word in the panel's code path) logged

### T-06: Layout B, look, keyboard, owner only, text
- Implements: REQ-GA-079 to REQ-GA-087
- Tests to turn green: TC-GA-066 to 071
- Touches: `graph_app/editor.js` (the side panel and its parts, the left column's hint, the focus order with the actions row before the picture, D-672), `graph_app/graph.css` (layout B, sticky rule report and Keep, F14; colours only from `tokens.css`), `graph_app/index.html` if the grid needs it
- Must not touch: protected material; `tokens.css` (the copy of the main app's tokens)
- Done when: the listed tests green; TR-EDIT-006's run for TC-GA-070 (Edit for every account) and TR-EDIT-008's `innerHTML` try for TC-GA-071 logged. Optional feedback slice: the owner opens the branch's page in Firefox (layout B, light and dark)

### T-07: AC-1 and AC-2 end to end, the smoke check, packaging
- Implements: REQ-GA-088, REQ-GA-089
- Tests to turn green: TC-GA-072, 073; TC-API-079, 080 stay green; SMOKE-EDIT-001 run on a local server (green)
- Touches: nothing of the product unless a walk finds a difference; then the finding gets a test first (CLAUDE.md). Packaging: the release image copies the whole repository (`deploy/Containerfile` `COPY . MIA/`) and the graph app's container serves `graph_app/` as a folder (`deploy/compose.yaml`), so `graph_profiles.py` and the new page modules come with it; checked by building the image and listing `graph_app/` and `graph_profiles.py` inside it
- Done when: the listed checks green; TR-EDIT-006's run for TC-GA-072 (a save on every change) logged; the whole suite on the venv `mia312` green (`python -m unittest discover -s tests`, `node --test "tests/js/*.test.mjs"` and the acceptance node checks)

### T-08: Fixes of Verify: one check at Edit, the status bar's edit state (amendment A-213)
- Implements: REQ-GA-090 (D-681, V-3), REQ-GA-017 (changed) (D-682, V-5); for V-9 nothing in the product: the real backend already plays back `change_header` as IF-104 v3's interpretation says, and A-213 changes only the v3 mocks (installed by the owner)
- Tests to turn green: TC-GA-074, TC-GA-075 (page); TC-IF-104-32 stays green on the mocks and on the real side (files and PostgreSQL); TC-GA-021 and every other check of VIEW and EDIT stay green
- Touches: `graph_app/editor.js` (`edit()` sends the start check through the path of REQ-GA-061 and resolves after its answer; until a check answered the rule report says neither a rule nor "No rule is broken."; the edit-state word in the status bar), `graph_app/store-note.js` and `graph_app/viewer.js` only as far as the status line needs it (the viewer without the editor keeps `read-only`); unit tests in `tests/js/` (not protected; `tests/js/store-note.test.mjs` changed test-first if `graphStatus` changes)
- Must not touch: protected material (`tests/acceptance/`, `tests/helpers/` with the mocks, `tests/smoke/`, `contracts/`, `test-requirements.md`, `deferred.md`); the backend (`graph_api_v2.py`, `graph_profiles.py`); TD-120's target (route 8 with the record check, D-680: after EDIT's merge)
- Demonstrator after this task: Edit on a stored graph that breaks a rule names the rule at once, and the status bar says `editing` during a session and `editable` after Keep or Discard
- Done when: the listed tests green; a TR-EDIT-006 run logged (the start check removed: TC-GA-074 fails; the status word fixed to `read-only`: TC-GA-075 fails); the whole node suite and EDIT's browser checks green
- Afterwards: a short re-verify of T-08 and A-213 by a fresh reviewer (the diff since the verification report's commit `0f1e202e`, the A-213 checks, the protected-material diff with A-213's exceptions); the verification report is signed after T-08 and that re-verify, not before (D-681)

## Open points before the gate
- Numbers: EDIT continues with D-676 (range D-660 to D-689), A-212; the task cut accepted (D-675); TD numbers from TD-99 are shared with CONTEXT (none needed so far).
- G-V4.EDITPLUS plans after EDIT's merge; it corrects golden 11 and 12 (D-673) and builds `copy-step` (route 14) on the v3 mocks EDIT installed.

## At the merge (Commit phase, not a task)
- Move the requirements into the node files: REQ-API-069 to 078 into N-2.1, REQ-WFM-172 into N-2.3, REQ-GA-056 to 089 into N-5; replace the text of REQ-GA-043 with the approved change; checks, scenarios and the smoke row into the node test specs; TR-EDIT-001 to 010 into `specs/mia/test-requirements.md` through an owner-run script; regenerate the model block.
- Mark A-210 and A-211 applied in `G-V4/goal.md` (Joint amendments).
- Notes for other subgoals: CONTEXT fills the `context` profile and switches the field lists to IF-301 v6 (D-614 (2)); EDITPLUS builds the arrangement save (REQ-GA-043 changes again), `copy-step` and the live store.

## Plan gate
- [X] Plan package approved by maldun (owner): goal, high-level spec, requirements, checks and test code (red tests at `plan-baseline-edit`). Date: 2026-11-29
