# High-Level Specification: G-V4.REPLAY – the record of changes in the graph app: shown, played back, compared

**Status:** Draft (step 1a, 2026-11-29), for the owner's review; the open points Q-6 to Q-9 are decided (D-696 to D-699)
**Top-level spec:** `top-level-spec.md` (FR-76 to FR-81, NFR-20)   **Owner:** Stefan Reiterer   **Date:** 2026-11-29
**Basis:** goal and scope `goal.md` (D-690); the owner's answers D-691 (computed in the page, no interface change, one contract check), D-692 (any span, named jumps), D-693 (Implement after EDIT's merge), D-694 (no prototype round; round 02 CP11 and CP12 at `prototype/g-v4` `4e9b9777`, reuse map R4 and R6 keep+tests), D-695 (the `data-later` line stays); VIEW's history row and frame (D-425, D-430); IF-104 v2 routes 4, 5, 7 and v3's `change_header` entry with its interpretation (A-210, A-213, D-612, D-682).

## 1. Big parts and technology
REPLAY adds no node, no route and no new technology. It fills the replay part of VIEW's history row: the page reads a graph's versions (route 5), each version's content (route 4 with `?version=`) and the record of changes (route 7, one item per version), and computes everything else itself: the list of a version's changes, the playback of any span from an earlier to a later version, and the comparison of two versions. The backend is used as it is (D-691); its `apply_change` and `derive` are the reference the page's modules are held to by one contract check. No model step: `agent-app` does not apply.

| Part (node) | Purpose in REPLAY | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-5 Graph app (page) | three pure page modules and their place in the frame: **the change list** (every entry of a version with who, when, what, before and after, start version, reason), **the playback** (the states of a span, entry by entry, chained over version boundaries, jumps named, each boundary and the end checked against the kept version), **the comparison** (the net difference of two versions, listed and marked on one picture); the controls in the replay part of the history row | plain JavaScript modules, no build step (REQ-GA-009), vendored vis-network 10.1.2; round 02's `change-log.js`, `replay.js`, `compare.js` rewritten test-first (D-691, R4, R6) | existing (VIEW's page, EDIT's editor), changed | D-691, D-694 |
| N-2.1 API and accounts | routes 4, 5 and 7 read as they are; `apply_change` and `derive` (`graph_api_v2.py`) are the reference of the contract check | unchanged (IF-104 v2 routes, v3 entries) | existing, used | D-691 |
| N-3.3 Memories, history, feedback | the write-once record `graph_changes` (IF-302, VIEW) | unchanged | existing, used | D-430 (7) |
| N-3.1 Storage layer | the move of a graph with its records between the file store and PostgreSQL (TRANSFER, REQ-SLY-030), used by the check of FR-81 | unchanged | existing, used | D-472 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Playback and comparison are computed in the page from routes 4, 5 and 7; no interface change | new routes `replay` and `compare` (IF-104 v4, A-250); comparison only behind a route | REPLAY stays page work (D-472); no joint amendment; the cost, the playback rule in Python and in JavaScript, is held together by one contract check | D-691 |
| The page checks every playback against the kept version and says so when they differ | trust the record | the record is evidence (TLS 3.5); a mismatch must be visible, never smoothed over | D-691 |
| A playback spans any two versions, earlier to later; the records in between are chained, each version boundary marked; a version kept before the record existed, or a restore, is a named jump | one version's record at a time | NFR-20 asks for every version explained from the start without a gap; G-V4's measure plays from the first version to the last | D-692 |
| The comparison is the net difference of the two versions' contents (the same entries `derive` gives), not the sum of the records in between | the records in between listed | FR-79's outcome lists what differs; round 02 left far apart versions as a gap | D-691, reuse map R4 |
| The `data-later=REPLAY` line stays beside the replay controls | an amendment of REQ-GA-013 and TC-GA-033 | the owner's answer, as D-677 for EDIT | D-695 |
| No prototype round; round 02 is the reference, the layout follows the owner's sketch and VIEW's history row | a short round in today's page | the parts were validated in round 02 (D-400) | D-694 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | the contract check, the seeded generator, the end-to-end checks | as CORE | HR-005, HR-010, HR-012 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | library | vis-network (vendored, `graph_app/vendor/`) | 10.1.2, as VIEW's DEP-2 | draws the states of a playback and the comparison | the vendored file stays | HR-004, HR-009 | exact | the page tests on the vendored file |
| DEP-3 | library (dev only) | Playwright for Python with its Firefox build | 1.64.1 (`requirements-browser.txt`), as VIEW and EDIT | the browser walks of AC-1 to AC-3 | the browser checks skip with a message; the owner's demonstration stays | HR-011 | exact, updated only by the owner | as VIEW |
| DEP-4 | tool | Node.js (`node --test`) | as installed on the host (22.22.0 on 2026-11-29), as VIEW's DEP-7 | the page module tests and the JavaScript side of the contract check | as today | HR-001 to HR-005 | as today | `tests/js/*.test.mjs` |
| DEP-5 | interface | IF-104 v2 routes 4 `read_graph` (with `?version=`), 5 `versions`, 7 `changes`; v3 entries (`change_header`, A-210; its play-back rule, A-213) | v3 as agreed (D-612), reaching `goal/v4` with EDIT's merge | everything the page shows comes through these routes | the page checks use the v3 JS mock (EDIT, `tests/helpers/mocks/if_104_v3_graph_api.mjs`) | HR-001 to HR-009 | frozen at G-V4 | the v2 and v3 contract suites (Python and JS) |
| DEP-6 | interface | IF-302 `graph_changes` (VIEW, A-172) | v15 | the write-once record behind route 7 | unchanged | HR-008, HR-012 | frozen | IF-302 suite |
| DEP-7 | code | TRANSFER's move of a graph with its records (`graph_store_transfer.py`, `storage_copy.py`; REQ-SLY-030) and a throw-away postgres:16 under podman | as merged in `goal/v4` | the check of FR-81 from the page's side | the check skips where podman, the image or psycopg 3 is missing, as the PostgreSQL tests | HR-012 | as TRANSFER | TRANSFER's acceptance tests |

No new dependency is added.

## 3. High-level requirements
Hard bounds: **none proposed** (as VIEW, D-425 E-H, and EDIT, D-614 (5)): FR-78 and NFR-20 are exact (identical graphs, no gap), not performance bounds; no user task depends on a time limit. The time to open a version's changes and to play back a span of a graph of about fifty steps is a measured smoke number in the low-level spec.

**Assumption carried from step 0 (D-690):** entries carry no time or account of their own (IF-104 v2 "Entries"); every entry of a version shows that version's account and time (one editing session, one Keep). Step 1b writes it as an `ASM`.

### HR-001 – The page plays back with the backend's rule
- Kind: rule
- Parent: FR-78
- Text: The page shall apply a recorded entry to a graph only when the entry fits it as `apply_change` decides (its `before` equal to the stored value, `change_header` as A-213 says), and shall name the entry that does not fit.
- Rationale: D-691: the playback is computed in the page and must not play back a history the backend would refuse; A-213 closed the same gap for `change_header` on the backend (Verify V-9 of EDIT). Entry kinds `editor` and `derived` play the same way; a `derived` record is named as worked out from the difference.
- Depends on: DEP-4, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-002 – A playback spans any two versions, jumps named
- Kind: rule
- Parent: FR-78, NFR-20
- Text: When the owner plays back from an earlier to a later version, the page shall chain the records of every version in between in order, mark each version boundary, and show a version kept before the record existed, or a restore, as a jump named with its kind and versions.
- Rationale: D-692. A jump is not a change of the record: it replaces the played graph by the kept content of that version (route 4), so the span goes on without a gap; the jump is shown, never hidden. A single version's record is the shortest span.
- Depends on: DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-003 – Every playback is checked against the kept versions
- Kind: rule
- Parent: FR-78, NFR-20
- Text: At each version boundary of a playback and at its end, the page shall compare the played graph with that kept version, including its description and header fields, and when they differ or an entry does not fit, shall name the version or entry and continue from the kept version as a named jump.
- Rationale: D-691 ("the page checks the end of every playback against the kept version and says so if they differ"); every boundary is checked and the span goes on from the kept version, so the rest of it is still explained (D-697). An identical boundary or end is reported as identical.
- Depends on: DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-004 – Comparison is the net difference, marked three ways
- Kind: rule
- Parent: FR-79, NFR-20
- Text: When the owner compares two versions, the page shall list the steps, connections and header fields, the description included, that were added, removed or changed between their contents, each with old and new content, and shall mark each of the three kinds differently on one picture.
- Rationale: FR-79; D-692 "the comparison still shows what differs" for versions before the record (it needs only route 4); each mark also carries a word so it does not rest on colour alone (round 02 `markText`). The list holds the same entries as `derive` of the two contents (HR-005).
- Depends on: DEP-2, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-005 – One contract check holds the page to the backend
- Kind: constraint
- Parent: FR-78, FR-79
- Text: One contract check shall run the page's playback and difference modules under Node on every version of IF-104 v3's golden store and on the seeded sequences of HR-010, and shall find them equal to `apply_change` and `derive` of the backend.
- Rationale: D-691: the playback rule lives in Python and in JavaScript; this check is what keeps them one rule. Equal means: the same graph content after each entry (as the backend's `content` compares) and the same list of entries in the same order for the difference; the same refusal for an entry that does not fit.
- Depends on: DEP-1, DEP-4, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-006 – Every entry shown with who, when, what and why
- Kind: rule
- Parent: FR-76, FR-77
- Text: For every kept version the page shall show each entry of its record with the version's account and time, the operation, its target, the value before and after, the version it started from, and its reason or that it has none.
- Rationale: FR-76, FR-77; the account and time are the version's (assumption above, D-690). A `restore` record shows the restored version; a version kept before the record says so (REQ-API-042). Moves of steps are not in the record (D-371).
- Depends on: DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-007 – The record shown as text
- Kind: constraint
- Parent: FR-76, FR-77
- Text: The page shall show every reason, value, name and field of the record as text, and shall never run or interpret it as markup.
- Rationale: TLS 3.5 ("shown as text only"); a reason is typed by the owner, a value may come from an imported graph (EDIT's HR-007, VIEW's FR-54).
- Depends on: DEP-2
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-008 – No way to alter the record
- Kind: constraint
- Parent: FR-80
- Text: The replay part of the page shall offer no control that changes or deletes an entry, and shall send no request that writes.
- Rationale: FR-80; the refusal and the write-once record are VIEW's backend (REQ-API-039, REQ-RTB-011, Verified there); REPLAY makes sure the page offers nothing (OC-5). Playback, jumps and the comparison change nothing that is stored.
- Depends on: DEP-5, DEP-6
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-009 – Layout: the replay part of the history row
- Kind: design
- Parent: FR-76, FR-78, FR-79
- Text: The page shall place the list of entries with the current entry highlighted, the playback controls and the comparison's choice of two versions in the replay part of VIEW's history row, and shall keep each step's place in the picture through a playback and a comparison.
- Rationale: the owner's sketch (D-425: "a row with history, replay buttons"), VIEW's frame, D-694 (no new round), D-695 (the line `data-later=REPLAY` stays beside the controls). D-698: the list sits with the controls, the left column keeps showing the selection. D-696: places come from the saved arrangement, otherwise from the layout at the start of the span; an added step is placed by the layout without moving the others; nothing is saved; the comparison draws both versions in one picture the same way.
- Depends on: DEP-2
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-010 – Measure: every version explained, seeded sequences
- Kind: measure
- Parent: FR-78, NFR-20, FR-76
- Text: For every graph a seeded generator builds through the editor's keep, the playback from its first to its last version shall end identical to the last version, with every version in between reached and identical at its boundary.
- Method: a seeded generator makes graphs and sequences of kept versions through route 9 on the real backend (files store): editor lists with and without reasons, derived saves, description changes (`change_header`), restores, and a first version stored before the record; the page's playback module runs over routes 4, 5 and 7 from the first version to the last, plus the golden store of IF-104 v3. Size (D-699): 20 graphs (seeds 1 to 20), each with 2 to 10 kept versions of 1 to 8 changes.
- Metric: 0 graphs whose playback differs from a kept version at any boundary or at the end; 0 versions without either a chained record or a named jump (exact, deterministic; no statistical rule).
- Rationale: G-V4's OC-8 measure ("replay of the edit log on the first version gives the stored last version for every edit sequence of a seeded generator"); exit criterion of `goal.md`. The size is the owner's (D-699).
- Reference: Fedora host, Python 3.12, Node of DEP-4, the files store in a temporary folder, seeds as above.
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-011 – Measure: AC-1 to AC-3 in Firefox
- Kind: measure
- Parent: FR-76, FR-77, FR-78, FR-79, FR-80
- Text: The browser walks of AC-1 to AC-3 shall show the entries with their reasons in order, end the playback at the kept version, show the comparison's differences listed and marked, and find no control that alters the record.
- Method: browser walks in Firefox on the files backend: AC-1 three changes with reasons kept through EDIT's editor, the history opened, the three entries read, played back forward and back to the end; AC-2 versions 3 and 6 of a prepared graph compared (one step added, one connection removed, one field changed); AC-3 the replay part searched for any control that changes or deletes an entry, and the record read before and after.
- Metric: 3 of 3 entries shown with account, time, before, after and reason; the end of the playback reported identical; 3 of 3 differences listed and each marked with its own kind; 0 controls that alter the record; the record unchanged (0 differing entries).
- Rationale: AC-1 to AC-3 of the top-level spec.
- Reference: Fedora host, Python 3.12, Firefox of DEP-3, a throw-away files store.
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-012 – Measure: playback after a move
- Kind: measure
- Parent: FR-81
- Text: For every graph of HR-010 moved from the files store to PostgreSQL and back, the page's playback at the destination shall give the same states as at the source.
- Method: TRANSFER's move (DEP-7) of the generated graphs with their records to a throw-away postgres:16 and back to a fresh files store; the page's playback module over routes 4, 5 and 7 of each store, from the first version to the last.
- Metric: 0 differing states between source and destination, entry by entry, over all generated graphs; 0 differing entries in route 7.
- Rationale: FR-81 seen from the page (OC-5); carrying the records is TRANSFER's (REQ-SLY-030).
- Reference: as HR-010, plus podman and postgres:16 (local image, never pulled).
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

## 4. Split proposal
### Nodes (decomposition)
No new node, no new interface: REPLAY changes only N-5's page (D-691). The three modules (change list, playback, comparison) stay inside N-5; they are small and pure and are tested with node and the v3 JS mock, so a cut into sub-nodes would only add interfaces.

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| REPLAY (this, one goal) | the owner follows how a graph came about: each change with who, when, what, why; any span played back and checked; two versions compared | FR-76 to FR-81, NFR-20 (FR-76, FR-77, FR-80, FR-81 partly) | below every split signal: 7 items (3 partly), 5 outcome criteria, about 15 to 20 requirements expected, one part changed (N-5), one user task; the split check of step 0 stands (D-690) | HR-010 to HR-012 |
| not folded into EDITPLUS | – | – | different user task and outcomes (D-690) | – |

Keep REPLAY together.

## 5. Integration with the existing system
- Changed: the page modules of `graph_app/` (new modules for the change list, the playback and the comparison, written test-first from round 02's `change-log.js`, `replay.js`, `compare.js`; `viewer.js` fills the replay part of the history row, beside `[data-later=REPLAY]`, `viewer.js:17` and `:66`); the drawing gets the marks of a playback step and of the comparison (`graph-view.js`, `step-marks.js`).
- Unchanged: `graph_api_v2.py` (`apply_change` at line 150, `derive` at 131, `changes` of `GraphReader`), IF-104 (v2 and v3), IF-302, the storage layer and TRANSFER's move.
- Before Implement: EDIT's merge brings `change_header` into `apply_change` and `derive`, the v3 mocks and EDIT's page (D-693); EDITPLUS changes other areas of the same page beside REPLAY.
- Protected tests: VIEW's and EDIT's stay as they are; REQ-GA-013 and TC-GA-033 unchanged (D-695). REPLAY's own (the contract check, the page checks on the v3 mock, the browser walks, the FR-81 check) are written in step 4 after EDIT's merge.
- `G-V4/prototype/status.md` lists CP11 and CP12 as "not yet"; REPLAY's tasks make the parts real and correct the rows.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| 1. The playback rule exists twice (Python and JavaScript) | the page could explain a version differently from the backend | HR-005 (one contract check, every golden version and every seeded sequence) and HR-003 (each boundary checked in the page) |
| 2. Where steps stand in the picture while a span is played back or two versions are compared (Q-6) | a picture that rearranges itself at every step is hard to follow | **decided (D-696):** places kept through the playback, added steps placed by the layout without moving the others, nothing saved (HR-009) |
| 3. What follows a difference at a version boundary, or an entry that does not fit (Q-7) | how far a broken record is still explained | **decided (D-697):** named, then the span continues from the kept version as a named jump (HR-003) |
| 4. Where a version's list of entries is shown (Q-8) | the history row may be too small for a long list | **decided (D-698):** in the replay part of the history row with the controls, the current entry highlighted (HR-009) |
| 5. The size of the seeded measure (Q-9) | run time against coverage of restores, jumps and header changes | **decided (D-699):** 20 graphs (seeds 1 to 20) of 2 to 10 versions (HR-010) |
| 6. EDIT not yet merged into `goal/v4` | the red tests need EDIT's page and the v3 JS mock | D-693: step 4 after EDIT's merge; steps 1b to 3 read EDIT's text from `goal/v4.edit` |
| 7. Context graphs: header fields `categories`, `relations`, `budget` | their entries reach the page only after CONTEXT's merge | the playback and the comparison treat header fields generically (A-213: any field of the stored kind), so CONTEXT needs no change in REPLAY's modules; the golden `ctx.one` covers it once merged |

## Approval
The approval of the whole document is the owner's: tick the box (in Emacs `C-c C-c` on the line) or say so in the chat; the agent then sets the status to Approved and never before.

- [X] Approved by maldun (owner). Date:
