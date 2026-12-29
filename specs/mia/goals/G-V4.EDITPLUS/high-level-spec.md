# High-Level Specification: G-V4.EDITPLUS – arrangement save, copy of a step, live store, viewer defects

**Status:** Draft (Plan step 1a, 2026-11-29), for the owner's review; open points Q-1 to Q-7 decided (D-787 to D-793)
**Top-level spec:** `../G-V4.EDIT/top-level-spec.md` (FR-74, FR-94, FR-95; approved 2026-11-20, D-389) and the Targets of TD-91 to TD-94 (`../../deferred.md`; REQ-GA-045, 021 under FR-48, REQ-GA-027, 037 under FR-50 of `../G-V4.VIEW/top-level-spec.md`)   **Owner:** Stefan Reiterer   **Date:** 2026-11-29
**Basis:** goal and scope `goal.md` (Agreed, D-780); the owner's answers D-781 (the living MVP's live store is its own copy), D-782 (numbers), D-783 (the TD-91 to TD-94 triggers in the first amendment), D-784 (no prototype round: rounds 02, 03, 05 with CP21 to CP23), D-785 (order with CONTEXT), D-786 (keep together); the step-1a answers D-787 to D-793; earlier: D-363 (2), D-371 (the arrangement is a record of its own, not a version, not in the record of changes), D-425 B (VIEW reads the arrangement, saving is the editor's), D-471 (3) (writes to the live store, then `move_graph` into the copy; read-only from `store.live_reachable` and `me.owner`, no new field), D-544 (writes with a copy set go to the live store), D-611 (3) (the arrangement of a non-editable graph can be saved), D-618 (a placed step can be dragged again), D-656 (route 8's record check is CONTEXT's), D-673 (golden 11 and 12 corrected by EDITPLUS), D-693 (REPLAY and EDITPLUS: the second to merge resolves), D-696 (REPLAY keeps places during a playback and saves nothing); IF-104 v3 (A-210, A-213; route 14 `copy-step`); reuse map R2, R5, R6, R8.

## 1. Big parts and technology
EDITPLUS adds no node, no new technology and no new dependency, and has no model step (`agent-app` does not apply). It finishes three items on EDIT's editor core and closes four viewer defects:

- **Arrangement save (FR-74):** the page saves the places of a graph's steps, on the owner's "Save arrangement" button and once after each successful Keep (D-788, D-789), through VIEW's route 11 (`save_arrangement`, REQ-API-044, 050, IF-302 `arrangements`; Verified in VIEW, used unchanged). One record per graph, the same for every account, never a version and never an entry of the record of changes (D-363 (2), D-371).
- **Copy of a step (FR-94):** the backend builds route 14 `copy-step` as IF-104 v3 states it (A-210); the page offers a copy form (round 03's `copy-panel.js`, R8 adapt). The copy is an independent step of the target graph with its own history from that version on. Golden examples 11 and 12 name a step that does not exist and are corrected by a joint amendment (D-673).
- **Live-store writes (FR-95):** every write of the editor (save, restore, arrangement, copy) goes to the live store (TRANSFER's REQ-API-066, D-544); the editor is read-only, with the reason, while `store.live_reachable` is false or `me.owner` is false (D-471 (3)). After each successful write the backend moves that graph into the copy before it answers (D-787), which changes TRANSFER's Verified REQ-API-066. In the living MVP the live store is its own copy of the data folder (D-781).
- **The four viewer fixes (OC-4):** the Targets of TD-91 to TD-94 become the requirements as written (REQ-GA-045, 021, 027, 037 of N-5, with History lines; D-600 (2), D-608).

| Part (node) | Purpose in EDITPLUS | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-5 Graph app (page) | the arrangement save by the button and after Keep; the copy form (target graph of the same, editable kind, the name, the refusals named); read-only with its reason from `store` and `me`, also when a write answers 503 `store_unreachable`; one status-band line for any other failure; only the graph chosen last drawn; untrusted and missing steps told apart by their look; the trust fields of every processing or loop-controlling step | plain JavaScript modules, no build step (REQ-GA-009), vendored vis-network 10.1.2; R6's arrangement helpers (keep+tests), R8's `copy-panel.js` (adapt) | existing (VIEW's page, EDIT's editor core), changed | D-425 B, D-471 (3), D-600 (2), D-784 |
| N-2.1 API and accounts | route 14 `copy-step` (owner, the kind guard of both graphs, `kinds_differ`, `same_graph`, `name_taken`, `not_found`, `invalid`, the rules and the record check as route 9, one `add_step` entry of kind `editor` in the target's record); the write path to the live store with a copy set, and the move of the written graph into the copy (D-787) | `graph_api_v2.py` (Flask, as VIEW and EDIT), R5's copy-step route (adapt); offered through **IF-104 v3** | existing, changed | A-210, D-471 (3), D-544 |
| N-3.1 Storage layer | the live store and its copy, `move_graph` (one graph with its records and arrangement, REQ-SLY-030, 031) and `sync_store` | `graph_store_transfer.py`, `storage_copy.py` (TRANSFER), used unchanged | existing, used | D-460, D-544 |
| N-3.3 Memories, history, feedback | the records `arrangements` and `graph_changes` (IF-302) | unchanged | existing, used | D-425 B, A-172 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| EDITPLUS is planned on EDIT's merged core and goal record as agreed; OC-3 names the live store of the MIA the owner works in, and the arrangement | agreed with changes to OC-3; discuss first | the owner's step-0 gate | D-780 |
| The living MVP's live store is its own copy of the data folder; its editor writes there and never reaches the owner's data. The path "live store, then the copy" is checked by tests and a smoke on a throw-away database (as SMOKE-TRANSFER-001 on `mia_smoke`); real use follows the owner's gate that moves the live store to the database | a read-only editor in the living MVP | the living MVP runs unreleased code on a copy (D-750 (2), D-754); MIA runs on files without a copy today (D-460 (1), D-553 (1)) | D-781 |
| Numbers: D-780 to D-809, A-270 to A-279, TD-130 to TD-139, REQ-GA and TC-GA from 140, TR-EDITPLUS-nnn | another block | free on every branch | D-782, D-706 |
| The Trigger lines of TD-91 to TD-94 change with EDITPLUS's first amendment (step 4) to "met: the Plan of G-V4.EDIT (D-600 (2)); carried by G-V4.EDITPLUS (D-608), closes at its merge"; the owner installs it | leave them until 2026-12-31; a separate amendment now | the records moved here with the split; `deferred.md` is protected | D-783 |
| No prototype round; rounds 02, 03 and 05 (CP21 to CP23) are the reference | a short mock-up round of the copy form and the read-only notice | arrangement, copy and the editor were validated there | D-784 |
| EDITPLUS's checks do not rely on `ctx.one` being non-editable (`demo.one` where a non-editable graph is needed); route 8's record check is named as CONTEXT's; whichever of CONTEXT and EDITPLUS merges second first merges `goal/v4` into its branch and resolves | hold step 4 until CONTEXT is merged | CONTEXT's A-230 makes context graphs editable (D-655) | D-785, D-656 |
| One goal; the four viewer defects are one early task | a small subgoal of their own | below every split signal; one page, one save path | D-786 |
| The arrangement is one record per graph, the same for every account, not a version and not in the record of changes; route 11 used unchanged | places per account; moves in the record of changes | FR-74 "the same for everyone"; moves are a record of their own (D-371) | D-363 (2), D-371, D-425 B |
| Route 14 as A-210 wrote it, with its golden 11 and 12 corrected to an existing step | a page-side copy into the target's working copy, kept by route 9 | the route is agreed by every consumer (D-612); the record of the target names the copy as one `add_step` entry | A-210, D-612, D-673 |
| Read-only follows `store.live_reachable` and `me.owner`; no new field | a new field `writable` in route 2 | no interface change | D-471 (3) |
| After each successful write with a copy set, the written graph with its records and arrangement is moved into the copy before the answer; a failed move leaves the write standing for the next sync | the copy follows only at the next sync, a lagging graph read-only | the page reads the copy (REQ-API-060): without the move it shows the old version after Keep and the next Keep conflicts; changes TRANSFER's Verified REQ-API-066 | D-471 (3), D-787 |
| The arrangement is saved by a "Save arrangement" button of the owner, and once after each successful Keep with all drawn places | saved after each drop; drop and button | the owner's choice, as validated in round 05 | D-788, D-789 |
| The copy form only outside an editing session, on a selected step of the shown stored version, for the owner | also inside a session | a copy writes another graph from a stored version | D-790 |
| A write answered `store_unreachable` keeps the working copy; read-only with the reason until the store answers | the working copy dropped | no unkept work lost | D-791 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | route 14, the write path, the backend checks | as CORE | HR-003, HR-004, HR-007, HR-008, HR-016, HR-017 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | library | vis-network (vendored, `graph_app/vendor/`) | 10.1.2, as VIEW's DEP-2 | the picture, the drop of a step, the look of untrusted and missing steps | the vendored file stays | HR-001, HR-012, HR-015 | exact | the page tests on the vendored file |
| DEP-3 | library (dev only) | Playwright for Python with its Firefox build | 1.64.1 (`requirements-browser.txt`), as VIEW and EDIT | the browser walks of HR-015 to HR-018 | the browser check skips with a message; the owner's demonstration stays | HR-015 to HR-018 | exact, updated only by the owner | as VIEW |
| DEP-4 | tool | Node.js (`node --test`) | as installed on the host (22.22.0 on 2026-11-29), as VIEW's DEP-7 | the page module checks with the v3 JS mock | as today | HR-001, HR-002, HR-006, HR-009 to HR-014, HR-018 | as today | `tests/js/*.test.mjs` |
| DEP-5 | interface | IF-104 v3 (A-210, A-213): routes 1 `me`, 2 `store`, 9 to 11, 14 `copy-step`, the v3 refusals | agreed 2026-11-28 (D-612), merged with EDIT (`25bf33b6`); golden 11 and 12 corrected by a joint amendment of EDITPLUS (D-673) | everything the page writes and every refusal it names | the page tests use the v3 mocks; a change is a joint amendment at G-V4 | HR-001 to HR-006, HR-009, HR-010, HR-016 | frozen at G-V4 | the v3 contract suites (Python and JS), TC-IF-104-33 and 34 kept for golden 11 and 12 |
| DEP-6 | code | route 8 `check` with the record check (CONTEXT's T-04, TD-120's target) | as merged in `goal/v4` after CONTEXT's merge | route 14 refuses as route 9 does, and the page withholds Keep on a record refusal | until CONTEXT's merge a record refusal shows first on Keep (TD-120, EDIT's HR-008 Relaxed); EDITPLUS's checks do not depend on it (D-785) | HR-003, HR-004 | as CONTEXT | CONTEXT's TC-IF-104-35 (golden 17), TC-API-070, TC-GA-043 |
| DEP-7 | interface | IF-302 `arrangements`, `graph_changes` (VIEW, A-172) | v15 | the arrangement record; the target's record of a copy | unchanged | HR-001, HR-003 | frozen | IF-302 suite |
| DEP-8 | code | TRANSFER's live store and copy: `copy` setting, writes to the live store (REQ-API-066), `move_graph` (REQ-SLY-030, 031), `sync_store`, AutoSync (REQ-API-061, 062), the store answer (REQ-API-064); a throw-away postgres:16 under podman | as merged in `goal/v4` | FR-95's path and its checks on files and PostgreSQL | the PostgreSQL checks skip where podman, the image or psycopg 3 is missing, as TRANSFER's | HR-007, HR-008, HR-009, HR-017 | as TRANSFER | TRANSFER's acceptance tests, SMOKE-TRANSFER-001 |
| DEP-9 | deployment | the living MVP (G-V4 T-LIVE-01, D-750 to D-755): its own data volume, refreshed after each merge into `goal/v4` | `deploy/deploy-current.sh`, `deploy/compose.live.yaml` as merged | where EDITPLUS's work is first used; its live store is its copy (D-781) | the refresh is behind the fast stages; a failed refresh keeps the last state | HR-007, HR-017 | as G-V4 | the refresh's checksum check of the release's data folder (D-754) |

No new dependency is added.

## 3. High-level requirements
Hard bounds: **none proposed** (as VIEW, D-425 E-H, EDIT, D-614 (5), and REPLAY): no user task of EDITPLUS depends on a time limit. The time from Save arrangement to the saved record, from Copy to the target's new version, and from Keep to what the copy shows are measured smoke numbers in the low-level spec. Decided by the owner: no hard bound (D-792).

### Arrangement (FR-74)

### HR-001 – The page saves the arrangement
- Kind: rule
- Parent: FR-74
- Text: When the owner presses "Save arrangement", the page shall save the places of all the graph's drawn steps through route 11 as the graph's one arrangement, without a new version and without an entry in the record of changes.
- Rationale: FR-74 and AC-3 ("moves steps, closes the page, opens it later and finds them where they were left"); the owner chose the button of round 05 over a save after each drop (D-788, D-618): a drop alone saves nothing, and leaving the graph with moved but unsaved steps loses those places. All drawn steps are saved so the picture reopens as it was left, also the steps the solver placed. A non-editable kind's arrangement is saved too (D-611 (3)). Only the owner gets the button (route 11 is the owner's); another account's drag stays on its page (REQ-GA-032). Keep saves the places once more (HR-002). Two owner sessions: the last save counts (FR-74).
- Depends on: DEP-2, DEP-5, DEP-7
- Status: Approved
- History: Approved confirmed in Emacs on 2026-11-29

### HR-002 – Keep saves the places once; when nothing is saved
- Kind: rule
- Parent: FR-74
- Text: When a Keep succeeds, the page shall save the places of all drawn steps once through route 11; while an earlier version is shown, a playback or comparison runs, or the live store cannot be reached, it shall offer no arrangement save.
- Rationale: an earlier version may lack steps of the current one; REPLAY saves nothing during a playback (D-696); a write while the live store is unreachable would be refused (HR-009). Route 11 ignores the places of steps not kept yet, so the steps added in an editing session get theirs right after a successful Keep, together with all other drawn places (D-789); apart from that one save the arrangement is saved only by the button (D-788). Two "shall"s in one item here; step 1b splits them into atomic requirements.
- Depends on: DEP-5
- Status: Approved
- History: Approved confirmed in Emacs on 2026-11-29

### Copy of a step (FR-94)

### HR-003 – Route 14 copies a step as an independent step
- Kind: rule
- Parent: FR-94
- Text: When the owner copies a step into another graph of the same, editable kind, the backend shall add a deep copy of its data without connections as a new version of the target, with one `add_step` entry of kind `editor` in the target's record, and change nothing else.
- Rationale: IF-104 v3 route 14 (A-210); "its own history from that moment" (FR-94): a later change of either step leaves the other as it was; the source graph gets no version. The record check and the rules of the target's kind apply as on route 9 (`rules_broken`, `refused`).
- Depends on: DEP-1, DEP-5, DEP-6, DEP-7
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-004 – A refused copy writes nothing and says why
- Kind: rule
- Parent: FR-94
- Text: If a copy names graphs of two kinds, a kind the editor cannot change, the same graph, a name already used, an unknown step or a broken rule, then the backend shall write no version and answer the refusal of IF-104 v3, naming both kinds where they differ.
- Rationale: FR-94's outcome ("refused naming both kinds and nothing is written"); the kind guard of both graphs comes first (IF-104 v3 "Kinds the editor cannot change"). The page names the refusal in words (HR-006, HR-010).
- Depends on: DEP-1, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-005 – Golden 11 and 12 copy an existing step
- Kind: constraint
- Parent: FR-94
- Text: The golden examples 11 and 12 of IF-104 v3 shall copy a step that `cp2.multi` has, changed by a joint amendment with their mocks and contract suites.
- Rationale: D-673: they copy "step `a` of `cp2.multi`", which has only `var.in`, `step.write`, `var.out`; the cases are TC-IF-104-33 and 34. The step chosen and the wording are written with the cases in step 3 (proposal: `step.write`); every consumer (VIEW, EDIT, CONTEXT, REPLAY) agrees at G-V4 (D-612's way); REPLAY's golden store does not use golden 11 (D-710).
- Depends on: DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-006 – The copy form offers only what can be copied
- Kind: rule
- Parent: FR-94
- Text: When the owner opens the copy form for a selected step of the shown stored version outside an editing session, the page shall offer as targets only the other graphs of the same kind whose kind is editable, with the step's ID as the proposed name.
- Rationale: round 03 and 05 (CP23, `copy-panel.js`, R8); the backend still refuses on its own (HR-004), the page is not a trust boundary (D-611). The form is offered only to the owner, only outside an editing session, on a selected step of the shown stored version (D-790).
- Depends on: DEP-4, DEP-5
- Status: Approved
- History: Approved confirmed in Emacs on 2026-11-29

### Live store (FR-95)

### HR-007 – Every write goes to the live store
- Kind: rule
- Parent: FR-95
- Text: While a copy is set, the backend shall write every keep, restore, arrangement and copy of a step to the live store and write none of them to the copy directly.
- Rationale: FR-95; TRANSFER's REQ-API-066 for save, restore and arrangement (D-544); route 14 joins them. The living MVP has no copy set: its store is its own copy of the data folder, so its writes stay there (D-781, D-754).
- Depends on: DEP-1, DEP-8, DEP-9
- Status: Approved
- History: Approved confirmed in Emacs on 2026-11-29

### HR-008 – The kept change reaches the copy
- Kind: rule
- Parent: FR-95
- Text: When a write to the live store succeeds while a copy is set, the backend shall move that graph with its records and arrangement into the copy before it answers, and say in the answer when the move did not run.
- Rationale: D-471 (3) ("write to the live store, then `move_graph` into the copy"). Without it the page reads the copy (REQ-API-060) and shows the old version after Keep, the next Keep is a conflict against the live version, and a saved arrangement is lost on reopening until the next sync, which breaks OC-1 and OC-3. Decided D-787. **This changes a Verified requirement of a merged sibling, TRANSFER's REQ-API-066** ("the copy unchanged"): step 1b drafts the change in the in-force pattern with a History line for the owner's approval, and the owner may record TRANSFER's agreement as a row of G-V4's Joint amendments table. When the move cannot run (the copy's lock held by a sync, a conflict), the write stands and the next sync carries it (OC-3).
- Depends on: DEP-1, DEP-8
- Status: Approved
- History: Approved confirmed in Emacs on 2026-11-29

### HR-009 – Read-only when the live store cannot be reached
- Kind: rule
- Parent: FR-95
- Text: While `store.live_reachable` is false, the page shall show the graph, offer no editing, copy or arrangement save, and say in the status band that changing is not possible now because the live store does not answer.
- Rationale: FR-95's outcome ("can be looked at, the editor says that changing is not possible now and why, and nothing is kept"); D-471 (3). The edit state is `read-only` (REQ-GA-017, a change of a Verified requirement with a History line at step 1b, goal.md Open points). FB-2 of the prototype (live store unreachable, step not tried) is a scenario of it. When a write answers 503 `store_unreachable`, the page keeps the working copy, goes read-only with the same reason, and offers Keep again once the store answers (D-791).
- Depends on: DEP-4, DEP-5, DEP-8
- Status: Approved
- History: Approved confirmed in Emacs on 2026-11-29

### Viewer fixes (TD-91 to TD-94)

### HR-010 – One line for any other failure, the picture stays
- Kind: rule
- Parent: FR-48
- Text: If a route answers with an error other than "not logged in" or "store does not answer", or does not answer at all, then the page shall name the failure and its reason in one line of the status band and keep what it shows.
- Rationale: REQ-GA-045 as written (TD-91's Target, D-502 (2)); the page's error path also carries EDITPLUS's writes (copy, arrangement).
- Depends on: DEP-4, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-011 – Only the graph chosen last is drawn
- Kind: rule
- Parent: FR-48
- Text: When the owner chooses several graphs one after the other, the page shall draw only the graph chosen last, whatever order the answers arrive in.
- Rationale: REQ-GA-021 without its known gap (TD-94's Target, D-502 (3)); saves on the same path make a stale answer matter more.
- Depends on: DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-012 – Untrusted and missing steps differ at a glance
- Kind: design
- Parent: FR-50
- Text: The page shall draw an untrusted step and a missing step so that they differ in border or shape without reading their words.
- Rationale: REQ-GA-027 without its known gap (TD-92's Target, D-502 (3)); today both are dashed. The look is chosen in step 1b from the page's tokens and shown to the owner in Firefox before it is fixed (`sample.broken`, `sample.code`; D-793).
- Depends on: DEP-2, DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-013 – Trust fields of every processing step
- Kind: rule
- Parent: FR-50
- Text: When the owner selects a processing or loop-controlling step, the page shall show its trust, lifecycle, reason, changed since trusted and code in the left column, also when the step carries no trust of its own.
- Rationale: REQ-GA-037 without its known gap (TD-93's Target, D-502 (3)): a transform step without a toolbox entry is marked untrusted, and the column must say why.
- Depends on: DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### Constraints

### HR-014 – Copy form and notices shown as text
- Kind: constraint
- Parent: FR-94
- Text: The page shall show every graph ID, step name, reason and refusal in the copy form, the read-only notice and the status band as text, and shall never run or interpret it as markup.
- Rationale: TLS 3.5 of EDIT; a step's ID and a refusal's `detail` may come from an imported graph (EDIT's HR-007, VIEW's FR-54).
- Depends on: DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### Measures

### HR-015 – Measure: AC-3, the arrangement reopened
- Kind: measure
- Parent: FR-74
- Text: After the owner drags steps of a graph and the page is closed, the graph opened again by the owner and by a second account shall show every step at its saved place, with the version list unchanged.
- Method: browser walk in Firefox on the files backend (AC-3 of EDIT's top-level spec): the owner drags three steps of `cp2.multi`, presses Save arrangement, closes the page, opens it again; a second account (`guest`) opens it; a second owner session drags one of the steps again and saves, and the first reopens (last save counts); a step added and kept in an editing session reopens at its place (D-789); route 5 before and after. Repeated on `demo.one` (a kind the editor cannot change, D-611 (3)).
- Metric: 0 steps off their saved place by more than 1 px (route 11 rounds to whole numbers); 0 new versions; 0 entries added to the record of changes.
- Rationale: FR-74's outcome; AC-3.
- Reference: Fedora host, Python 3.12, Firefox of DEP-3, a throw-away files store.
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-016 – Measure: an independent copy, and refusals that write nothing
- Kind: measure
- Parent: FR-94
- Text: A step copied into another workflow graph shall have the same data in the target, and a later change of either step shall leave the other unchanged; every refused copy shall write no version.
- Method: golden 11 and 12 as corrected (HR-005) through the v3 contract suites on the files and PostgreSQL backends and the v3 mocks; a browser walk in Firefox: copy `step.write` of `cp2.multi` into `plan.b`, change the source and keep, read `plan.b`; the refusals `name_taken`, `same_graph`, `kinds_differ` (into a context graph), `not_editable` (into `demo.one`), each named in the page.
- Metric: 1 new version of the target with 1 `add_step` entry; the copied data equal to the source's (as the backend's `content` compares); 0 versions written by the refusals; 0 changes of the source graph.
- Rationale: FR-94's outcome and its refusal clause.
- Reference: as HR-015, plus podman and postgres:16 (local image, never pulled).
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-017 – Measure: live store first, read-only when it is gone
- Kind: measure
- Parent: FR-95
- Text: With a copy set, a keep, a restore, an arrangement and a copy of a step shall be in the live store and shown from the copy when the write answers (HR-008), and with the live store unreachable the page shall be read-only with its reason and nothing shall be written.
- Method: backend checks with a files live store and a files copy, and with a throw-away postgres:16 live store and a files copy (DEP-8): each write, then the copy read; the live store's address made unreachable, each write route called and the store answer read; a browser walk in Firefox over the same two states; a smoke on a throw-away database `mia_smoke` as SMOKE-TRANSFER-001 (D-781); in the living MVP one keep, then the release's data folder compared by its checksum (D-754).
- Metric: 4 of 4 writes in the live store and 0 written to the copy directly; the copy shows each kept version when the write answers (D-787), and after a failed move at the next sync; with the live store unreachable 0 editing controls offered, 1 status-band line with the reason, 0 records written anywhere; in the living MVP 0 changed files in the release's data folder.
- Rationale: FR-95's outcome; OC-3 including the living MVP (D-781).
- Reference: as HR-016; the living MVP of DEP-9.
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

### HR-018 – Measure: the four viewer fixes
- Kind: measure
- Parent: FR-48, FR-50
- Text: The page shall meet the Targets of TD-91 to TD-94 on the v3 JS mock and in Firefox.
- Method: node checks with the v3 JS mock: answers 404, 500 and none on opening a graph (TD-91); two graphs chosen with the first answer arriving last (TD-94); the drawing options of an untrusted and a missing step (TD-92); the left column of a transform step without trust (TD-93); the owner's close look in Firefox at `sample.broken` and `sample.code` for TD-92.
- Metric: 1 status-band line per failure with the picture unchanged; the graph chosen last drawn in 1 of 1 out-of-order cases; untrusted and missing differ in at least one of border style, border colour or shape; 5 of 5 trust fields shown.
- Rationale: TD-91 to TD-94, their Targets as the measures (D-600 (2)); the records close at EDITPLUS's merge (D-783).
- Reference: Fedora host, Node of DEP-4, Firefox of DEP-3.
- Detail in: the test requirements of this subgoal (step 3).
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29

## 4. Split proposal
### Nodes (decomposition)
No new node. Changed: N-5 (page), N-2.1 (route 14, the write path); used: N-3.1, N-3.3. The interface that changes: **IF-104 v3**, only golden 11 and 12 by a joint amendment (D-673). TRANSFER's REQ-API-066 changes with a History line (N-2.1, Verified, D-787), no interface change; the owner may record TRANSFER's agreement in G-V4's Joint amendments table.

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| EDITPLUS (this, one goal) | the arrangement kept, a step copied, the live store written and read-only when gone, the four viewer defects fixed | FR-74, FR-94, FR-95; REQ-GA-045, 021, 027, 037 | below every split signal (3 top-level items, 4 viewer requirements, about 20 requirements and 6 tasks expected, one reviewer); one page and one save path (D-786) | HR-015 to HR-018 |
| not cut: the viewer fixes as a subgoal | – | – | D-786: one early task instead | – |

Keep EDITPLUS together. Expected task cut (step 5): (1) the four viewer fixes; (2) route 14 and golden 11, 12; (3) the copy form; (4) the arrangement save; (5) the write path with a copy (HR-008) and read-only (HR-009); (6) the browser walks and the smoke.

## 5. Integration with the existing system
- Changed: `graph_api_v2.py` (route 14; after a write with a copy set, the move of the written graph into the copy, D-787); the page modules of `graph_app/`: `api.js` (`saveArrangement`, `copyStep`), `viewer.js` (the status-band line, the guard of the last choice, the left column, the places of the drawn steps), `drawing.js` and `step-marks.js` (the look of an untrusted step), `editor.js`, `edit-panel.js` (read-only from `store` and `me`, the copy form from R8's `copy-panel.js`), `store-note.js` (the read-only reason). The contract `contracts/IF-104-graph-api.md` golden 11 and 12 with both v3 mocks and suites (protected: joint amendment, step 4).
- Unchanged: `graph_rule_set.py`, `graph_tables.py`, `storage.py`, `storage_copy.py`, `graph_store_transfer.py` (called, not changed), IF-302, routes 1 to 13.
- **Shared page modules and who resolves:** `editor.js`, `edit-model.js`, `edit-panel.js` (EDIT's core) are changed by CONTEXT's T-05 (staged on `goal/v4.context`: about 240 lines); `drawing.js` and `step-marks.js` by CONTEXT's T-06 and by REPLAY (marks of a playback and the comparison); `api.js`, `app.js`, `viewer.js`, `history.js` by REPLAY. Rule: whichever of CONTEXT and EDITPLUS merges second into `goal/v4` first merges `goal/v4` into its branch and resolves (D-785); the same between REPLAY and EDITPLUS (D-693). EDITPLUS keeps its changes in these modules small and in functions of their own (the copy form, the arrangement save and the read-only reason as separate modules), so a merge touches few lines.
- `goal/v4` moved after this branch was cut (TINY's merge `7752f431` and its docs, with code in `web_app.py` and `tools/`); not merged into this branch at step 1a (not docs-only); taken in at the next step that needs it.
- Protected tests: VIEW's, EDIT's and TRANSFER's stay; VIEW's checks of REQ-GA-021, 027, 037 and 045 (TC-GA-017, 023, 024, 029 and the interim ones) are kept or changed by EDITPLUS's first amendment with the trigger lines (D-783); the new checks are written in step 4 and staged under `specs/mia/amendments/A-27n/` for the owner.
- Current-state deployment: the living MVP (http://127.0.0.1:8686, https://localhost:8687) gets EDITPLUS's work at its merge into `goal/v4` (D-750 (3)); its editor writes its own store (D-781).

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| Q-1. With a copy set the page reads the copy (REQ-API-060) but writes the live store (REQ-API-066): after Keep the page would show the old version, the next Keep would conflict, a saved arrangement would be lost on reopening until the next sync | OC-1 and OC-3 fail with a copy set | **decided (D-787):** the written graph moved into the copy before the answer (HR-008); changes TRANSFER's Verified REQ-API-066 at step 1b, TRANSFER's agreement as a Joint amendments row if the owner wants it |
| Q-2. When the page saves the arrangement | AC-3 names no save action | **decided (D-788, not the recommended option):** a "Save arrangement" button for the owner (HR-001); moved but unsaved places are lost when the graph is left |
| Q-3. Places of steps added in an editing session | route 11 ignores steps that are not kept yet | **decided (D-789):** saved once after a successful Keep with all drawn places (HR-002) |
| Q-4. When the copy form is offered | a copy writes another graph from a stored version | **decided (D-790):** owner only, outside an editing session, on a step of the shown stored version (HR-006) |
| Q-5. A write answered 503 `store_unreachable` during an editing session | the owner could lose unkept work | **decided (D-791):** the working copy stays, read-only with the reason, Keep back once the store answers (HR-009) |
| Q-6. Hard bounds | – | **decided (D-792):** none |
| Q-7. The look of an untrusted versus a missing step | the owner sees it | **decided (D-793):** chosen at step 1b from the page's tokens, shown in Firefox before it is fixed (HR-012) |
| Merges with CONTEXT and REPLAY in the same page modules | conflicts at the second merge | D-785, D-693: the second to merge resolves; small separate modules (section 5) |
| CONTEXT not merged: route 8 without the record check | a record refusal of a copy shows only as the route's answer, not before | D-656: CONTEXT builds it; EDITPLUS's checks do not depend on it (D-785) |
| TD-91 to TD-94 have the date 2026-12-31 in their triggers | `trace_check.py` reports a passed trigger if EDITPLUS is not merged by then | D-783: the trigger lines change with the first amendment |
| The living MVP and the release differ in their store (copy vs files today) | the owner could think the living MVP's edits reach his data | D-781 stated in HR-007 and checked by HR-017's checksum |

## Approval
Reviewed item by item with the owner (review log: `../../review-log.md`). The approval of the whole document is the owner's: tick the box (in Emacs `C-c C-c` on the line) or say so in the chat; the agent then sets the status to Approved and never before.

- [X] Approved by maldun (owner). Date: 2026-11-29
