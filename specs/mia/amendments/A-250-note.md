# A-250: REPLAY's red tests (G-V4.REPLAY, Plan step 4, 2026-11-29)

Status: **proposed**, for the owner's approval (its open points decided by D-718); the box below is the owner's to tick. Written in a test session outside the implementing session (TR-REPLAY-014). A-250 is REPLAY's first amendment number (block A-250 to A-259); it was kept for an IF-104 v4 that D-691 made unnecessary.

- From: Plan step 4 of G-V4.REPLAY, after EDIT's merge into `goal/v4` and that merge into `goal/v4.replay` (`87d2e6db`; D-693). Sources: `test-spec.md` (TC-GA-076 to 111, SMOKE-REPLAY-001; approved D-715, D-716), `test-requirements.md` (TR-REPLAY-001 to 014, approved), D-709 to D-714 (named parts, golden store with golden 4, 6, 15, viewport 1280 × 800, smoke on the live store at Deploy, generator minimums, REPLAY's own fault wrapper).
- What: 13 **new** protected files, and one changed protected spec after D-718: `specs/mia/goals/G-V4.REPLAY/test-requirements.md` (TR-REPLAY-013, staged as `specs/mia/amendments/A-250/G-V4.REPLAY-test-requirements.md`, since the deny rule also covers a copy at the mirrored path); the IF-104 v3 mocks and suites, VIEW's and EDIT's checks (TC-GA-033 included) stay byte-identical (D-695, D-714).
- Why staged: the protected folders are denied to agents; the owner installs with `tools/apply_amendment_a250.sh --do`.
- Also written (unprotected, in place): `specs/mia/goals/G-V4.REPLAY/page-interface-note.md` (the module, controller, hook and drawing names the checks use; approved as named by D-718, Q-1).

## The checks and their files
| File (installed path) | Checks | Level, stage |
|---|---|---|
| `tests/acceptance/graph_replay_page.test.mjs` | TC-GA-076 to 078, 080 to 094, 096, 099, 102 to 104 (23) | page, 1 (`node --test`, fake DOM, IF-104 v3 JS mock unchanged) |
| `tests/acceptance/test_replay_contract.py` | TC-GA-105, 106, 107, and the golden store's setup check (TR-REPLAY-004) | contract, 1 (real backend on a files store; the page's `playback.js` and `comparison.js` under Node) |
| `tests/acceptance/test_replay_move.py` | TC-GA-108 | contract, 2 (files → throw-away postgres:16 → files, TRANSFER's `move_store` unchanged) |
| `tests/acceptance/test_graph_replay_browser.py` | TC-GA-079, 095, 097, 098, 100, 101, 109, 110, 111 | browser, 2 (Firefox headless, Playwright, 1280 × 800) |
| `tests/smoke/smoke_replay.py` | SMOKE-REPLAY-001 | smoke, Deploy (read only, `MIA_SMOKE_OWNER_COOKIE`) |
| `tests/helpers/replay_sequences.json` | the sequences A, B, C, D, D', E, K of TR-REPLAY-002, one file for the page, contract and browser checks | data |
| `tests/helpers/replay_page.mjs` | the mock with `owner`, keeping a sequence through routes 9 and 10, the page with viewer, editor and replay part, hook readers, named-part matching (D-709) | helper |
| `tests/helpers/replay_faults.mjs`, `replay_faults.py` | REPLAY's own fault wrapper F1 to F5 with call counters (TR-REPLAY-003, 008, D-714) | helper |
| `tests/helpers/replay_sequences.py` | keeps a sequence through routes 9 and 10 (Python, browser) | helper |
| `tests/helpers/replay_contract.py`, `replay_contract_runner.mjs` | the golden store of TR-REPLAY-004 (IF-104 v3 suite's `golden_store` loaded from its file, then golden 4, 6, 15 and one editor `change_header`), the Node runner of the page's modules, the comparisons | helper |
| `tests/helpers/replay_generator.py` | the seeded generator of TR-REPLAY-005 (seeds 1 to 20, 2 to 10 versions, 1 to 8 entries, D-713's minimums, 20 draws per version, seed 1 twice) | helper |
| VIEW's TC-GA-033 | unchanged, in `tests/acceptance/test_graph_view_browser.py` (REQ-GA-123) | browser |

Every check carries its requirement markers, an ID-first docstring with an `Example:` line and Given / When / Then comments; `test_doc_check.py`: 0 errors, 0 warnings on the five check files.

## The red state (2026-11-29)
Scratch copy `/tmp/claude-1000/-home-maldun-prog-Python-MIA--claude-worktrees-goal-v4/9d168a46-cce1-4dc0-898c-e312f2176660/scratchpad/a250red` (`git archive` of `goal/v4.replay` at `87d2e6db`, the drafts installed), venv `mia312`, node 22.22.0, Firefox 157.0 headless (Playwright), no model runs.

| Check | Red for this reason |
|---|---|
| the 23 page checks | each fails at its first call: `graph_app/replay.js with createReplay is not written yet (G-V4.REPLAY page-interface-note.md section 1)` (TC-GA-089: `graph_app/playback.js with applyEntry is not written yet`); the sequences were kept on the mock first (setup green) |
| TC-GA-105, 106, 107 | assertion from the runner: `graph_app/playback.js is not written yet (page-interface-note.md section 1)`; the golden store and the 20 seeded graphs were built (setup check green) |
| TC-GA-108 | the same runner assertion, after the move files → PostgreSQL → files ran (postgres:16 local) |
| the 9 browser checks | the first missing hook, named: `[data-replay] select[data-replay-from] not found`, `[data-replay] [data-record-head="5"] not found`, `[data-replay] [data-entry="5.1"] not found`, `[data-area=history-row] [data-replay] [data-replay-list] not found`, TC-GA-101 `[data-replay] select[data-replay-from] not reached by keyboard`; TC-GA-109's and 111's walk in EDIT's editor runs green before that |
| SMOKE-REPLAY-001 | without a target: `cannot run` (exit 2), as TR-REPLAY-012 says |

No check fails on import or collection. **Nothing green turned red:** the node suite (`tests/js`, `tests/acceptance/*.test.mjs`, `tests/acceptance/contract/*.test.mjs`) 346 pass, 0 fail, 29 skipped without the drafts and the same 346 pass, 29 skipped plus REPLAY's 23 red with them; VIEW's and EDIT's browser checks and the IF-104 v1, v2 and v3 suites: see the table of the run below.

| Check that must stay green (drafts installed) | Result |
|---|---|
| node suite without REPLAY's file | 346 pass, 0 fail, 29 skipped (as without the drafts) |
| `tests/acceptance/test_graph_view_browser.py` (VIEW, TC-GA-033 included) | 8 of 8 OK |
| `tests/acceptance/test_graph_edit_browser.py` (EDIT) | 11 of 11 OK |
| IF-104 v1, v2, v3 suites (Python; v2 and v3 on the mock, files and PostgreSQL) | 10, 33, 15 OK (PostgreSQL ran, no clash) |

## The expected values are reachable (scratch-only stand-ins)
In a second scratch copy (`.../scratchpad/a250`) throw-away modules were written (`.../scratchpad/standins/`: `playback.js`, `comparison.js`, `replay.js`, and small changes to the scratch copies of `viewer.js`, `api.js` (`changes()`), `app.js`); none of it is in the repository. With them: **23 of 23 page checks, 4 of 4 contract checks, TC-GA-108 and 9 of 9 browser checks green**; SMOKE-REPLAY-001 measured on a local server with sequence B (median 0.66 s over 3 runs, only GET requests). Writing the stand-ins found four mistakes in the checks, fixed before this note: a dot after a version number was not a word end for the named-part match; TC-GA-080 expected the drawing without `e2` right after its removal (D-702 keeps it drawn for one step); TC-GA-099 read a class the fake DOM does not match; the browser checks did not wait for Start, Compare and End to finish.

Planted defects in the stand-ins (TR-REPLAY-013's list, as far as stand-ins allow): the fit check taken out → TC-GA-089, 090, 105 red; the boundary always identical → TC-GA-091, 105 red; a removed step dropped at once → TC-GA-080, 082, 099 red; Start enabled while editing → TC-GA-104 red. **TC-GA-107 cannot catch "the boundary always identical"** (its generated records are all correct); see question 3.

## One expected value recalculated by hand (TC-GA-093)
Sequence D: version 3 of `cp2.multi` is `var.in` (`{"type": "data", "value": "x"}`) → `step.write` (`{"type": "transform", "toolbox_id": "t3"}`) → `var.out`, connections `e1`, `e2`, description `a small workflow`. Version 6 is version 4's content with `var.note` (`{"type": "data", "value": "n"}`) added, `e2` removed, the tool `t5`, description `a compared workflow`; `var.tmp` of version 5 is not in it. `derive` lists removed connections whose ends stay first (`e2`, ends `step.write` → `var.out`), then removed steps (none), added steps (`var.note`), changed steps (`step.write`: `toolbox_id` `t3` → `t5`; `t4` of version 4 does not show, since the comparison is net), added and changed connections (none), last the header (`description`). So four lines: `removed connection e2: step.write → var.out`, `added step var.note` (type `data`), `changed step step.write: toolbox_id: "t3" → "t5"`, `changed the description: "a small workflow" → "a compared workflow"` — the values of TC-GA-093. `derive` of the backend on the two contents gives the same four entries (run once). The states of sequence A after entries 1, 2, 3 (TC-GA-080) were also computed by hand and equal `apply_change`'s (TR-REPLAY-002).

## Deviations and open points (decided by the owner, D-718, 2026-11-29, all as recommended)
1. **The page interface** (`page-interface-note.md`): module names `playback.js` (`applyEntry`, `playSpan`), `comparison.js` (`difference`), `replay.js` (`createReplay`, `state()`), `api.js` `changes()`, the hooks of its section 3, the drawing's `change` field, and `window.graphReplayTest`. The checks fix these names; nothing in the approved specs named them.
2. **F1 and F2 at contract level** act on sequence B kept on a third throw-away store, not on the golden store (TR-REPLAY-003 names "version 6 of sequence B"; the golden store has no sequence B and TR-REPLAY-004 fixes its content).
3. **TR-REPLAY-013** paired the defect "the boundary check always saying identical" with TC-GA-091 and TC-GA-107; TC-GA-107 plays only correct records and cannot catch it (TC-GA-091 and TC-GA-105's F2 part do). D-718: paired with TC-GA-091 and TC-GA-105, TC-GA-107 out of its Applies to, the defects file per task (Q-5); TR-REPLAY-013 back to Draft with a History line, in the staged spec.
4. **TC-GA-107's "every version explained"** also counts a `mismatch` or `differs` jump as a problem (a correct record must play without one); TR-REPLAY-005's "byte-identical records" of seed 1 are compared without `time` (the clock's, not the generator's). The reason counts of D-713 are counted over the entries of `editor` records.
5. **plant_defects.py** runs every check with Python; the page checks are Node files, and the defects' `old` texts can only be written once the code exists. The defect list of TR-REPLAY-013 is therefore recorded here and in `plan.md`'s tasks, not as a JSON file; the task that builds the behaviour writes the JSON, and a small Node runner lets `tools/plant_defects.py` run the `.mjs` checks (D-718, Q-5: a tool change within T-01 or T-06, to be named in step 5's `plan.md`).
6. TC-GA-109 selects the connection `e1` by a click at its middle with the connections drawn straight (the view setting), since EDIT's page offers no other way to select a connection.

## How to install
```
bash tools/apply_amendment_a250.sh            # look: 13 files MISSING, 1 DIFFERS; --do writes them (--readable, --full)
bash tools/apply_amendment_a250.sh --report   # the staged checks on a scratch copy of HEAD (changes nothing here)
bash tools/apply_amendment_a250.sh --do       # install, then run the checks
git add tests/helpers/replay_sequences.json tests/helpers/replay_sequences.py tests/helpers/replay_page.mjs tests/helpers/replay_faults.mjs \
        tests/helpers/replay_faults.py tests/helpers/replay_contract.py tests/helpers/replay_contract_runner.mjs tests/helpers/replay_generator.py \
        tests/acceptance/graph_replay_page.test.mjs tests/acceptance/test_replay_contract.py tests/acceptance/test_replay_move.py \
        tests/acceptance/test_graph_replay_browser.py tests/smoke/smoke_replay.py specs/mia/goals/G-V4.REPLAY/test-requirements.md
git commit -m "plan: A-250 installed (red tests of REPLAY, TR-REPLAY-013 by D-718)"
git tag plan-baseline-replay
```
`--do` writes exactly these 14 paths: `tests/helpers/replay_sequences.json`, `tests/helpers/replay_sequences.py`, `tests/helpers/replay_page.mjs`, `tests/helpers/replay_faults.mjs`, `tests/helpers/replay_faults.py`, `tests/helpers/replay_contract.py`, `tests/helpers/replay_contract_runner.mjs`, `tests/helpers/replay_generator.py`, `tests/acceptance/graph_replay_page.test.mjs`, `tests/acceptance/test_replay_contract.py`, `tests/acceptance/test_replay_move.py`, `tests/acceptance/test_graph_replay_browser.py`, `tests/smoke/smoke_replay.py`, and the changed `specs/mia/goals/G-V4.REPLAY/test-requirements.md`. `--report` writes only into a new temporary folder, removed at its end.

- Approval: [ ] the owner
