# High-Level Specification: G-V4.EDIT – the editor core in the graph app

**Status:** Approved (owner, 2026-11-28); open questions decided (D-614); HR-001 to HR-009 accepted by group (D-615), for the owner's tick
**Top-level spec:** `top-level-spec.md` (FR-68 to FR-73, FR-91, FR-92, NFR-18, NFR-19; REQ-GA-002 to REQ-GA-004)   **Owner:** Stefan Reiterer   **Date:** 2026-11-28
**Basis:** prototype rounds 02 (the editor at MVP level), 05 (CP21 to CP23: the profile from the backend, kinds the editor cannot change, copy within a kind; CP24 and CP25, the layout, reopened by D-609) and 06 (the context profile on the same editor, validated, D-645); decisions D-403, D-404, D-471, D-600 to D-613, D-631, D-633; IF-104 v3 (A-210 with A-226, agreed D-612). Scope after the split (D-608): the arrangement save, the copy of a step, the live store and TD-91 to TD-94 are G-V4.EDITPLUS.

## 1. Big parts and technology
EDIT adds no node and no new technology. It turns VIEW's read-only page into an editor that knows no kind of graph: the page builds its forms, checks and choices from the `kinds` answer of the backend, keeps a working copy with undo and redo, asks the check route after every change, and keeps or restores through VIEW's routes. The backend gets the routes `kinds` and `toolbox`, the header entry `change_header`, and one guard for kinds the editor cannot change. The context profile is CONTEXT's (D-631); until CONTEXT's merge a context graph is answered not editable (D-602, D-611 (4)).

| Part (node) | Purpose in EDIT | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-5 Graph app (page) | the editor core: working copy, undo and redo, forms from the profile (known fields as checked fields, other fields as text), add, remove and connect, the rule report while editing, keep with `expected_version` and the conflict told without losing the working copy, restore from the history list, the owner-only offer; the layout of the editing panel chosen after CP25 | plain JavaScript modules, no build step (REQ-GA-009), vendored vis-network 10.1.2; adapted from round 05's `edit-model.js`, `edit-panel.js`, `undo-stack.js`, `change-log.js` | existing (VIEW's page), changed | D-403, D-404, D-609 |
| N-2.1 API and accounts | routes 12 `kinds` and 13 `toolbox`; the profile table (the workflow entry; the context entry fixed until CONTEXT); the guard `unknown_kind` / `not_editable` on routes 9 and 10; `change_header` entries in derived and editor entries; header fields refused for a workflow graph | `graph_api_v2.py` (Flask, as VIEW), a profile module adapted from `graph_profiles_proto.py`; offered through **IF-104 v3** | existing, changed | A-210, D-611 |
| N-2.3 Workflow management (graph model) | reads a stored graph of a kind it does not know without failing, so the page can show it and the guard can refuse a change (round 05 finding 7) | `graph_model.py` `read_graph` | existing, changed | A-210 note |
| N-3.2 Workflows and context graphs | the one rule set behind check, keep and restore | `graph_rule_set.py` (IF-301 v4 `kinds()`, `rule_report`), unchanged by EDIT | existing, used | FR-63 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| One editor for every kind; the kind's profile comes from the backend, the page names no kind | a page per kind; a profile file shipped with the page | the owner's wish for one editor (D-403); a new kind needs no page release (ASM-9) | D-403, D-404 |
| A kind without a profile, or a kind the program does not know, can be looked at and not changed; one guard on the backend reads the same answer as the page | the page alone refuses | the page is not a trust boundary; round 05 found the write routes open (finding 6) | D-602, D-611 |
| The profile language is the field list (text, json, number, choice; paths; `need_one_of`; `closed`) | forms generated from JSON schema | the owner kept the field list (D-633); CONTEXT derives the schemas from it | D-633 |
| Rules are checked by the backend's check route after each change, and again on keep | rules in the page | one rule set (FR-63, D-363) | D-363, D-367 |
| Undo and redo over the working copies of the session; nothing is written before keep | undo through versions | FR-91, D-370 | D-370 |
| A header or description change is an entry of the record of changes (`change_header`) | versions without entries | NFR-20 of REPLAY; A-226 | D-639 F7, D-641 (5) |
| The layout of the editing panel (A in place or B side panel) is chosen by the owner in Firefox | decided on paper | the part the owner sees and uses | D-609 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | the routes, the profile, the guard | as CORE | HR-002, HR-005 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | library | vis-network (vendored, `graph_app/vendor/`) | 10.1.2, as VIEW's DEP-2 | draws the working copy | the vendored file stays | HR-001, HR-003, HR-004 | exact | the page tests on the vendored file |
| DEP-3 | library (dev only) | Playwright for Python with its Firefox build | 1.64.1 (`requirements-browser.txt`), as VIEW | the browser walks of AC-1 and AC-2 | the browser check skips with a message; the owner's demonstration stays | HR-008 | exact | as VIEW |
| DEP-4 | interface | IF-104 v3 (A-210 with A-226) | agreed 2026-11-28 (D-612), applied by the parent | the routes the page and the backend share | the page tests use the v3 mocks | HR-001 to HR-005 | frozen at G-V4 | the v3 contract suites (Python and JS) |
| DEP-5 | interface | IF-301 v4 `kinds()`, `rule_report` (RULES); v5 after RUN's merge | as merged in `goal/v4` | the rule set and the list of kinds | the guard and the rule report follow the registry | HR-002, HR-003 | frozen at G-V4 | the v4 and v5 suites |
| DEP-6 | interface | IF-302 `graph_changes` (VIEW, A-172) | v15 | the record of changes with `change_header` | unchanged: it checks only that `entries` is a list | HR-005 | frozen | IF-302 suite |

No new dependency is added.

## 3. High-level requirements
Hard bounds: **none** (owner, D-614 (5)) (as RULES, D-416, and CONTEXT, D-646 (3)): no user task depends on a time limit; the editor's checks run in milliseconds on graphs of about fifty steps. NFR-18 (a first change in under three minutes without instructions) is a validation criterion, settled in Validate (G-V5), not a bound.

### HR-001 – The editor names no kind
- Kind: rule
- Parent: FR-92
- Text: The page shall build the types of step, their forms and checks, the start content of a new step and the fields of a connection only from the `kinds` answer, and shall name no kind, type or field itself.
- Rationale: D-403, D-404; CP21 showed it with a made-up kind; CONTEXT adds its profile without changing the page's core.
- Depends on: DEP-4
- Status: Approved

### HR-002 – One guard for kinds the editor cannot change
- Kind: rule
- Parent: FR-72, FR-73
- Text: The backend shall refuse a keep or restore of a graph whose kind is unknown or not editable, with the kind and the reason, before any other check of the body, using the same answer the page reads.
- Rationale: round 05 findings 6 and 8; D-611 (2), (3): reading, the check route and the arrangement stay open.
- Depends on: DEP-1, DEP-4, DEP-5
- Status: Approved

### HR-003 – Rule report while editing, Keep blocked
- Kind: rule
- Parent: FR-69, FR-70
- Text: While the owner edits a graph, the page shall show the rule report of the working copy after every change and shall not offer Keep while the report names a broken rule.
- Rationale: FR-69 "at once … before the owner tries to keep"; one rule set behind the check route (D-363).
- Depends on: DEP-4, DEP-5
- Status: Approved

### HR-004 – A working copy with undo, nothing written before Keep
- Kind: rule
- Parent: FR-68, FR-91
- Text: The page shall hold every change of an editing session in a working copy with undo and redo, and shall write nothing to the store before the owner keeps it.
- Rationale: FR-68, FR-91, D-370.
- Depends on: DEP-2
- Status: Approved

### HR-005 – Every kept version is explained
- Kind: rule
- Parent: FR-71
- Text: The backend shall record for every kept version one entry per changed step, connection and header field, including the description, in the record of changes.
- Rationale: A-226 §3: a changed description made a version without an entry, which REPLAY cannot play back (NFR-20).
- Depends on: DEP-6
- Status: Approved

### HR-006 – Only the owner edits
- Kind: constraint
- Parent: NFR-19
- Text: The page shall offer the editor only to the owner, and the backend shall refuse every change by another account.
- Rationale: NFR-19, D-370; the backend side is VIEW's (REQ-API-032 to 034), the page side EDIT's.
- Depends on: DEP-4
- Status: Approved

### HR-007 – Content shown as text
- Kind: constraint
- Parent: NFR-19
- Text: The page shall show every field, name and tool of a step in the editor as text, and shall never run or interpret it as markup.
- Rationale: TLS 3.5: a graph's content may come from outside and contain code text (VIEW's FR-54).
- Depends on: DEP-2
- Status: Approved

### HR-008 – Measure: AC-1 and AC-2 end to end
- Kind: measure
- Parent: FR-68, FR-69, FR-70, FR-71, FR-72, FR-73, FR-91, FR-92
- Text: The browser walks of AC-1 and AC-2 shall end with the kept version and the told conflict, and every refused change shall be refused with the same rules while editing and on keep.
- Method: browser walks in Firefox on the files backend (AC-1: add a step and a connection, change a field through its form and one through the other-fields text, a value refused by its form, undo two changes and redo one, a cycle refused with the rule named, keep, version 4, restore version 2; AC-2: two sessions, the second keep told of the conflict with its working copy intact), plus one graph per workflow rule through check and keep.
- Metric: 0 differences between the reports of check and keep; 0 writes before keep; the working copy after a conflict equal to the one before it.
- Rationale: AC-1 and AC-2 of the top-level spec.
- Reference: Fedora host, Python 3.12, Firefox of DEP-3.
- Detail in: the test requirements of this subgoal.
- Status: Approved
- History: Commit of G-V4.EDIT, 2026-11-29: Relaxed TD-120 (D-684, as D-502 for TD-91 to TD-95); Commit of G-V4.CONTEXT, 2026-11-30: `Relaxed: TD-120` and its Target removed, TD-120 done (its target built in G-V4.CONTEXT, D-656; TC-IF-104-35, TC-API-070, TC-GA-043 green after the update with `goal/v4`).

### HR-009 – Measure: another account cannot change anything
- Kind: measure
- Parent: NFR-19
- Text: For an account other than the owner's, the page shall offer no editing control and the backend shall accept no change through any route that changes something.
- Method: a browser walk as `guest` over a workflow graph (no editing control shown), and each changing route of IF-104 v3 called as `guest`.
- Metric: 0 editing controls shown; 0 changes accepted (every call 403 `not_owner`, no new version).
- Rationale: NFR-19; the backend side is VIEW's and is checked again with the v3 routes.
- Reference: as HR-008.
- Detail in: the test requirements of this subgoal.
- Status: Approved

NFR-18 has no measure here: it is a validation criterion (VAL, Validate of G-V5). FR-74, FR-94 and FR-95 are G-V4.EDITPLUS's (D-608); the spec check still lists them because they are items of this top-level spec.

## 4. Split proposal
### Nodes (decomposition)
No new node. The interface that changes: **IF-104 v3** (A-210 with A-226; agreed, D-612).

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| EDIT (this, the core) | the owner changes a workflow graph in the web app, checked by the rules, kept as a version, restored, conflicts told; other kinds refused | FR-68 to FR-73, FR-91, FR-92, NFR-18, NFR-19 | split from EDITPLUS (D-608) so the core reaches CONTEXT early; about 20 requirements and five or six tasks expected (IF-104 v3 backend; the read path; the editor core in the page; forms from the profile; the layout; the browser walks) | HR-008 |
| EDITPLUS | arrangement save, copy of a step, live store, TD-91 to TD-94 | FR-74, FR-94, FR-95 | after EDIT's merge (D-608) | its own plan |
Keep EDIT together: below the split signals after D-608.

## 5. Integration with the existing system
- Changed: `graph_api_v2.py` (routes `kinds`, `toolbox`, the guard, `change_header` in `derive` and in the editor's entries, header fields refused for a workflow graph), a new profile module next to it (the workflow entry; the context entry fixed), `graph_model.py` (`read_graph` of an unknown kind), the page modules of `graph_app/` (the editor core added to VIEW's page; `step-marks.js` and `panel.js` keep their workflow knowledge until a later slice, round 05 finding 4). The contract `contracts/IF-104-graph-api.md` to v3 with its mocks and suites (protected: through A-210 at G-V4).
- Unchanged: `graph_rule_set.py`, `graph_tables.py` (IF-301 v6 is CONTEXT's), `storage.py`, IF-302.
- Protected tests: the v2 suites of IF-104 stay and pass; the v3 suites are new (EDIT's step 4).
- Notes for other subgoals: CONTEXT fills the context entry of the profile and switches the workflow field lists to IF-301 v6's (open question 2 below); EDITPLUS builds `copy-step` and the arrangement save on this core.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| 1. The layout of the editing panel is open until CP25 | requirements of the page's layout wait | round 05 CP24 runs now (D-609); the layout requirements are written after the owner's choice, the rest before |
| 2. Where the workflow field lists live before IF-301 v6 | two copies of the field lists (EDIT's profile, CONTEXT's `graph_tables`) for a while | **decided (D-614 (2)):** EDIT keeps the workflow field lists in the profile table; CONTEXT's REQ-GTB-067 / HR-008 then makes the profile read IF-301 v6's lists (one source) |
| 3. Reading a stored graph of an unknown kind fails today (round 05 finding 7) | FR-72, FR-73 cannot show the graph before refusing | **decided (D-614 (3)):** EDIT fixes the read path (a requirement of N-2.3, REQ-WFM from 172) |
| 4. VIEW's `step-marks.js` and `panel.js` still name the workflow kind (round 05 finding 4) | a context graph is drawn with workflow shapes until CONTEXT's look table | CONTEXT's look per category (D-639 F9) and a later slice; EDIT's editor core names no kind (HR-001) | G-V4.EDITPLUS (split from G-V4.EDIT, D-608) | [X] Stefan Reiterer (owner) |   2026-11-28    | 
| 5. Hard bounds | none | **decided (D-614 (5))** |

## Approval
Reviewed item by item with the owner (review log: `../../review-log.md`). The approval of the whole document is the owner's: tick the box (in Emacs `C-c C-c` on the line) or say so in the chat; the agent then sets the status to Approved and never before.

- [X] Approved by maldun (owner). Date: 2026-11-28
