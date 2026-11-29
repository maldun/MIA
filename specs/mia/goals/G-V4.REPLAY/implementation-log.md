# Implementation log: G-V4.REPLAY

Goal: G-V4.REPLAY   Line of work: goal/v4.replay   Supervision: supervised (plan gate ticked by the owner, 2026-11-29)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The change list, and the Node runner of `plant_defects.py` | done | see `git log` ("feat(graph-app): T-01 the change list; Node runner for plant_defects") | TC-GA-076, 077, 078 (page); TC-GA-079 (browser, Firefox headless 1280 x 800); `tests/test_plant_defects.py` 7/7; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 370 pass, 14 fail (REPLAY's later checks), 29 skipped; unit suite 2708 tests OK | TR-REPLAY-013 run for T-01 logged, each defect caught; shared page modules changed: `viewer.js`, `api.js`, `app.js` (small, listed below); early greens of later tasks' checks, see findings |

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

## Findings
| Finding | Task | Covered by test |
|---|---|---|
| 1. TC-GA-079 (T-01's) plays the hostile entry (From 4, To 5, Start, Forward) and reads `[data-replay-line]`, which is group PB (T-02). T-01 therefore carries a first playback: Start lists the entries of the span as steps, Forward and Back move one step, End goes back to the record, the line of an entry is `version v, entry n: <words>`; no played graph (`state().graph` stays `null`), no marks, jumps, boundary checks or comparison (Compare stays disabled). T-02 to T-05 complete it. | T-01 | TC-GA-079; `graph-replay-list.test.mjs` (the first playback) |
| 2. Because of finding 1, six checks of later tasks already pass: TC-GA-081, 083, 084, 086 (page, T-02, T-03), TC-GA-102, 103 (page, T-05), and TC-GA-097 (browser, T-05). TC-GA-084 passes since the first playback never changes the picture. The tasks that own them must show they can fail (implement-phase: a check green on its first run is suspect); T-01's defect run already shows TC-GA-083 and 086 failing on reversed entries. | T-01 | the checks themselves (for T-02 to T-05) |
| 3. `plant_defects.py` runs whole check files; where a file still holds red checks of later tasks, "caught" needs a run without a defect beside it (done by hand for T-01, see the table). | T-01 | open question 1 |
| 4. A refused route 7 lists nothing for now; the error line `[data-replay-error]` is T-03's (REQ-GA-112). | T-01 | `graph-replay-list.test.mjs` (a refused route 7) |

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
| Before the history is opened the list is empty; From defaults to the newest version before the one shown, To to the one shown (T-03 makes the choices exact, REQ-GA-103) | `replay.js` `follow` | REQ-GA-091 ("while the history is open"), REQ-GA-103 |

## Decisions
- No new decision taken (REPLAY's D-719 left untouched).

## Open questions for Phase 4
1. Should `plant_defects.py` subtract a run without the defect (or take a test name per check), so a check file that still holds red checks of later tasks gives a clean "caught"? T-01 did it by hand (finding 3). A tool change beyond T-01's Node runner, so not done here.
2. The early greens of finding 2 (TC-GA-081, 083, 084, 086, 097, 102, 103): T-02 to T-05 to show each can fail.
3. Shared modules with CONTEXT and EDITPLUS changed by T-01: `viewer.js` (`areas().historyRow`, `onHistory`, one line in `showHistory`), `api.js` (`changes`), `app.js` (`createReplay`, `graphReplayTest`); whoever merges second resolves.
