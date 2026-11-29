# Implementation log: G-V4.REPLAY

Goal: G-V4.REPLAY   Line of work: goal/v4.replay   Supervision: supervised (plan gate ticked by the owner, 2026-11-29)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The change list, and the Node runner of `plant_defects.py` | done | see `git log` ("feat(graph-app): T-01 the change list; Node runner for plant_defects") | TC-GA-076, 077, 078 (page); TC-GA-079 (browser, Firefox headless 1280 x 800); `tests/test_plant_defects.py` 7/7; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 370 pass, 14 fail (REPLAY's later checks), 29 skipped; unit suite 2708 tests OK | TR-REPLAY-013 run for T-01 logged, each defect caught; shared page modules changed: `viewer.js`, `api.js`, `app.js` (small, listed below); early greens of later tasks' checks, see findings |
| T-02 Playback step by step; the baseline of `plant_defects.py` (D-719) | done | see `git log` ("feat(graph-app): T-02 playback step by step; plant_defects baseline (D-719)") | TC-GA-080, 081, 082, 083, 084 (page); TC-GA-076 to 079 still green; `tests/test_plant_defects.py` 11/11; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 390 pass, 11 fail (REPLAY's checks of T-03 to T-05), 29 skipped; REPLAY browser file 2 pass, 7 fail (T-03 to T-07) as after T-01 | unit suite 2712 tests OK; TR-REPLAY-013 run for T-02 with the baseline, each defect caught; TC-GA-081, 083, 084 shown able to fail (D-719 (2)); shared modules changed: `viewer.js`, `drawing.js`, `app.js` (small, listed below) |

## T-01: The change list, and the Node runner of `plant_defects.py`

**What was done**
- `graph_app/change-list.js` (new, part `changeList`): pure words of a record of route 7: `entryText` (operation, target, the fields that differ as `field: before → after`, an added part's value after, a removed part's value before, a removed step's connections counted, `change_header` naming its field, REQ-GA-093), `reasonText` (`no reason given` for an empty or blank reason, REQ-GA-094), `recordHead` (`version v · kept by <account> · <time> · from version f`, REQ-GA-092), `recordKindWords` (the words of REQ-GA-095), `entriesInOrder` (by `n`, REQ-GA-091). Written test-first after the behaviour of round 02's `change-log.js` (`describeChange`, `explain`); not copied (no quotes around targets, no truncation of long values, `kept by` head).
- `graph_app/replay.js` (new): `createReplay({document, viewer, api})` puts `[data-replay]` into `[data-area=history-row]` before the `.later-parts` block, so the `[data-later=REPLAY]` line stays as it was (D-695). Record mode: `[data-replay-list]` with `[data-record-head]`, `[data-record-kind]`, `[data-entry]`, `[data-entry-text]`, `[data-reason]`, every text through text nodes (REQ-GA-096); it follows the version shown while the history is open (D-700) and drops an answer of route 7 that arrives after another version was shown. Controls `select[data-replay-from|to]`, `#replay-start|back|forward|end|compare` and `[data-replay-line]`, with a first playback of the span's entries (see finding 1). Controller `state()`.
- `graph_app/api.js`: `changes(id)` (GET route 7).
- `graph_app/viewer.js` (shared with CONTEXT, small): `areas()` also returns `historyRow`; a new listener `onHistory(fn)`, told with the read answer of the version shown (or `null`) each time the history list is drawn; one line in `showHistory`. No other behaviour changed.
- `graph_app/app.js` (shared, small): `createReplay` after `createEditor`; `window.graphReplayTest = {state()}` (`marks()`, `markColours()` come with T-02 and T-04).
- `tools/plant_defects.py`: a check ending in `.mjs` runs as `node --test <check>` from the root; its failing tests are read from node's `not ok <n> - <name>` lines; Python checks as before. Unit tests first in `tests/test_plant_defects.py` (3 new, 2 seen red: a node failure named, a node defect not caught; the third, an unloadable module named, already held through the exit code).
- Unit tests (new): `tests/js/graph-change-list.test.mjs` (8), `tests/js/graph-replay-list.test.mjs` (7: route 7 in `api.js`, the place in the history row, the list following the version shown and empty before the history opens, a late answer dropped, text nodes only, a refused route 7 lists nothing, the first playback). `tests/js/graph-app-files.test.mjs` (REQ-GA-010's file list, unprotected, as EDIT's T-04 and T-05 did): `change-list.js` and `replay.js` added.
- `specs/mia/architecture.sysml`: `changeList` doc says what T-01 built and lists its modules; the `@Implementation` status stays `proposed` (T-07 sets it). `bash tools/check_sysml.sh specs/mia/architecture.sysml` ok, `python3 -I tools/check_sysml_model.py .` OK.

**Tests green (my runs, feedback only; node 22.22.0, venv `mia312`, Firefox headless through Playwright):**
- `tests/acceptance/graph_replay_page.test.mjs`: TC-GA-076, 077, 078 pass; 23 tests, 9 pass, 14 fail (the 14 of T-02 to T-05, at their first missing behaviour).
- `tests/acceptance/test_graph_replay_browser.py`: TC-GA-079 OK (alone and in the file run); the file: 9 run, TC-GA-079 and 097 pass, 7 fail (T-02 to T-07).
- VIEW's and EDIT's page checks (in the node suite) green; `test_graph_view_browser.py` 8/8 (TC-GA-033 included), `test_graph_edit_browser.py` 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15 (mock, files, PostgreSQL; no clash).
- Node suite (`tests/js`, `tests/acceptance/*.test.mjs`, `tests/acceptance/contract/*.test.mjs`): 413 tests, 370 pass, 14 fail (REPLAY's later page checks), 29 skipped. Before T-01: 346 pass, 23 fail (REPLAY), 29 skipped.
- `tests/test_plant_defects.py` 7/7.
- Unit suite alone (`discover -s tests`, not beside any other run): 2708 tests OK (4 skipped, 2 expected failures).

**Deliberate defects (TR-REPLAY-013 for T-01, `defects/T-01.json`, `python tools/plant_defects.py specs/mia/goals/G-V4.REPLAY/defects/T-01.json --python <venv>`, exit 0, 43 s, files restored).** The check files hold REPLAY's later checks, which fail before any defect; so the same files were run once without a defect first (baseline: 14 page, 7 browser failures) and the table names the failures the defect added.

| Defect | Check run | New failures (beyond the baseline) | Result |
|---|---|---|---|
| a reason set as HTML (`[data-reason]` through `innerHTML`) | `test_graph_replay_browser.py` (Python) | TC-GA-079 | CAUGHT |
| the order of entries reversed | `graph_replay_page.test.mjs` (Node runner) | TC-GA-076, 083, 086 | CAUGHT |
| an empty reason shown empty, not as `no reason given` | `graph_replay_page.test.mjs` | TC-GA-077 | CAUGHT |
| the kind of record not named | `graph_replay_page.test.mjs` | TC-GA-078 | CAUGHT |

The Node runner read node's failures (three `.mjs` defects), and the Python check ran as before.

## T-02: Playback step by step, and the baseline of `plant_defects.py` (D-719)

**What was done**
- `graph_app/playback.js` (new, part `playback`): `applyEntry(graph, entry)` plays an entry as `apply_change` of `graph_api_v2.py` (every `before` compared as a JSON value with sorted keys, a missing or empty `data` as `{}`; `change_header` only for the description or a header field of the graph's kind and only from its stored value, A-213); throws an `Error` naming the entry when it does not fit; never changes its input. `playSpan({records, contents, from, to})` gives the steps of the entries of every record after From up to To (`{kind: 'entry', version, n, op, target, jump: null, graph}`) and a boundary `{version, identical}` where the kept content is given (content compared as the backend's `content`). Until T-03's jumps a span ends at the first entry that does not fit (finding 6). Also `headerOf`, `contentOf`. Written test-first after the behaviour of round 02's `replay.js` (`applyChange`, `states`), not copied (round 02 had no `before` check and no `change_header`).
- `graph_app/replay.js`: Start reads route 4 of From and draws its content (REQ-GA-097, line `n steps from version f to version t`); Forward and Back draw the played graph one step later or earlier (REQ-GA-098); the changed step or connection handed to the drawing with `change` `added`, `removed` or `changed` (from the entry's operation; `change_header` marks nothing), a removed one drawn from the graph before its entry until the next step (REQ-GA-100, D-702); a header change named by the line's entry words (REQ-GA-101, already so in T-01); End draws the version shown before again (`viewer.drawPlayed(null)`), showing another version leaves the playback (the viewer draws it, the record follows, REQ-GA-102). `state().graph` the played graph (the start content at step 0), else `null`; a new controller method `marks()` (`{ID: word}` of the picture handed to the drawing) for the browser hook. A Start whose route 4 answer comes after another version was shown is dropped; a failed route 4 at Start leaves the record shown (the error line is T-03's, REQ-GA-112).
- `graph_app/viewer.js` (shared, small): one controller method `drawPlayed({graph, marks} | null)` and its helper `drawPlayedGraph`: the played graph in place of the shown version, `marks` `{nodes, edges}` give `change` and the word in the label (a step `id\nkind · word`, a connection the word), places as the editor's working copy (saved, then the drawing's, then moved), not connecting; the left column reads the played graph (`working`). `null` draws the shown version. Nothing else changed; VIEW's and EDIT's paths untouched.
- `graph_app/drawing.js` (shared, small): a step with `change` gets a wide border in the accent colour, a removed one dashed; a connection with `change` is wide, dashed when removed, and carries its label (the word); unmarked connections as before (no label). The three mark colours from tokens are T-04's (REQ-GA-116).
- `graph_app/app.js` (shared, one line): `window.graphReplayTest.marks()`.
- `tools/plant_defects.py` (D-719 (1)): before planting, each check file named in the defect file runs once as it is; a defect counts only the failures beyond that baseline (per check file); the baseline is printed above the table (`baseline (no defect): <check>: n failing (names)`), the table's column reads "Failing checks (beyond the baseline)". Unit tests first in `tests/test_plant_defects.py` (4 new, all seen red: a baseline failure not counted, a defect that only keeps a red check red is NOT CAUGHT, the baseline printed once per file, a Node check with a red test in the baseline).
- Unit tests (new): `tests/js/graph-playback.test.mjs` (6), `tests/js/graph-replay-play.test.mjs` (8), `tests/js/graph-drawing-marks.test.mjs` (3); `tests/js/graph-app-files.test.mjs`: `playback.js` added to REQ-GA-010's file list.
- `specs/mia/architecture.sysml`: `playback` doc says what T-02 built and lists its modules; status stays `proposed` (T-07). `bash tools/check_sysml.sh specs/mia/architecture.sysml` ok, `python3 -I tools/check_sysml_model.py .` OK.

**Tests green (my runs, feedback only; node 22.22.0, venv `mia312`, Firefox headless through Playwright):**
- `tests/acceptance/graph_replay_page.test.mjs`: TC-GA-080 to 084 pass; 23 tests, 12 pass, 11 fail (T-03 to T-05's, at their first missing behaviour). TC-GA-089 (T-03's) passes already: `applyEntry` is whole (finding 5).
- `tests/acceptance/test_graph_replay_browser.py`: 9 run, TC-GA-079 and 097 pass, 7 fail (T-03 to T-07), as after T-01.
- `test_graph_view_browser.py` 8/8, `test_graph_edit_browser.py` 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15.
- Node suite (`tests/js`, `tests/acceptance/*.test.mjs`, `tests/acceptance/contract/*.test.mjs`): 430 tests, 390 pass, 11 fail (REPLAY's page checks of T-03 to T-05), 29 skipped.
- `tests/test_plant_defects.py` 11/11.
- Unit suite alone (`discover -s tests`, not beside any other run): 2712 tests OK (4 skipped, 2 expected failures). A first run overlapped with CONTEXT's unit suite and was run again alone.

**Deliberate defects (TR-REPLAY-013 for T-02 and D-719 (2), `defects/T-02.json`, `python tools/plant_defects.py specs/mia/goals/G-V4.REPLAY/defects/T-02.json --python <venv>`, exit 0, 5 s, files restored).** Baseline printed by the tool: `graph_replay_page.test.mjs` 11 failing without a defect (TC-GA-085, 087, 088, 090 to 094, 096, 099, 104); the table names only failures beyond it.

| Defect | New failures (beyond the baseline) | Result |
|---|---|---|
| a removed step dropped at once (plan's defect, D-702) | TC-GA-080, 082 | CAUGHT |
| the playback starting at the version shown, not at From | TC-GA-080, 081, 082, 083, 086 | CAUGHT |
| Back not stepping back | TC-GA-080 | CAUGHT |
| Forward offered at the end | TC-GA-081 | CAUGHT |
| Back offered at the start | TC-GA-081 | CAUGHT |
| a header change not named in the line (only the operation) | TC-GA-083 | CAUGHT |
| End leaving the played picture drawn | TC-GA-084 | CAUGHT |

D-719 (2): the three checks of group PB that passed after T-01 (TC-GA-081, 083, 084) each fail on a planted defect. TC-GA-084 passed after T-01 only because the picture never changed; now a playback draws the played graph (at step 2 with `e2` still drawn, marked removed), so its "after End the picture is version 5" compares a picture that really differs, and the defect "End leaving the played picture drawn" makes it fail. The second half of TC-GA-084 (another version chosen during a playback) is drawn by the viewer's `showVersion`, VIEW's path, not planted here.

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| 1. TC-GA-079 (T-01's) plays the hostile entry (From 4, To 5, Start, Forward) and reads `[data-replay-line]`, which is group PB (T-02). T-01 therefore carries a first playback: Start lists the entries of the span as steps, Forward and Back move one step, End goes back to the record, the line of an entry is `version v, entry n: <words>`; no played graph (`state().graph` stays `null`), no marks, jumps, boundary checks or comparison (Compare stays disabled). T-02 to T-05 complete it. | T-01 | TC-GA-079; `graph-replay-list.test.mjs` (the first playback) |
| 2. Because of finding 1, six checks of later tasks already pass: TC-GA-081, 083, 084, 086 (page, T-02, T-03), TC-GA-102, 103 (page, T-05), and TC-GA-097 (browser, T-05). TC-GA-084 passes since the first playback never changes the picture. The tasks that own them must show they can fail (implement-phase: a check green on its first run is suspect); T-01's defect run already shows TC-GA-083 and 086 failing on reversed entries. | T-01 | the checks themselves (for T-02 to T-05) |
| 3. `plant_defects.py` runs whole check files; where a file still holds red checks of later tasks, "caught" needs a run without a defect beside it (done by hand for T-01, see the table). | T-01 | open question 1 |
| 4. A refused route 7 lists nothing for now; the error line `[data-replay-error]` is T-03's (REQ-GA-112). | T-01 | `graph-replay-list.test.mjs` (a refused route 7) |
| 5. TC-GA-089 (T-03's) passes with T-02: `applyEntry` was written whole (the `before` check is `apply_change`'s, REQ-GA-108), since a playback without it would play entries `apply_change` refuses. T-03 shows it can fail (its planned defect "the fit check taken out"). | T-02 | TC-GA-089; `graph-playback.test.mjs` (refusals) |
| 6. Without T-03's jumps, a span over a version before the record or a restore (sequence C, 1 to 6) met an entry that does not fit and threw out of Start: TC-GA-103 (T-05's, green after T-01) went red with an unhandled rejection. `playSpan` now ends the span at the first entry that does not fit, without an error, until T-03 names it as a jump (REQ-GA-106, 109). | T-02 | `graph-playback.test.mjs` (a span ends at the first entry that does not fit); TC-GA-103 |
| 7. A failed route 4 at Start threw an unhandled rejection; Start now leaves the record shown (the error line is T-03's, REQ-GA-112). | T-02 | `graph-replay-play.test.mjs` (a refused route 4 at Start) |
| 8. `plant_defects.py` counted every failure of a check file, so a file holding red checks of later tasks always read as caught (finding 3); fixed by the baseline (D-719 (1)). | T-02 | `tests/test_plant_defects.py` (`PlantDefectsBaseline`, the Node baseline test) |

## Plan amendments
None.

## LLS change log (open requirements, M52)
| Date | Task | Requirement | Change (added, changed, dropped) | Why | Fixed item it still serves |
|---|---|---|---|---|---|

## Stop conditions hit
| Date | Task | Condition | Escalated to | Outcome |
|---|---|---|---|---|

## Unspecified behavior (decisions no requirement covers)
| Decision | Where in code | Proposed requirement or amendment |
|---|---|---|
| The head reads `version v · kept by <account> · <time> · from version f`, then ` · ` and the kind words; a `before_the_record` head has no `from version` | `change-list.js` `recordHead`, `replay.js` `recordItems` | none needed (REQ-GA-092 and 095 name the parts, not the wording); Verify may confirm |
| An added step reads `added step <id> (<type>): field: value; ...`, a removed step `removed step <id> (<type>): ...; with n connections`, a connection `… <id>: from → to` with its data fields; a changed connection whose ends moved `a → b became a → c`; values in JSON form, never shortened | `change-list.js` `entryText` | none needed (REQ-GA-093's rationale); Verify may confirm |
| A marked step is drawn with a wide border in the accent colour, a removed one dashed; a marked connection wide, dashed when removed, its word as its label; the word follows the step's kind in its label (`id\nkind · word`). The three distinct mark colours are T-04's tokens (REQ-GA-116) | `drawing.js` `visNode`, `visEdge`; `viewer.js` `drawPlayedGraph` | none needed (REQ-GA-100 asks for the mark and its word; T-04 sets the colours) |
| The playback line at the start reads `n steps from version f to version t`; an entry's line `version v, entry n: <entry words>` | `replay.js` `lineText` | none needed (REQ-GA-097, 101 name the parts) |
| Until T-03, a span ends at the first entry that does not fit (no step after it, no message) | `playback.js` `playSpan` | none: transitional, replaced by REQ-GA-106, 109 in T-03 |
| Before the history is opened the list is empty; From defaults to the newest version before the one shown, To to the one shown (T-03 makes the choices exact, REQ-GA-103) | `replay.js` `follow` | REQ-GA-091 ("while the history is open"), REQ-GA-103 |

## Decisions
- No new decision taken (REPLAY's D-719 left untouched). T-02 applied D-719 (1) and (2).

## Open questions for Phase 4
1. (Answered by D-719, built in T-02.) Should `plant_defects.py` subtract a run without the defect (or take a test name per check), so a check file that still holds red checks of later tasks gives a clean "caught"? T-01 did it by hand (finding 3). A tool change beyond T-01's Node runner, so not done here.
2. The early greens of finding 2 (TC-GA-081, 083, 084, 086, 097, 102, 103): T-02 to T-05 to show each can fail (D-719 (2)). T-02 done: 081, 083, 084 (T-02 section); also 086 failed on a T-02 defect. Open: 097, 102, 103 (T-05), 089 (T-03, finding 5).
3. Shared modules with CONTEXT and EDITPLUS changed by T-02: `viewer.js` (`drawPlayed` and `drawPlayedGraph`), `drawing.js` (`visNode` marks, new `visEdge`), `app.js` (`graphReplayTest.marks`); `editor.js`, `edit-model.js`, `edit-panel.js` not touched. Changed by T-01: `viewer.js` (`areas().historyRow`, `onHistory`, one line in `showHistory`), `api.js` (`changes`), `app.js` (`createReplay`, `graphReplayTest`); whoever merges second resolves.
