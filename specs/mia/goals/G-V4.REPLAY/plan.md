# Plan: G-V4.REPLAY (the record of changes in the graph app: shown, played back, compared)

**Goal:** `specs/mia/goals/G-V4.REPLAY/goal.md`   **Requirements:** `requirements.md` of this folder (REQ-GA-091 to REQ-GA-134, nine groups; approved by the owner, D-707, D-708)   **Checks:** `test-spec.md` (TC-GA-076 to TC-GA-111, TC-GA-033 unchanged, SMOKE-REPLAY-001, VAL-REPLAY-01; approved, D-715, D-716), `test-requirements.md` (TR-REPLAY-001 to 014; TR-REPLAY-013 changed by A-250 after D-718)   **Page names:** `page-interface-note.md` (approved, D-718 Q-1)   **Amendment:** A-250, the red tests (`specs/mia/amendments/A-250-note.md`), installed at `251598a5`, tag `plan-baseline-replay`   **Status:** Approved (2026-11-29, written by the agent, for the owner's plan gate)

Line of work `goal/v4.replay` (worktree `.claude/worktrees/goal-v4-replay`), merges into `goal/v4`; supervised. Seven tasks, all in one part (N-5 Graph app, the parts `changeList`, `playback`, `comparison` of the model, D-717). No interface change (D-691), no new dependency, no backend change: the page computes playback and comparison from routes 4, 5 and 7 as they are, and one contract check holds it to `apply_change` and `derive` of `graph_api_v2.py`.

**Order of the lines (D-693).** Implement starts after EDIT's merge into `goal/v4` (done) and `goal/v4` into this branch (`87d2e6db`, done). REPLAY runs beside G-V4.EDITPLUS (`goal/v4.editplus`, in Plan); whichever of the two merges into `goal/v4` second first merges `goal/v4` into its own branch and resolves the conflicts there. The same holds for G-V4.CONTEXT (`goal/v4.context`, T-04 to T-07 open): its page tasks change the shared page modules `viewer.js`, `api.js`, `app.js` and `drawing.js` (and `edit-model.js`, `editor.js`, `step-marks.js`, which REPLAY does not change); REPLAY changes `viewer.js` (the replay part's place and the drawing of a played graph), `api.js` (`changes()`), `app.js` (`createReplay` after `createEditor`) and `drawing.js` (the `change` field and its colours). Whoever merges second resolves, with both lines' checks green after the resolution (REPLAY's page, contract and browser checks; VIEW's and EDIT's checks; the other line's checks). EDITPLUS's numbers start at REQ-GA-140 and TC-GA-140 (D-706), so no ID clashes.

## Deployment and feedback (M51)
- **Current-state deployment:** the living MVP of G-V4 (T-LIVE-01, D-750 to D-755): it follows the head of `goal/v4` on http://127.0.0.1:8686 and https://localhost:8687, is refreshed after each local merge of a `goal/v4.*` branch by `tools/hooks/post-merge-living-mvp` (deploy command `deploy/deploy-current.sh [<commit>]`, record `specs/mia/deployment/current-state.md`, committed by the hook, D-752). REPLAY shows there only after its merge into `goal/v4`; before that its state on the branch is seen through the checks and a local server (`python -m MIA` from the parent folder on a throw-away files store), no deployment of its own.
- **Feedback slices:** none of its own: round 02 of the prototype (CP11, CP12, `prototype/g-v4` at `4e9b9777`) is the reference the owner already validated, and there is no new prototype round (D-694). After T-05 the replay part is complete on the branch; the owner may try it on a local server (optional, not a gate).
- **Smoke:** SMOKE-REPLAY-001 (`tests/smoke/smoke_replay.py`, installed with A-250) runs at Deploy on the live store, read only, on the graph with the most versions (D-712, TR-REPLAY-012); in T-07 it runs once on a local server only to show that it runs.
- **Validate:** VAL-REPLAY-01 is the first test run of G-V5 (parked, D-386).
- **Source of each fact (P26):** `requirements.md` of this folder (moved into N-5's node file at the merge); `page-interface-note.md` for the names the checks use; the generated block of `specs/mia/architecture.sysml` (`python3 -I tools/gen_node_requirements_model.py .`).

## Interface fixed by the red tests
`page-interface-note.md` (approved, D-718 Q-1): `graph_app/playback.js` `applyEntry(graph, entry)`, `playSpan({records, contents, from, to})`; `graph_app/comparison.js` `difference(before, after)`; `graph_app/replay.js` `createReplay({document, viewer, api})` with the controller's `state()`; `api.js` `changes(id)` (GET route 7); the hooks `[data-replay]`, `select[data-replay-from|to]`, `#replay-start|back|forward|end|compare`, `[data-replay-line]`, `[data-replay-error]`, `[data-replay-list]` with `[data-record-head]`, `[data-record-kind]`, `[data-entry]`, `[data-entry-text]`, `[data-reason]`, `[data-jump]`, `[data-difference]`; the drawing's `change` field; `window.graphReplayTest` (`state()`, `marks()`, `markColours()`). The names of the viewer's additions are Implement's (no check calls them).

## State at the red commit (`251598a5`, tag `plan-baseline-replay`)
Re-run by the agent on 2026-11-29 on this branch (node 22.22.0, venv `mia312`, Firefox headless through Playwright, podman with a local postgres:16; no model runs). The same state as A-250's note.

| Checks | State |
|---|---|
| `tests/acceptance/graph_replay_page.test.mjs`: TC-GA-076 to 078, 080 to 094, 096, 099, 102 to 104 (23) | 23 tests, 0 pass, 23 fail, 0 skipped: 22 at their first call with `graph_app/replay.js with createReplay is not written yet (page-interface-note.md section 1)`, TC-GA-089 with `graph_app/playback.js with applyEntry is not written yet`; the sequences were kept on the mock first |
| `tests/acceptance/test_replay_contract.py`: TC-GA-105, 106, 107 and the golden store's setup check (TR-REPLAY-004) | 4 run, 3 fail by assertion `graph_app/playback.js is not written yet` (the runner's), the setup check green: the golden store and the 20 seeded graphs were built |
| `tests/acceptance/test_replay_move.py`: TC-GA-108 | 1 run, 1 fail by the same runner assertion, after the move files → postgres:16 → files ran |
| `tests/acceptance/test_graph_replay_browser.py`: TC-GA-079, 095, 097, 098, 100, 101, 109, 110, 111 | 9 run, 9 fail at the first missing hook: `select[data-replay-from]` (4), `[data-replay]` (1), `[data-record-head="5"]` (1), `[data-entry="5.1"]` (1), `[data-replay-list]` (1), TC-GA-101 `select[data-replay-from] not reached by keyboard` (1); TC-GA-109's and 111's walk in EDIT's editor runs before that |
| `tests/smoke/smoke_replay.py`: SMOKE-REPLAY-001 | without a target `cannot run` (exit 2), as TR-REPLAY-012 says |
| TC-GA-033 (VIEW's, unchanged) and every other check | green at A-250's report (node suite 346 pass, 0 fail, 29 skipped; VIEW's browser checks 8 of 8, EDIT's 11 of 11; IF-104 v1, v2, v3 suites 10, 33, 15 OK); none failed on import or collection |

**Seeded generator (TR-REPLAY-005, D-713), recorded before any page code**, seeds 1 to 20 on a throw-away files store: 36 restores, 27 derived saves, 46 `change_header` entries, 119 `editor` entries with a reason and 112 without (minimums 5, 5, 10, 10, 10; no shortfall). Already passing: none of REPLAY's checks (the setup check of the golden store is not a check of the product).

## Tasks
| Task | Implements | Green when | Depends on |
|---|---|---|---|
| T-01 The change list, and the Node runner of `plant_defects.py` | REQ-GA-091 to 096 | TC-GA-076, 077, 078 (page), TC-GA-079 (browser) | A-250 installed |
| T-02 Playback step by step | REQ-GA-097 to 102 | TC-GA-080 to 084 (page) | T-01 |
| T-03 Span, jumps, the check at each boundary | REQ-GA-103 to 112 | TC-GA-085 to 092 (page) | T-02 |
| T-04 The comparison | REQ-GA-113 to 117 | TC-GA-093, 094, 096 (page), TC-GA-095 (browser) | T-02 |
| T-05 Layout, keyboard, read only | REQ-GA-118 to 127 | TC-GA-099, 102, 103, 104 (page), TC-GA-097, 098, 100, 101 (browser); TC-GA-033 still green | T-03, T-04 |
| T-06 The contract check, the seeded measure, the move | REQ-GA-128 to 131 | TC-GA-105, 106, 107 (contract), TC-GA-108 (contract, postgres:16) | T-03, T-04 |
| T-07 AC-1 to AC-3 end to end, smoke run once, packaging | REQ-GA-132 to 134 | TC-GA-109, 110, 111 (browser); SMOKE-REPLAY-001 runs on a local server; the release image holds the new modules | T-05, T-06 |

**Checked against A-250 and the approved interface.** The cut follows the groups of `requirements.md` (CL, PB, SJ + BC, CM, LY + RO, CC, AC) and puts every check of A-250 into exactly one task (36 checks; TC-GA-033 is VIEW's and only stays green). The handover's proposal is kept with one addition: T-01 also carries the Node runner of `plant_defects.py` (D-718 Q-5). **Why T-01, not T-06:** the first `.mjs` defect of TR-REPLAY-013 is T-02's (a removed step dropped at once → TC-GA-082), then T-03's, T-04's and T-05's; with the runner in T-06, four tasks could not meet their "Done when" and their defect runs would be done after the fact. T-01 is the first task and needs only the tool change before its own defect run (TC-GA-079 is a Python browser check, so T-01 also shows the runner leaves Python checks as they were). The contract checks TC-GA-105 and 106 read the same `playback.js` and `comparison.js` the page uses; they may turn green already with T-03 and T-04 (run there as feedback, not as done criteria); T-06 makes them, TC-GA-107 and TC-GA-108 green and records their defect runs. Seven tasks, each one sitting; no split proposed.

**Defect files (TR-REPLAY-013).** Each task writes `specs/mia/goals/G-V4.REPLAY/defects/T-0n.json` (the `plant_defects.py` format: `name`, `file`, `old`, `new`, `checks`) once its code exists, runs `python tools/plant_defects.py <file>` (every defect `CAUGHT`; the named check must be among the failing ones) and records the run in `implementation-log.md`. The files are the task's own (not protected).

### T-01: The change list, and the Node runner of `plant_defects.py`
- Implements: REQ-GA-091 to REQ-GA-096 (group CL)
- Tests to turn green: TC-GA-076, 077, 078 (page), TC-GA-079 (browser); unit tests of the runner in `tests/test_plant_defects.py` (free)
- Touches: `graph_app/replay.js` (new: `createReplay`, the replay part `[data-replay]` inside `[data-area=history-row]` beside the unchanged `[data-later=REPLAY]` line, the record mode: `[data-replay-list]` with `[data-record-head]`, `[data-record-kind]`, `[data-entry]`, `[data-entry-text]`, `[data-reason]`, all as text, following the version shown, D-700), `graph_app/api.js` (`changes(id)`, GET route 7), `graph_app/app.js` (`createReplay` after `createEditor`), `graph_app/viewer.js` (the place of the part and the version shown), `graph_app/graph.css` if the list needs a rule; unit tests in `tests/js/` (free); `tools/plant_defects.py` (a check ending in `.mjs` runs as `node --test <check>` from the root, its failing tests read from node's `not ok <n> - <name>` lines, the rest unchanged); `specs/mia/architecture.sysml` (the modules of `changeList`; `bash tools/check_sysml.sh` after the change)
- Reuses: round 02's `change-log.js` (`prototype/g-v4` at `4e9b9777`, reuse map R6) as the reference for the behaviour only, rewritten test-first, never copied
- Must not touch: protected material (`tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `contracts/`, `test-requirements.md`); the backend (`graph_api_v2.py`, `graph_model.py`, `graph_changes`, IF-104); VIEW's and EDIT's behaviour (the history list, the editor, the `[data-later=REPLAY]` line, TC-GA-033)
- Demonstrator after this task: on a local server, opening the history of a graph kept through the editor shows under the picture the record of the shown version: who, when, from which version, every change in words with its reason or `no reason given`
- Done when: the listed tests green; VIEW's and EDIT's node and browser checks green; TR-REPLAY-013 for this task: `defects/T-01.json` with "a reason set as HTML" (`[data-reason]` written through `innerHTML`) → TC-GA-079 CAUGHT, and one `.mjs` defect run through the new runner (e.g. the order of entries reversed → TC-GA-076) to show the runner reads node's failures, logged

### T-02: Playback step by step
- Implements: REQ-GA-097 to REQ-GA-102 (group PB)
- Tests to turn green: TC-GA-080 to 084 (page)
- Touches: `graph_app/playback.js` (new: `applyEntry` as `apply_change` plays an entry, `change_header` as A-213, never changing its input; `playSpan` for the span of one version), `graph_app/replay.js` (Start, Back, Forward, End, `[data-replay-line]`, leaving the playback back to the version shown before), `graph_app/viewer.js` (drawing a played graph with marks, places kept), `graph_app/drawing.js` (the `change` field and its word in the label; a removed step or connection drawn, marked `removed`, until the next step, D-702); unit tests in `tests/js/`; `specs/mia/architecture.sysml` (modules of `playback`)
- Reuses: round 02's `replay.js` (reuse map R4, R6), behaviour only, rewritten test-first
- Must not touch: protected material; the backend; what the viewer shows without a playback (VIEW's checks); `editor.js`, `edit-model.js` (EDIT's)
- Demonstrator: on a local server, Start plays the shown version's record from its start version one change at a time, forward and back, the changed step or connection marked
- Done when: the listed tests green; VIEW's and EDIT's checks green; TR-REPLAY-013: `defects/T-02.json` with "a removed step dropped at once" → TC-GA-082 CAUGHT (through the Node runner), logged

### T-03: Span, jumps, the check at each boundary
- Implements: REQ-GA-103 to REQ-GA-112 (groups SJ, BC)
- Tests to turn green: TC-GA-085 to 092 (page)
- Touches: `graph_app/playback.js` (`playSpan` over any span: records chained, boundaries `{version, identical}`, jumps `before_the_record`, `restore`, `mismatch`, `differs`, the span going on from the kept version, D-697), `graph_app/replay.js` (From and To, D-701: To only later than From; `[data-jump]`, `[data-replay-error]` after a failed route 4, 5 or 7, no step offered then), `graph_app/api.js` only if a route call is missing; unit tests in `tests/js/`
- Reuses: round 02's `replay.js`, behaviour only
- Must not touch: protected material; the backend; the fault wrapper (`tests/helpers/replay_faults.mjs` is protected)
- Demonstrator: on a local server, a span over several versions plays the records in between, names each version identical or not, and shows a restore or a version from before the record as a named jump
- Done when: the listed tests green; TC-GA-105 run as feedback; TR-REPLAY-013: `defects/T-03.json` with "the fit check taken out of the page's playback" → TC-GA-089 and TC-GA-090 CAUGHT, and "the boundary check always saying identical" → TC-GA-091 CAUGHT, logged (their TC-GA-105 part is T-06's)

### T-04: The comparison
- Implements: REQ-GA-113 to REQ-GA-117 (group CM)
- Tests to turn green: TC-GA-093, 094, 096 (page), TC-GA-095 (browser)
- Touches: `graph_app/comparison.js` (new: `difference` as `derive` gives it, in its order, the net difference), `graph_app/replay.js` (Compare, `[data-difference]`, `Version a and version b do not differ.`), `graph_app/viewer.js` and `graph_app/drawing.js` (both versions in one picture with the earlier one's places, the three marks with their own colours from the tokens), the three marks from the main app's existing tokens `--ok`, `--danger`, `--warn` (D-843: `graph_app/tokens.css` stays a byte copy, REQ-GA-014); unit tests; `specs/mia/architecture.sysml` (modules of `comparison`)
- Reuses: round 02's `compare.js` (reuse map R4), behaviour only; its gap (records in between instead of the net difference) is what TC-GA-093 guards
- Must not touch: protected material; the backend (IF-104 v1 `diff` stays as it is); VIEW's look tokens other than the three new ones
- Demonstrator: on a local server, Compare lists what differs between From and To with old and new content and marks it in one picture in three colours
- Done when: the listed tests green; TC-GA-106 run as feedback; TR-REPLAY-013: `defects/T-04.json` with "the comparison listing the records in between instead of the net difference" → TC-GA-093 CAUGHT, logged (its TC-GA-106 part is T-06's)

### T-05: Layout, keyboard, read only
- Implements: REQ-GA-118 to REQ-GA-127 (groups LY, RO)
- Tests to turn green: TC-GA-099, 102, 103, 104 (page), TC-GA-097, 098, 100, 101 (browser, 1280 × 800); TC-GA-033 stays green
- Touches: `graph_app/replay.js` (the current entry `aria-current="step"` and in view, controls reachable by keyboard, Start and Compare disabled while an editing session runs, D-705; no control that alters an entry, only GET requests), `graph_app/viewer.js` (the left column keeps the selection; places from the saved arrangement or the start version's layout, an added step placed without moving the others, D-696), `graph_app/graph.css`, `graph_app/history.js` only where the history row holds the part; unit tests
- Must not touch: protected material; the backend; the `[data-later=REPLAY]` line and its words (D-695, D-703); EDIT's editor state (REPLAY reads it, never sets it)
- Demonstrator: the replay part is complete on the branch: list and controls in the history row, keyboard use, nothing editable; the owner may try it on a local server (optional)
- Done when: the listed tests green; VIEW's and EDIT's browser checks green; TR-REPLAY-013: `defects/T-05.json` with "a delete control on an entry" → TC-GA-102 CAUGHT, "a save sent on End" → TC-GA-103 CAUGHT, "Start enabled while editing" → TC-GA-104 CAUGHT, logged

### T-06: The contract check, the seeded measure, the move
- Implements: REQ-GA-128 to REQ-GA-131 (group CC)
- Tests to turn green: TC-GA-105, 106, 107, TC-GA-108 (postgres:16 local, never pulled)
- Touches: `graph_app/playback.js`, `graph_app/comparison.js` only where the contract check finds a difference to the backend; each difference gets a unit test in `tests/js/` first (CLAUDE.md); nothing else
- Must not touch: protected material (the generator, the golden store, the runner); the backend: a difference is fixed on the page side, never by changing `apply_change` or `derive` (if the backend seems wrong: stop and report)
- Demonstrator: none new (the same page; the evidence is the contract check: zero differences on the golden store and on the 20 seeded graphs)
- Done when: the listed tests green; TR-REPLAY-013: `defects/T-06.json` with "the fit check taken out" and "the boundary check always saying identical" → TC-GA-105 CAUGHT, "the comparison listing the records in between" → TC-GA-106 CAUGHT, logged; a failing TC-GA-107 on a shortfall of the generator's counts is reported, never answered by other seeds (D-699, D-713)

### T-07: AC-1 to AC-3 end to end, smoke run once, packaging
- Implements: REQ-GA-132 to REQ-GA-134 (group AC)
- Tests to turn green: TC-GA-109, 110, 111 (browser); SMOKE-REPLAY-001 (installed with A-250) run once against a local server with sequence B, read only, its number logged (no bound; the measure that counts is at Deploy on the live store, D-712)
- Touches: nothing of the product unless an end-to-end check finds a difference; then the finding gets a test first (CLAUDE.md); `deploy/Containerfile` copies the whole tree (`COPY . MIA/`), so the release image holds `playback.js`, `comparison.js`, `replay.js` without a change: checked by listing `graph_app/` in a built image or in `deploy/build.sh`'s context
- Must not touch: protected material; the backend; the smoke check
- Demonstrator: the owner's three acceptance walks on a local server: three changes with reasons kept in the editor and played back to the kept version; two versions compared; no way to alter or delete a change
- Done when: the listed tests green; all of REPLAY's, VIEW's and EDIT's checks green, the node suite and the IF-104 v1 to v3 suites green; TR-REPLAY-013: `defects/T-07.json` with "a delete control on an entry" → TC-GA-111 CAUGHT, logged; the `@Implementation` status of `changeList`, `playback`, `comparison` set in `specs/mia/architecture.sysml` (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`)

## At the merge (Commit phase, not a task)
- Requirements REQ-GA-091 to REQ-GA-134 into N-5's node file (`specs/mia/nodes/N-5-graph-app/requirements.md`), checks TC-GA-076 to TC-GA-111, their scenarios, the edge inputs and the SMOKE-REPLAY-001 row into N-5's test spec (`specs/mia/nodes/N-5-graph-app/test-spec.md`); VAL-REPLAY-01 into the validation criteria; the model block regenerated (`python3 -I tools/gen_node_requirements_model.py .`).
- TR-REPLAY-001 to 014 into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table) through a script the owner runs, as for VIEW and EDIT; TR-REPLAY-013 is Draft since A-250 and needs the owner's Status first.
- `goal.md` of G-V4: REPLAY's Phases row; A-250 marked applied.
- Notes for other subgoals: EDITPLUS's numbers start at REQ-GA-140 and TC-GA-140 (D-706); the arrangement (FR-74) is EDITPLUS's and REPLAY only reads the saved one. BUILDER: the record of changes and its playback are the page's; a graph BUILDER writes without the editor gets a `derived` record (VIEW), shown and played as such.
- The living MVP refreshes itself after the merge into `goal/v4` (post-merge hook); SMOKE-REPLAY-001 at Deploy.

## Open points
- REPLAY's decision block D-690 to D-719 has only D-719 left; the next decision needs a new block from the owner (D-840 to D-869 was free on every branch on 2026-11-29; check again before use). Amendments A-251 to A-259 are free; REQ-GA and TC-GA up to 139 (D-706).
- TR-REPLAY-013 is Draft after A-250 (D-718 Q-3, Q-5): the owner sets its Status; its new wording (defects file per task, Node runner in T-01 or T-06) is what this plan follows (T-01).
- A-250's approval box in `specs/mia/amendments/A-250-note.md` is still empty (the install commit names it); the owner ticks it.

## Plan gate
- [x] Plan package approved by maldun (owner): goal, high-level spec, requirements (REQ-GA-091 to 134), checks and test code (A-250, installed at `251598a5`, tag `plan-baseline-replay`), page interface, and this task plan (T-01 to T-07, Node runner of `plant_defects.py` in T-01). Date: (Mal'Dun Finsterschreck, 2026-11-29)
