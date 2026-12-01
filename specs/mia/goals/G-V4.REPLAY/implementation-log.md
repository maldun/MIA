# Implementation log: G-V4.REPLAY

Goal: G-V4.REPLAY   Line of work: goal/v4.replay   Supervision: supervised (plan gate ticked by the owner, 2026-11-29)

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 The change list, and the Node runner of `plant_defects.py` | done | see `git log` ("feat(graph-app): T-01 the change list; Node runner for plant_defects") | TC-GA-076, 077, 078 (page); TC-GA-079 (browser, Firefox headless 1280 x 800); `tests/test_plant_defects.py` 7/7; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 370 pass, 14 fail (REPLAY's later checks), 29 skipped; unit suite 2708 tests OK | TR-REPLAY-013 run for T-01 logged, each defect caught; shared page modules changed: `viewer.js`, `api.js`, `app.js` (small, listed below); early greens of later tasks' checks, see findings |
| T-02 Playback step by step; the baseline of `plant_defects.py` (D-719) | done | see `git log` ("feat(graph-app): T-02 playback step by step; plant_defects baseline (D-719)") | TC-GA-080, 081, 082, 083, 084 (page); TC-GA-076 to 079 still green; `tests/test_plant_defects.py` 11/11; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 390 pass, 11 fail (REPLAY's checks of T-03 to T-05), 29 skipped; REPLAY browser file 2 pass, 7 fail (T-03 to T-07) as after T-01 | unit suite 2712 tests OK; TR-REPLAY-013 run for T-02 with the baseline, each defect caught; TC-GA-081, 083, 084 shown able to fail (D-719 (2)); shared modules changed: `viewer.js`, `drawing.js`, `app.js` (small, listed below) |
| T-03 Span, jumps, the check at each boundary | done | see `git log` ("feat(graph-app): T-03 span, jumps and the check at each boundary") | TC-GA-085 to 092 (page); TC-GA-076 to 084 still green; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 441 tests, 407 pass, 5 fail (REPLAY's page checks of T-04, T-05), 29 skipped; REPLAY browser file 3 pass, 6 fail (T-04, T-05, T-07) | unit suite 2708 tests OK (5 skipped, 2 expected failures); JS unit suite alone 322/322; TC-GA-105 run as feedback (scratch copy, finding 10); TR-REPLAY-013 run for T-03 with the baseline, each defect caught; TC-GA-086 and 089 shown able to fail (D-719 (2)); only `playback.js` and `replay.js` changed, no shared module |
| T-04 The comparison | done | see `git log` ("feat(graph-app): T-04 the comparison") | TC-GA-093, 094, 096 (page); TC-GA-095 (browser, Firefox headless); TC-GA-076 to 092 still green; VIEW's and EDIT's page checks, browser checks 8/8 and 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 452 tests, 421 pass, 2 fail (TC-GA-099, 104 of T-05), 29 skipped; REPLAY browser file 6 pass, 3 fail (TC-GA-098, 100 of T-05; 111 of T-07) | unit suite 2708 tests OK (5 skipped, 2 expected failures); TC-GA-105, 106, 107 run as feedback (OK); TR-REPLAY-013 run for T-04 with the baseline, each defect caught; `tokens.css` not changed (finding 13, owner question 6); shared modules changed: `drawing.js`, `app.js` (small, listed below) |
| T-05 Layout, keyboard, read only | done | see `git log` ("feat(graph-app): T-05 layout, keyboard and read only") | TC-GA-099, 102, 103, 104 (page); TC-GA-097, 098, 100, 101 (browser, Firefox headless 1280 x 800); TC-GA-033 and VIEW's browser checks 8/8, EDIT's 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15; node suite 460 tests, 431 pass, 0 fail, 29 skipped; REPLAY browser file 9/9 (TC-GA-110, 111 of T-07 early, finding 19); `test_replay_contract.py` 4/4 (feedback); unit suite 2708 tests OK (5 skipped, 2 expected failures), 636 s | TR-REPLAY-013 run for T-05 with the baseline, each defect caught; TC-GA-097, 101, 102, 103 shown able to fail (D-719 (2)); D-841 (3) defect caught; shared modules changed: `viewer.js`, `arrangement.js`, `graph.css` (small, listed below); owner questions 8 to 11 |
| T-06 The contract check, the seeded measure, the move | done | see `git log` | TC-GA-105, 106, 107, 108 (no difference found, no product file changed; defects caught, see the T-06 section) |
| T-07 AC-1 to AC-3 end to end, smoke run once, packaging | done | see `git log` | TC-GA-109, 110, 111 (browser, Firefox): REPLAY browser file 9/9; SMOKE-REPLAY-001 once on a local server with sequence B: median 0.69 s, spread 0.17 s, 5 runs, graph cp2.multi versions 1 to 7, requests other than GET none (feedback, no bound); node suite 488 tests, 458 pass, 0 fail, 30 skipped; VIEW browser 8/8 (TC-GA-037 green), EDIT browser 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 18/18; contract 4/4, move 1/1 | no product file changed (no difference found); TR-REPLAY-013 `defects/T-07.json`: delete control -> TC-GA-111 CAUGHT; reason left out -> TC-GA-109 CAUGHT (and 079); add_step left out of the comparison -> TC-GA-110 CAUGHT (D-719 (2), finding 7 closed); `@Implementation` of changeList, playback, comparison set to `built`, `check_sysml.sh` 4 files 0 errors, `check_sysml_model.py` OK; the release image context: `graph_app/` lists `playback.js`, `comparison.js`, `replay.js` (all tracked; `COPY . MIA/`, `.containerignore` does not exclude them); the owner's three acceptance walks remain |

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

## T-03: Span, jumps, the check at each boundary

**What was done**
- `graph_app/playback.js`: `playSpan` over any span: the records of every version after From up to To chained in version order (REQ-GA-104); a record of kind `before_the_record` or `restore` is one jump to its version's kept content (`jump` `before_the_record` or `restore`, with `restored` the restored version, REQ-GA-106, 107); an entry that does not fit (`applyEntry` throws, REQ-GA-108) is a `mismatch` jump to its version's content naming `n`, `op`, `target`, the rest of that record skipped (REQ-GA-109); a record whose entries do not give the kept version is followed by a `differs` jump (REQ-GA-111); the span goes on from the kept version after every jump (D-697). Boundaries `{version, identical}` for every version of the span: `true` after a `before_the_record` or `restore` jump, `false` for a mismatch or a difference (as page-interface-note.md section 1 says), content compared as the backend's `content` (description and header fields included, REQ-GA-110). `playSpan` now needs `contents[v]` for every version from From to To.
- `graph_app/replay.js`: From and To (REQ-GA-103, D-701): From offers the versions earlier than To, To the versions later than From, each also its chosen version (so From = To = 1 on a version without a predecessor, Start not offered). Start reads route 4 for From and every version of the span (in parallel), then plays. The line of a step that ends its version adds ` · version v reached: identical` or `not identical` (REQ-GA-105, 110); a jump's line: `Jump: version v was kept before the record existed`, `Jump: version v restores version r`, `Jump: entry n of version v (op target) does not fit; going on from version v as kept`, `Jump: version v reached: not identical; going on from version v as kept`. A jump marks nothing in the picture (the whole picture is the kept version). In a playback the list holds every version of the span: a record's head and entries, then its `mismatch` or `differs` jump as `[data-jump=v]`; a `before_the_record` or `restore` version is its `[data-jump=v]` alone. `[data-replay-error]` "The record was not loaded: <reason>" (the error code of an answer, the message of a request without one) after a failed route 7 (Start then not offered) or a failed route 4 at Start (the picture left, no step offered); it goes when another version is shown or a Start succeeds (REQ-GA-112).
- Shared modules: none changed (`viewer.js`, `drawing.js`, `app.js`, `api.js` as after T-02).
- Unit tests: `tests/js/graph-playback.test.mjs` (+5, T-02's interim test "a span ends at the first entry that does not fit" replaced), `tests/js/graph-replay-span.test.mjs` (new, 7), all seen red first; `tests/js/graph-replay-list.test.mjs`: one expectation of T-01's playback test changed (finding 9).

**Tests green (my runs, feedback only; node 22.22.0, venv `mia312`, Firefox headless through Playwright):**
- `tests/acceptance/graph_replay_page.test.mjs`: 23 tests, 18 pass, 5 fail (TC-GA-093, 094, 096 of T-04; TC-GA-099, 104 of T-05). Before T-03: TC-GA-086 and 089 passed already (findings 2 and 5), 085, 087, 088, 090, 091, 092 failed.
- TC-GA-105 (contract, feedback only, T-06's): cannot run in the worktree yet (finding 10); on a scratch copy with a stub `comparison.js`: OK, 79 records, 313 entries compared. TC-GA-107 on the same copy (feedback): OK, 20 graphs, 132 versions played.
- `test_graph_view_browser.py` 8/8, `test_graph_edit_browser.py` 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15.
- `test_graph_replay_browser.py`: 9 run, TC-GA-079, 097 and 109 pass (109 newly, finding 11), 6 fail (TC-GA-095 T-04; 098, 100, 101 T-05; 110, 111 T-07).
- Node suite (`tests/js`, `tests/acceptance/*.test.mjs`, `tests/acceptance/contract/*.test.mjs`): 441 tests, 407 pass, 5 fail (above), 29 skipped.
- Unit suite alone at the end (`mia312`): 2708 tests OK, 5 skipped, 2 expected failures, 798 s; JS unit suite alone (`node --test "tests/js/*.test.mjs"`): 322 pass, 0 fail.

**Deliberate defects (TR-REPLAY-013 for T-03 and D-719 (2), `defects/T-03.json`, `python tools/plant_defects.py specs/mia/goals/G-V4.REPLAY/defects/T-03.json --python <venv>`, exit 0, 5 s, files restored).** Baseline printed by the tool: `graph_replay_page.test.mjs` 5 failing without a defect (TC-GA-093, 094, 096, 099, 104); the table names only failures beyond it.

| Defect | New failures (beyond the baseline) | Result |
|---|---|---|
| the fit check taken out of the page's playback (plan's defect) | TC-GA-089, 090 | CAUGHT |
| the boundary check always saying identical (plan's defect) | TC-GA-091 | CAUGHT |
| the records of a span not chained: only the end version's record played | TC-GA-086, 087, 090, 091 | CAUGHT |
| a boundary reached not said in the line | TC-GA-090, 091 | CAUGHT |
| a restore played as its entry, not as a restore jump | TC-GA-087 | CAUGHT |
| To offering versions before From | TC-GA-085 | CAUGHT |
| a failed route 7 not said | TC-GA-092 | CAUGHT |

D-719 (2): the two checks of groups SJ and BC that passed before T-03, TC-GA-086 and TC-GA-089, each fail on a planted defect (rows 3 and 1). The plan's TC-GA-105 part of the two defects is T-06's.

## T-04: The comparison

**What was done**
- `graph_app/comparison.js` (new, part `comparison`): `difference(before, after)`, the entries `derive` of `graph_api_v2.py` gives, in its order (connections removed, steps removed with their `connections`, steps added, steps changed, connections added and changed, then one `change_header` per changed description or header field), each `{op, target, before, after, reason: null}`; values compared as JSON with sorted keys, a missing `data` as `{}`, Maps so the graph's order holds for every ID; never changes its input. `headerOf` taken from `playback.js`; the three small value helpers (`sortedKeys`, `sameValue`, `dataOf`) are written again there, since `playback.js` is outside T-04's Touches (they could be exported from `playback.js` in a later tidy). Written test-first after the behaviour of round 02's `compare.js` (net difference, not the records in between).
- `graph_app/replay.js`: Compare offered when Start is (route 7 loaded, From < To); it reads route 4 for From and To, lists the difference as `[data-difference=i]` with `[data-entry-text]` (the words of `entryText`, old and new content, REQ-GA-113, 114), the line `Version a and version b do not differ.` when the list is empty (REQ-GA-117), and hands the drawing To's content plus the steps and connections only From has, each part of the difference marked `added`, `removed` or `changed` (a removed step's connections marked `removed` too; a header change marks nothing) through the viewer's `drawPlayed` (REQ-GA-115, 116). Mode `comparison`; End leaves it as it leaves a playback; Start and Compare each leave the other; a failed route 4 at Compare says the error line and compares nothing (REQ-GA-112). Start and Compare share one reader `contentsOf` (Start's read moved there, no behaviour change).
- `graph_app/drawing.js` (shared, small): the three mark colours from the main app's tokens: `added` `--ok`, `removed` `--danger`, `changed` `--warn` (`MARK_TOKENS`); a marked step's border and a marked connection's colour in its mark's colour (was the accent colour in T-02); a theme change re-colours marked connections too (the edge set is kept for that); the hook `graphViewTest.markColours()`.
- `graph_app/app.js` (shared, one line): `window.graphReplayTest.markColours()` reads the drawing's `markColours()`.
- `graph_app/tokens.css`: **not changed** (finding 13).
- Unit tests (new, all seen red first): `tests/js/graph-comparison.test.mjs` (5), `tests/js/graph-replay-compare.test.mjs` (5); `tests/js/graph-drawing-marks.test.mjs` +1 (its stand-in now resolves each token to its name); `tests/js/graph-app-files.test.mjs`: `comparison.js` added to REQ-GA-010's file list.
- `specs/mia/architecture.sysml`: `comparison` doc says what T-04 built and lists its modules; status stays `proposed` (T-07).

**Tests green (my runs, feedback only; node 22.22.0, venv `mia312`, Firefox headless through Playwright):**
- `tests/acceptance/graph_replay_page.test.mjs`: 23 tests, 21 pass, 2 fail (TC-GA-099, 104 of T-05).
- `tests/acceptance/test_graph_replay_browser.py`: TC-GA-095 OK (alone and in the file); the file: 9 run, 6 pass, 3 fail (TC-GA-098, 100 of T-05; 111 of T-07). TC-GA-101 (T-05) and 110 (T-07) pass newly (finding 14).
- TC-GA-105, 106, 107 (contract, feedback only, T-06's; open question 5): `test_replay_contract.py` 4/4 OK in the worktree; TC-GA-105 79 records, 313 entries; TC-GA-106 464 pairs compared, 0 differing; TC-GA-107 20 graphs, 132 versions played.
- `test_graph_view_browser.py` 8/8 (VIEW's look checks in light and dark), `test_graph_edit_browser.py` 11/11, `test_graph_view_files.py` 2/2 (TC-GA-031: `tokens.css` still the main app's copy); IF-104 v1 10/10, v2 33/33, v3 15/15.
- Node suite (`tests/js`, `tests/acceptance/*.test.mjs`, `tests/acceptance/contract/*.test.mjs`): 452 tests, 421 pass, 2 fail (above), 29 skipped. JS unit suite alone: 333 pass, 0 fail.
- Unit suite alone at the end (`mia312`, `discover -s tests`): 2708 tests OK, 5 skipped, 2 expected failures, 733 s.

**Deliberate defects (TR-REPLAY-013 for T-04, `defects/T-04.json`, `python tools/plant_defects.py specs/mia/goals/G-V4.REPLAY/defects/T-04.json --python <venv>`, exit 0, files restored).** Baseline printed by the tool: `graph_replay_page.test.mjs` 2 failing (TC-GA-099, 104); `test_graph_replay_browser.py` 3 failing (TC-GA-098, 100, 111); the table names only failures beyond it.

| Defect | New failures (beyond the baseline) | Result |
|---|---|---|
| the comparison listing the records in between instead of the net difference (plan's defect) | TC-GA-093, 096 | CAUGHT |
| two marks sharing a colour: changed drawn in the colour of added | TC-GA-095 | CAUGHT |
| a removed connection left out of the picture | TC-GA-094 | CAUGHT |
| no difference not said | TC-GA-096 | CAUGHT |
| a changed step marked with the word added | TC-GA-094 | CAUGHT |

The plan's defect's TC-GA-106 part is T-06's. No check of group CM passed before T-04, so D-719 (2) asks nothing more here.

## T-05: Layout, keyboard, read only

**State before T-05 (run first, as the handover asks):** page checks 21 of 23 green (TC-GA-099, 104 red; TC-GA-102, 103 green since T-01); browser file 6 of 9 (TC-GA-098, 100, 111 red; TC-GA-097 green since T-01, TC-GA-101 since T-04). TC-GA-099 failed because every played picture emptied the left column; TC-GA-104 because Start and Compare did not know about an editing session; TC-GA-098 because nothing was highlighted; TC-GA-100 because the added step `var.note` landed at two places in two plays (finding 17).

**What was done**
- `graph_app/replay.js`: the list item of the current step (`[data-entry=v.n]`, or `[data-jump=v]` for a jump) gets `aria-current="step"` and is scrolled into the list's view (`block: 'nearest'`); none at step 0 or outside a playback (REQ-GA-119). Start and Compare are offered only while no editing session runs: the part reads the editor's edit state through the viewer (`viewer.editState()`, `viewer.onEditState`), never sets it; when a session starts during a playback or comparison, the replay part leaves it (mode `record`, nothing drawn: the editor draws its working copy) (REQ-GA-127, D-705). The first picture of a playback (step 0) and of a comparison is handed with `begin: true` (REQ-GA-121). Nothing added for REQ-GA-118, 123, 124, 125, 126: the part, its seven controls, the `[data-later=REPLAY]` line and the GET-only reads were already as required (shown able to fail below).
- `graph_app/viewer.js` (shared, small): `drawPlayed({graph, marks, begin})`: the first picture of a playback or comparison is laid out afresh with only the saved arrangement held, so the steps stand where the start version's layout puts them; every later picture holds each step at the place it got (`playPlaces`, read from the drawing before each new picture, kept for a step that is removed and comes back); a step not placed yet starts in a free slot of its layer (`freePlaces`), held there; nothing is saved (REQ-GA-121, 122, D-696). The viewer remembers the selection (`selected`) and shows it again on every played picture, "Nothing selected." while the picture does not have it (REQ-GA-120); a normal draw or a working copy forgets it as before. `showEditState` also tells `onEditState` listeners and keeps the word for `editState()`. `selectStep`'s body moved into `showStep` (no behaviour change).
- `graph_app/arrangement.js` (shared, small): `freePlaces(nodes, edges)`: a step without a place starts at x = layer × 220 in the first slot (y 0, 110, −110, 220, …) no placed step takes, held (`fixed`), deterministic.
- `graph_app/graph.css`: two rules: the replay list at most 6rem high and scrolled, the current entry with the hover background and bold (no px values, TC-GA-032; more rules changed the picture's height and broke VIEW's TC-GA-037 by 1 px, finding 18).
- Unit tests (new, red first): `tests/js/graph-replay-layout.test.mjs` (6: highlight, left column, places without and with a saved arrangement, only reads, editing state); `tests/js/graph-arrangement.test.mjs` +2 (`freePlaces`).
- `editor.js`, `edit-model.js`, the backend, `[data-later=REPLAY]` and its words: not touched.
- **For EDITPLUS (REQ-GA-145, "Save arrangement" not offered during a playback or comparison):** REPLAY exposes it as the controller's `state().mode` (`'playback'` or `'comparison'` while one runs, `'record'` otherwise; page-interface-note.md section 1). Inside the viewer the same fact is `playPlaces !== null` (not exported); EDITPLUS may read `replay.state().mode` from `app.js` or ask for a viewer method.

**Tests green (my runs, feedback only; node 22.22.0, venv `mia312`, Firefox headless through Playwright):**
- `tests/acceptance/graph_replay_page.test.mjs`: 23 of 23.
- `tests/acceptance/test_graph_replay_browser.py`: 9 of 9 (TC-GA-097, 098, 100, 101; also TC-GA-110, 111 of T-07, finding 19).
- `test_graph_view_browser.py` 8/8 (TC-GA-033 unchanged and green), `test_graph_edit_browser.py` 11/11, `test_graph_view_files.py` 2/2; IF-104 v1 10/10, v2 33/33, v3 15/15; `tests/test_plant_defects.py` 11/11; `test_replay_contract.py` 4/4 (T-06's, feedback).
- Node suite (`tests/js`, `tests/acceptance/*.test.mjs`, `tests/acceptance/contract/*.test.mjs`): 460 tests, 431 pass, 0 fail, 29 skipped.
- Unit suite alone at the end (`mia312`, `discover -s tests`): 2708 tests OK (5 skipped, 2 expected failures), 636 s.

**Deliberate defects (TR-REPLAY-013 for T-05, D-719 (2), D-841 (3); `defects/T-05.json`, `python tools/plant_defects.py specs/mia/goals/G-V4.REPLAY/defects/T-05.json --python <venv>`, exit 0, files restored).** Baseline printed by the tool: `graph_replay_page.test.mjs` 0 failing, `test_graph_replay_browser.py` 0 failing.

| Defect | New failures (beyond the baseline) | Result |
|---|---|---|
| a delete control on an entry (plan's defect) | TC-GA-102 | CAUGHT |
| a save sent on End (plan's defect) | TC-GA-103 | CAUGHT |
| Start enabled while editing (plan's defect) | TC-GA-104 | CAUGHT |
| the replay part put inside the `[data-later=REPLAY]` line (D-719 (2)) | TC-GA-097 | CAUGHT |
| Forward taken out of the Tab order (D-719 (2), finding 14) | TC-GA-101 | CAUGHT |
| another version chosen during a playback leaves the played picture (D-841 (3)) | TC-GA-084 | CAUGHT |
| the current entry not highlighted | TC-GA-098, 111 | CAUGHT |
| the left column emptied at every step | TC-GA-099 | CAUGHT |
| every played picture laid out afresh | TC-GA-100 | CAUGHT |

D-719 (2): the checks of groups LY and RO that passed before T-05, TC-GA-097, 101, 102 and 103, each fail on a planted defect (rows 4, 5, 1, 2). D-841 (3): row 6.

## T-06: The contract check, the seeded measure, the move

**What was done.** No difference found: no product file changed, so no new unit test. Written: `defects/T-06.json` only.

**Tests green (my runs, feedback only; venv `mia312`):** `tests/acceptance/test_replay_contract.py` 4/4 OK (TC-GA-105: 79 records, 313 entries; TC-GA-106: 464 pairs; TC-GA-107: 20 graphs, 132 versions, generator counts reached; golden store holds every kind); `tests/acceptance/test_replay_move.py` 1/1 OK (TC-GA-108: 20 graphs, 346 steps, postgres:16 started under podman, not skipped).

**Deliberate defects (TR-REPLAY-013 for T-06, `defects/T-06.json`, `python tools/plant_defects.py specs/mia/goals/G-V4.REPLAY/defects/T-06.json --python <venv>`, files restored).** Baseline: `test_replay_contract.py` 0 failing.

| Defect | New failures | Result |
|---|---|---|
| the fit check taken out of the page's playback | TC-GA-105 | CAUGHT |
| the boundary check always saying identical | TC-GA-105 | CAUGHT |
| the comparison listing more than the net difference (every step listed as changed; in `comparison.js`, since the contract op takes two contents and has no records to list; the plan's `replay.js` form is T-04's, caught by TC-GA-093) | TC-GA-106 | CAUGHT |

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
| 9. T-01's unit test of the first playback (`graph-replay-list.test.mjs`) uses a stand-in that reads one content for every version, so its record does not give version 2: with T-03 the span ends with a `differs` jump (REQ-GA-111). Its expected steps now include that jump (3 steps); the stand-in was left as it is. | T-03 | `graph-replay-list.test.mjs` (Start plays the entries of the span) |
| 10. TC-GA-105 cannot run in the worktree before T-04: `replay_contract_runner.mjs` loads `comparison.js` with `playback.js` and answers "not written yet" for both. Run as feedback on a scratch copy of the tracked files with a stub `comparison.js` (worktree untouched): OK. | T-03 | TC-GA-105 (T-06 runs it for real) |
| 11. TC-GA-109 (browser, AC1, T-07's) passes after T-03: the three changes with reasons played back need only the playback of T-02 and T-03. T-07 must show it can fail (D-719 (2)). | T-03 | TC-GA-109 |
| 12. The boundary after a mismatch: page-interface-note.md section 1 says `identical` false for a version whose entries did not fit; test-spec.md's edge row (REQ-GA-109 with 110, TC-GA-090) says "one jump only; the boundary after the jump is identical". Built as the note: boundary `{6, identical: false}`, one `mismatch` jump, no `differs` jump after it, and the jump's line names the mismatch without the word identical (the played graph after the jump is version 6). No page check reads this boundary; TC-GA-107 counts a mismatch as a failure either way. | T-03 | `graph-playback.test.mjs` (an entry that does not fit); open question 4 |

| 13. The plan's Touches name "three new mark tokens, light and dark" in `graph_app/tokens.css`, but REQ-GA-014 (TC-GA-031, VIEW's) holds `tokens.css` byte for byte identical to `templates/static/chat/tokens.css`; a new token there breaks TC-GA-031 or needs the main app's file changed (outside T-04's bounds). Built without new tokens: the marks use the main app's `--ok` (added), `--danger` (removed), `--warn` (changed), distinct in light and dark; TC-GA-095 accepts any three distinct token values. Side effect: an untrusted step is drawn with a dashed `--danger` border too (width 1); a removed one is dashed `--danger`, width 3, with the word. | T-04 | TC-GA-031, TC-GA-095; `graph-drawing-marks.test.mjs` (the mark colours); owner question 6 |
| 14. TC-GA-101 (browser, T-05's: playback and comparison by keyboard) and TC-GA-110 (browser, AC-2, T-07's) pass after T-04: both need only the comparison. T-05 and T-07 must show they can fail (D-719 (2)). | T-04 | TC-GA-101, 110 |
| 15. The comparison is drawn through the viewer's `drawPlayed`, with the places a playback uses (the saved arrangement, then the drawing's current places; D-696 "the same way"). Whether these are exactly the earlier version's places (REQ-GA-115's rationale, the `comparison` part's doc) is T-05's (REQ-GA-121, 122, TC-GA-100), which is red for the playback too. | T-04 | TC-GA-100 (T-05) |
| 16. TC-GA-099: every played picture put "Nothing selected." into the left column, so a selection was lost at the next step. The viewer now remembers the selection and shows it on every played picture (REQ-GA-120). | T-05 | TC-GA-099; `graph-replay-layout.test.mjs` (the left column) |
| 17. TC-GA-100: a step added during a playback had no place; the drawing's start place (its layer, the first slot of unplaced steps) lay on a held step, and the solver pushed it away to a slightly different place in each play (−12, 443 and 0, 448). Also the steps took the places of the version shown (often the later one), not the start version's layout (REQ-GA-121, D-696 "not chosen: the places of the later version"). Now the first picture is laid out afresh and an added step is held in a free slot of its layer. | T-05 | TC-GA-100; `graph-arrangement.test.mjs` (`freePlaces`), `graph-replay-layout.test.mjs` (places) |
| 18. VIEW's TC-GA-037 (protected, unchanged) failed by 1 px (1051 != 1052) when `graph.css` gave the replay controls and list their own margins and fonts: the history row grew, the picture shrank, the fit zoom changed and the 100 px drag was rounded one pixel short. Kept to two rules that do not change the row's height before a playback. The check compares a drag in whole pixels and depends on the picture's zoom; any later change of the row's height (T-07, EDITPLUS, CONTEXT) may trip it. | T-05 | TC-GA-037; open question 11 |
| 19. TC-GA-110 and 111 (browser, T-07's) pass after T-05; TC-GA-111 failed on T-05's planted "current entry not highlighted". T-07 still has to show 109 and 110 able to fail (D-719 (2)). | T-05 | TC-GA-109, 110, 111 |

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
| Until T-03, a span ends at the first entry that does not fit (no step after it, no message) | `playback.js` `playSpan` | none: transitional, replaced by REQ-GA-106, 109 in T-03 (done) |
| The line of a step that ends its version adds ` · version v reached: identical` (or `not identical`); a jump reads `Jump: version v was kept before the record existed`, `Jump: version v restores version r`, `Jump: entry n of version v (op target) does not fit; going on from version v as kept`, `Jump: version v reached: not identical; going on from version v as kept`; a `before_the_record` or `restore` jump says its boundary identical too | `replay.js` `jumpText`, `boundaryText` | none needed (REQ-GA-105, 106, 109 to 111 name the parts); Verify may confirm |
| A jump marks nothing in the picture | `replay.js` `drawStep` | none needed (REQ-GA-100 marks the part an entry changed; a jump has none) |
| From and To each also offer their chosen version, so a version without a predecessor shows From = To = 1 | `replay.js` `choices` | none needed (REQ-GA-103's rationale) |
| Start reads route 4 for From and every version of the span, in parallel, before the first step; one failure ends the Start with the error line | `replay.js` start | none needed (REQ-GA-112); a long span costs one read per version |
| The error line goes when another version is shown or a Start succeeds; after a failed route 7, Start is not offered | `replay.js` `follow`, `sayFailure` | none needed (REQ-GA-112: no step offered) |
| Compare is offered exactly when Start is (route 7 loaded, From < To); End leaves a comparison as it leaves a playback; Start and Compare each replace the other | `replay.js` `render`, compare handler | none needed (REQ-GA-099, 103 name the controls); Verify may confirm |
| A removed step's connections are drawn and marked `removed`, though `derive` lists them inside the step's line only | `replay.js` `comparedPicture` | none needed (REQ-GA-115: every connection of both versions drawn; REQ-GA-116: each removed one marked) |
| The mark colours: added `--ok`, removed `--danger`, changed `--warn` (the main app's tokens, not three new ones) | `drawing.js` `MARK_TOKENS` | owner question 6 (plan's Touches vs REQ-GA-014) |
| The line in a comparison with a difference is empty (the list says it) | `replay.js` `lineText` | none needed (REQ-GA-117 names only the "do not differ" line) |
| Route 5 is not called by the replay part: the versions offered are route 7's records (every version has one, `before_the_record` included) | `replay.js` `choices` | REQ-GA-112 names route 5; nothing of the replay part can fail on it. Verify may confirm |
| Before the history is opened the list is empty; From defaults to the newest version before the one shown, To to the one shown (T-03 makes the choices exact, REQ-GA-103) | `replay.js` `follow` | REQ-GA-091 ("while the history is open"), REQ-GA-103 |
| A running playback or comparison is left when an editing session starts (the editor's working copy is drawn); Edit itself stays offered during a playback (EDIT's button, not REPLAY's) | `replay.js` `onEditState` handler | REQ-GA-127 says only "no playback offered"; owner question 10 |
| The places of a played picture ignore the steps the owner dragged while the shown version was drawn (`moved`); a step dragged during a playback keeps the dragged place until End | `viewer.js` `drawPlayedGraph` | REQ-GA-121 names only the saved arrangement and the start version's layout; Verify may confirm |
| An added step is held in the first free slot of its layer (x = layer × 220, y 0, 110, −110, …), not relaxed by the solver | `arrangement.js` `freePlaces` | REQ-GA-122's rationale says "the layout's (fixed solver and seed)"; owner question 9 |
| The comparison's picture is laid out afresh as one picture of both versions with the saved arrangement held, not from the earlier version's layout alone | `viewer.js` `drawPlayedGraph` (`begin`) | finding 15, REQ-GA-121 ("the comparison takes the earlier version as the start"); owner question 8 |
| The current entry is scrolled into view with `block: 'nearest'`; the list is at most 6rem high | `replay.js` `highlight`, `graph.css` | none needed (REQ-GA-119's rationale) |

## Decisions
- No new decision taken (REPLAY's D-719 left untouched). T-02 applied D-719 (1) and (2).
- T-03: none taken (next free D-842 left for the owner); D-697, D-701 and D-719 (2) applied.
- T-04: none taken (next free D-843 left for the owner); D-696 applied (the comparison drawn as the playback is), D-719 (2) (nothing to show: no CM check green before T-04).
- T-05: none taken (next free D-844 left for the owner); D-695, D-696, D-698, D-703, D-704, D-705 applied, D-719 (2) and D-841 (3) shown (T-05 section).
- D-842 (owner, 2026-11-30, finding 12): the boundary after a `mismatch` jump is identical; `playSpan`, its unit test, the note and the planted defect's old text in `defects/T-03.json` changed; JS unit suite 322 pass, page checks unchanged (18 pass, the 5 of later tasks fail), all 7 planted defects still caught.

## Open questions for Phase 4
1. (Answered by D-719, built in T-02.) Should `plant_defects.py` subtract a run without the defect (or take a test name per check), so a check file that still holds red checks of later tasks gives a clean "caught"? T-01 did it by hand (finding 3). A tool change beyond T-01's Node runner, so not done here.
2. The early greens of finding 2 (TC-GA-081, 083, 084, 086, 097, 102, 103): T-02 to T-05 to show each can fail (D-719 (2)). T-02 done: 081, 083, 084 (T-02 section); also 086 failed on a T-02 defect. T-03 done: 086, 089 (T-03 section). T-05 done: 097, 102, 103 (T-05 section). Open: 109 (T-07, finding 11).
3. Shared modules with CONTEXT and EDITPLUS changed by T-02: `viewer.js` (`drawPlayed` and `drawPlayedGraph`), `drawing.js` (`visNode` marks, new `visEdge`), `app.js` (`graphReplayTest.marks`); `editor.js`, `edit-model.js`, `edit-panel.js` not touched. Changed by T-01: `viewer.js` (`areas().historyRow`, `onHistory`, one line in `showHistory`), `api.js` (`changes`), `app.js` (`createReplay`, `graphReplayTest`); whoever merges second resolves.
4. (Answered by D-842: identical after the jump, the edge row stands.) (T-03, finding 12.) The boundary of a version with a mismatch: `identical` false (page-interface-note.md, built) or true after the jump (test-spec.md's edge row)? Proposal: keep the note's `false` (the record did not explain the version, as TC-GA-107 counts it) and amend the edge row's words to "one jump only; no second jump at that version".
5. (Run in T-04: TC-GA-105, 106, 107 OK in the worktree, feedback only; T-06 records them.) (T-03, finding 10.) TC-GA-105 needs `comparison.js` (T-04) before it can run in the worktree; T-04 or T-06 runs it for real.
6. (Answered by D-843: (a), the existing tokens, T-04's Touches line amended.) (T-04, finding 13; for the owner.) The three mark colours: (a, recommended) keep the main app's `--ok`, `--danger`, `--warn` as built and amend T-04's Touches line (no new tokens; REQ-GA-014 and TC-GA-031 stay as they are); (b) add three mark tokens to `templates/static/chat/tokens.css` and copy it to `graph_app/tokens.css` (a change of the main app's file, outside REPLAY's node; VIEW's TC-GA-031 stays green); (c) define the three tokens in `graph.css` instead (then TC-GA-095's "token value of the theme", which reads only `tokens.css`, would fail: needs a protected-test amendment). For Verify: CONTEXT's category colours may use the same tokens; check that a category colour is not read as a mark after the merge into `goal/v4`.
7. (T-04, finding 14.) Early greens TC-GA-101 (T-05) and 110 (T-07): to be shown able to fail (D-719 (2)). TC-GA-101 done in T-05; 110 (and 109) open for T-07; 111 green early too and already failed on a T-05 defect (finding 19).
8. (Answered by D-844: (a), kept as built, REQ-GA-121's rationale reworded.) (T-05, finding 15; for the owner.) The places of the comparison. (a, recommended) keep as built: the comparison's one picture of both versions is laid out afresh with the saved arrangement held (the earlier version's steps stand where that shared layout puts them; synchronous, the same every time); amend the rationale of REQ-GA-121 from "the comparison takes the earlier version as the start" to "the comparison is laid out once, as one picture". (b) lay out the earlier version alone first and add the later version's steps after the drawing has settled (needs the drawing's settle event in the viewer and a second redraw; the page checks' stand-in drawing never settles, so it needs a fallback). (c) leave the rationale and accept the difference without an amendment.
9. (Answered by D-845: (a), first free slot, REQ-GA-122's rationale reworded.) (T-05, finding 17; for the owner.) The place of an added step. (a, recommended) keep as built: held in the first free slot of its layer (same place every time, never on another step); reword REQ-GA-122's rationale "the place is the layout's (fixed solver and seed)" to "the layout's start place in its layer". (b) let the solver relax it from that slot (not reproducible: TC-GA-100 saw 0, 110 and −19, 191 in two runs).
10. (Answered by D-846: (a), kept as built.) (T-05; for the owner.) An editing session started during a playback or comparison. (a, recommended) keep as built: REPLAY leaves the playback (nothing else changes; Edit stays offered as EDIT has it). (b) Edit not offered during a playback or comparison as well (a change of EDIT's editor, outside REPLAY; EDITPLUS could do it with REQ-GA-145's `state().mode`).
11. (Answered by D-847: (a), note only.) (T-05, finding 18; for Verify and the owner.) VIEW's TC-GA-037 compares a 100 px drag in whole pixels and fails by 1 px when the picture's height changes. (a, recommended) note only; whoever changes the history row's height next runs it (T-07, EDITPLUS, CONTEXT at the merge into `goal/v4`). (b) an amendment of the protected check to allow 1 px (TR-VIEW-010), at VIEW.

- A-252 (D-848, FB-016): End implemented in `graph_app/replay.js`: goes to the last step and stays in the playback; offered only in a playback not at its last step. Unprotected JS tests updated first (red, 5), now green; TC-GA-084, 100 to 103 green.
