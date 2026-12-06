# Goal G-V4.REPLAY – Graph viewer: show the record of changes, play it back, compare versions

Proposed 2026-11-20 by the owner (maldun), D-360. Plan step 0 drafted by the agent on 2026-11-29 for the owner's gate (goal and scope); no requirements or tests exist yet.

- Kind: subgoal
- Parent: G-V4
- Statement: In the web app the owner sees, for every kept version of a graph, the recorded changes that made it (who, when, what, why), plays them back step by step on the version they started from, and compares any two versions.
- Exit criterion: OC-1 to OC-5 below, checked by the tests written in this Plan; among them: for every change sequence of a seeded generator kept through the editor, playing the record back on the starting version gives the stored version
- Subgoals: –
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.replay
- Worktree: `.claude/worktrees/goal-v4-replay`, cut from `goal/v4` at `d3d449bb`
- Depends on: G-V4.VIEW (merged into `goal/v4` at `34fb0534`: the record of changes `graph_changes`, route 7 `changes`, the history list, the empty replay part of the page); G-V4.EDIT (in Implement on `goal/v4.edit`: the editor's entries with their reasons, REQ-GA-065; `change_header`, REQ-API-077, 078; IF-104 v3, A-210); G-V4.GRAPHSTORE.TRANSFER (merged at `f6ccde75`: the records move with their graph, REQ-SLY-030)
- Status: Agreed
- Numbers: decisions D-690 to D-719, amendments A-250 to A-259; no TD number taken
- History: agreed 2026-11-20 (D-391); Plan waited for EDIT's plan (D-472), which the owner approved on `goal/v4.edit`; Plan step 0 drafted 2026-11-29 (statement narrowed to what is left after VIEW and EDIT; OC-2 narrowed, OC-3 to OC-5 added; scope rows per item; parts, dependencies, split check), for the owner's gate; step 0 answered by the owner (D-690, approved as drafted; the gate box is the owner's); OC-1 and OC-4 reworded 2026-11-29 after D-692 (any span from an earlier to a later version, the records in between chained, each version boundary marked, a version kept before the record or a restore inside the span shown as a named jump; wording after the owner's answer D-692, for the owner's review); Parts and Phases rows after D-691 and D-693

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given an earlier and a later kept version of a graph, the later made by changes in the web app, when the owner plays back the recorded changes of any span from the earlier version to the later one, then the owner steps forward and back one change at a time through the records of the versions in between, chained, each version boundary is marked, the picture follows, the changed step or connection is marked, a version kept before the record existed or a restore inside the span is shown as a named jump, and the last step is identical to the later kept version | OC-8 of G-V4 (FR-16); FR-78. Span: D-692 (a single version's record is the shortest span) |
| OC-2 | Given a kept version of a graph changed in the web app, when the owner looks at its changes, then every single change is shown with who made it, when, what it changed with the value before and after, the version it started from, and its reason, or that it has none | OC-9 of G-V4 (FR-16); FR-76, FR-77. Narrowed 2026-11-29: the comparison is now a row of its own below |
| OC-3 | Given two versions of a graph, when the owner compares them, then the steps, connections and descriptive fields added, removed and changed are listed with their old and new content, and the picture marks each of the three differently | OC-9 of G-V4; FR-79 |
| OC-4 | Given any kept version of a graph, when the owner asks how it came about, then the changes that made it are shown from the earliest kept version to it without a gap, the records of the versions in between chained and each version boundary marked; a version kept before the record existed, or a restore, is shown as a named jump, and the comparison still shows what differs | OC-9 of G-V4; NFR-20; span and jumps: D-692 |
| OC-5 | Given a graph with recorded changes, when anyone tries to alter or delete a change, then the web app offers no way to do it and the record is unchanged; and when the graph has been moved between the live store and a set of files, then playback at the destination gives the same result | OC-6, OC-8 of G-V4; FR-80, FR-81 |

## What is left for REPLAY (2026-11-29)
- **Built by VIEW** (D-430 (7), D-472; Verified there): the write-once record of changes (IF-302 `graph_changes`, REQ-RTB-011), one record per kept version with kind `editor`, `derived`, `restore` or `before_the_record` (REQ-API-037 to 042, 051), route 7 `changes` of IF-104 v2, the history list of versions (FR-56), and the empty replay part of the page (`data-later=REPLAY`, REQ-GA-013).
- **Built by TRANSFER**: the records move with their graph in every move, one-graph move and sync (REQ-SLY-030).
- **Built by EDIT** (in Implement): the editor sends its entries with a reason per change on Keep (REQ-GA-065); a changed description or header field gets a `change_header` entry, derived or required (REQ-API-077, 078; IF-104 v3, agreed by REPLAY in D-612); a restore gets one `restore` entry with its reason (v2).
- **Left for REPLAY** (the page side, D-472): show each change of a version (OC-2), play back (OC-1), compare two versions (OC-3), explain every version without a gap (OC-4), and the end-to-end checks of FR-80 and FR-81 seen from the page (OC-5). Moves of steps stay out (D-371).
- **Decided for this Plan** (2026-11-29): playback and comparison computed in the page, no interface change, one contract check against the backend (D-691); any span, jumps named (D-692); Implement after EDIT's merge, beside EDITPLUS (D-693); no prototype round (D-694); the `data-later=REPLAY` line stays (D-695).

## Explore result (2026-11-20, D-363)
`../G-V4.VIEW/research.md`. Decisions: one edit-log entry per operation (add, remove or change a node or edge, change a field; moves are not among them, D-371) with account, time, start version, old and new value and an optional reason; undone changes are not logged; a save closes a group that makes one graph version; replay applies the entries to the start version. Node positions are a side record, not part of the graph version and (D-371) not in the edit log either. Retention: everything is kept (D-371).

**Since then (2026-11-23, D-472):** the store of the record of changes and its route are VIEW's (backend side of FR-76, FR-77, FR-80, FR-81, D-430 (7)), and it moves with the graph through TRANSFER (REQ-SLY-030). REPLAY keeps the page side: each change shown with who, when, what and why, playback (FR-78), comparison (FR-79), NFR-20. Its Plan starts after EDIT's plan is approved.

**Prototype (round 02, CP11 and CP12, D-397, D-400):** the edit log, playback and comparison were built and validated by the owner (`prototype/g-v4` at `4e9b9777`: `graph_changes.py`, `graph_app_v2/replay.js`, `compare.js`, `change-log.js`); reuse map R4 and R6 "keep+tests", with the open point "whether one side serves the other (decided at the requirements)". Gaps the prototype left: the comparison of far apart versions lists the net difference (wanted by FR-79's outcome); the version was stored before its record (closed by VIEW, REQ-API-040). `G-V4/prototype/status.md` still shows CP11 and CP12 as "not yet"; it lags behind the reuse map.

**Assumption for the gate (ASM, to confirm):** the entries of one version share the account and the time of that version (one editing session, one Keep); FR-76's "each with account, time" is met by showing them on each entry. Entries carry no time of their own (IF-104 v2 "Entries").

## Source
Owner 2026-11-20: an edit log of operations, replayable on a graph (not only version stepping). Links to REQ-GA-004 (versions, history, diff).

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`). Items are the top-level items of this subgoal's top-level spec and the requirements in force that it touches; the requirements step 1b writes are added here then.

| Item | In/Out | Reason |
|---|---|---|
| FR-76 | partly | page side: every entry of a version shown with account, time, operation, target, value before and after, and start version (OC-2); the recording is VIEW's (REQ-API-037, 038, 051) and EDIT's (REQ-GA-065, REQ-API-077) |
| FR-77 | partly | page side: the reason shown with its entry, a missing reason shown as such (OC-2); the reason is kept by VIEW's backend (REQ-API-038, 041) and sent by EDIT's page (REQ-GA-065) |
| FR-78 | in | playback forward and back one entry at a time, the picture follows, the changed part marked, the end equal to the kept version (OC-1); `restore` and `change_header` entries included (D-612) |
| FR-79 | in | comparison of any two versions as the net difference, listed and marked in the picture (OC-3); description and header fields included |
| FR-80 | partly | the page offers no action that alters or deletes an entry, checked end to end (OC-5); the write-once record and its refusal are VIEW's (REQ-API-039, REQ-RTB-011), Verified there |
| FR-81 | partly | the check that playback after a move gives the same result (OC-5); carrying the records is TRANSFER's (REQ-SLY-030) and a version without its record is VIEW's (REQ-API-040) |
| NFR-20 | in | every kept version explained from the earliest recorded version without a gap; `before_the_record` named; comparison works for such versions (OC-4) |
| NFR-14 | partly | the replay controls work by keyboard (REQ-GA-124, D-704); light and dark come from the tokens as in force (REQ-GA-015, 016); the rest of NFR-14 is VIEW's and EDIT's |
| FR-16 | partly | the record of changes is a recorded history in the sense of FR-16 (FR-76 to FR-81, NFR-20); the run events are not changed |
| FR-22 | out | the graph app as a whole is G-V4's; REPLAY fills only its replay part through FR-76 to FR-81 and NFR-20 (D-362: the legacy text stays) |
| REQ-GA-004 | out | split in EDIT's plan; its comparison part is FR-79 here; IF-104 v1 `diff` stays as it is (document form, D-430 (3)) |
| REQ-GA-013 | out | VIEW's empty areas; whether the `data-later=REPLAY` line goes when REPLAY fills the area is Q-5 (a protected check, TC-GA-033; precedent D-677) |
| REQ-API-037, REQ-API-038, REQ-API-039, REQ-API-040, REQ-API-041, REQ-API-042, REQ-API-051, REQ-RTB-011 | out | the record of changes and route 7, Verified in G-V4.VIEW; REPLAY reads them unchanged |
| REQ-SLY-030 | out | TRANSFER carries the records; used unchanged |

Also out, not listed as rows: G-V4.EDIT's REQ-API-077, REQ-API-078 (the `change_header` entry) and REQ-GA-065 (the editor's entries with reasons), which REPLAY plays back unchanged (on `goal/v4.edit` until EDIT's merge, so the goal check of this branch cannot resolve them yet); moves of steps and undone changes, which are not in the record (D-371; the arrangement is G-V4.EDITPLUS's, FR-74).

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-5 Graph app (page, vendored vis-network) | real | the list of changes of a version, playback and comparison in the replay part of the history row (VIEW's layout, D-425) |
| N-2.1 API and accounts | stand-in | the IF-104 v3 JS mock for the page checks; the real backend (unchanged, D-691) in the end-to-end checks and in the contract check of the page's playback and difference against `apply_change` and `derive` |
| N-3.3 Memories, history, feedback (record tables) | real | used unchanged: `graph_changes` (VIEW) |
| N-3.1 Storage layer (files and PostgreSQL backends, copy) | real | used unchanged: the move of FR-81's check (TRANSFER) |

## Dependencies and bounds
| Item | Real or stand-in | Note |
|---|---|---|
| IF-104 v2 route 7 `changes`, route 4 `read_graph` with `?version=`, route 5 `versions` | real; JS mock for the page checks | unchanged; no new route (D-691) |
| IF-104 v3 (A-210, `change_header`) | real; v3 JS mock (EDIT, `tests/helpers/mocks/if_104_v3_graph_api.mjs`) | applied on `goal/v4.edit`; reaches `goal/v4` with EDIT's merge |
| G-V4.EDIT merged into `goal/v4` | real | REPLAY's red tests can be planned on EDIT's branch text; Implement needs the merge (same page files, D-472) |
| vis-network 10.1.2 (vendored), Playwright for Python with Firefox (`requirements-browser.txt`) | real | as in VIEW and EDIT; no new dependency planned |
| model server | not used | REPLAY has no model step and decides no eval suite |
| hard bounds | none proposed | NFR-20 and FR-78 are exact (identical graphs), not performance bounds; an opening or playback time is a smoke number at most (as VIEW, D-425 E-H) |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| REPLAY as one goal (7 top-level items, of them 3 partly; 5 outcome criteria; about 12 to 18 requirements expected, mostly page) | proposed by the agent: keep together | below every signal (8 items, 25 requirements); one user task (follow how a graph came about); one part changed (N-5), unless Q-1 adds backend routes | |
| fold REPLAY into G-V4.EDITPLUS (both page work after EDIT) | proposed by the agent: no | different user tasks and outcomes; D-472 kept REPLAY a goal of its own; folding would grow EDITPLUS to 14 items and delay both | |
| REPLAY after step 1b: 44 requirements (REQ-GA-091 to 134) in nine groups, above the signal of 25 | keep together (owner, D-708) | one part changed (N-5), one user task (follow how a graph came about), no interface change (D-691); a cut (e.g. comparison apart) would add a goal boundary inside one page area and share the same span choice (D-701) | 2026-11-29 |

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.REPLAY | [x] Stefan Reiterer (owner) | 2026-11-20 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | `top-level-spec.md` approved 2026-11-20 (D-389 to D-391) |
| Plan | done | started 2026-11-29 on `goal/v4.replay` (EDIT's plan approved, D-472); step 0 answered (D-690 to D-695; the gate box is the owner's); step 1a drafted 2026-11-29 (`high-level-spec.md`), approved by the owner (`c717dae4`); step 1b drafted 2026-11-29 (`requirements.md`, REQ-GA-091 to REQ-GA-134 in nine groups, Draft, for the owner's batched review; its questions answered, D-700 to D-706), approved by the owner (D-707, D-708; `ddbe68cd`); step 2 done 2026-11-29 (the model: parts `changeList`, `playback`, `comparison` of N-5, FR-78, FR-79 and NFR-20 in the model, verification `ReplayAgreesWithBackendCheck`, behaviour `ReplayPartStates` and `PlaybackStep`, generated block with the 44 requirements); step 3 drafted 2026-11-29 (`test-spec.md`: TC-GA-076 to TC-GA-111, TC-GA-033 unchanged, SMOKE-REPLAY-001, VAL-REPLAY-01, Draft; TR-REPLAY-001 to 014 drafted, to be put into the protected `test-requirements.md` by the owner; Verified by filled in), for the owner's review; steps 1a to 3 approved (D-707 to D-717); step 4 done 2026-11-29 after `goal/v4` (with EDIT) was merged in (`87d2e6db`): the red tests staged as amendment A-250 (`specs/mia/amendments/A-250-note.md`, `tools/apply_amendment_a250.sh`, `ce09b461`; 13 new protected files, every new check red for its reason, every green check still green, all reachable with scratch-only stand-ins) and the page interface proposed (`page-interface-note.md`), both for the owner's approval and install; A-250 approved (D-718) and installed by the owner (`251598a5`, tag `plan-baseline-replay`); step 5 drafted 2026-11-29 (`plan.md`: T-01 to T-07, the Node runner of `plant_defects.py` in T-01, the red state re-run and recorded, Status Draft); plan gate approved by the owner (`ebe9d204`, with TR-REPLAY-013); later plan amendments: A-252 (End stays in the playback, D-848, FB-016), A-253 (REQ-GA-135 and TC-GA-112, D-849), A-254 (model lines, TR-REPLAY-001 row; installed `9301d352`, TC-GA-112 out of TR-REPLAY-007 by the owner `22fdbc00`), beside A-250 |
| Implement | done | T-01 to T-07, one commit each: T-01 `99ac38d4`, T-02 `8ca82e32`, T-03 `907ce639` and `b02f7875` (D-842), T-04 `92bbf7fb`, T-05 `8a820e7c`, T-06 `5c11ca9b`, T-07 `2b5dc56e`; `implementation-log.md`; `goal/v4` merged in 2026-12-02 (`12078ad3`) and 2026-12-06 (`c9919d06`) |
| Verify | done | `verification-report.md`: first Verify 2026-12-06 (F-1 to F-7), fixes F-1 `37341c22`, F-5 `ee83ccda`, F-2 `fb4e85dd`, F-3 `0dd081b4`, F-4 `6fdff95c`; re-Verify 2026-12-06 closed all (N-1, N-2 via A-254); verdict ticked by the owner: verified with accepted deviations; report commit `363c9927` |
| Commit | done | merge request `merge-request.md` (`53fd0638`); merged into `goal/v4` by the owner on 2026-12-06, merge commit `d1d9bf0f`, pushed |
| Deploy | open | |
| Validate | open | the first test run, G-V5 (parked, D-386) |
