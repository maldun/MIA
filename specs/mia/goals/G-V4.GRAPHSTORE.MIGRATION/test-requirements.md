# Test requirements: G-V4.GRAPHSTORE.MIGRATION

**Test spec:** `test-spec.md`   **Status:** Approved by the owner 2026-11-29 (each item signed); written by the agent by delegation (D-560). Staged copy of amendments A-242 and A-243 (D-574, D-575): TR-MIGRATION-001, 005, 009, 011 changed by A-243; TR-MIGRATION-003 by A-242; TR-MIGRATION-001, 009, 010 (Applies to) by A-244 (D-578); TR-MIGRATION-009 (defect list) by A-245 (D-580)

At the merge TR-MIGRATION-001 to 012 go unchanged into the protected `specs/mia/test-requirements.md` (new section at the end), through an owner's script as for RUN. TR-CORE-001 and 002 (the failing backend) and TR-TRANSFER-004 (interruptions counted by writes) are adopted where named.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. Setup kind: the verdict depends on the setup; written out and reviewed in detail. Unit kind: exact expected values; grouped and signed off as a group. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values, signed off as a group | TR-MIGRATION-001 |
| 2 | DA | Data: the review document, the six fixtures, the fingerprint | TR-MIGRATION-002, TR-MIGRATION-003, TR-MIGRATION-004 |
| 3 | EP | Entry points and stand-ins: the two backends, the failing backend, the fake model, the app's wiring | TR-MIGRATION-005, TR-MIGRATION-006, TR-MIGRATION-007, TR-MIGRATION-008 |
| 4 | CR | Ability to fail, protected material, the owner's data | TR-MIGRATION-009, TR-MIGRATION-010, TR-MIGRATION-011 |
| 5 | SM | The smoke check on the owner's copy | TR-MIGRATION-012 |

### TR-MIGRATION-001 – Exact values
- Applies to: TC-WFM-200, TC-WFM-201, TC-WFM-202, TC-WFM-203, TC-WFM-204, TC-WFM-206, TC-WFM-207, TC-WFM-208, TC-SLY-042, TC-WFM-217, TC-WFM-209, TC-WFM-210, TC-WFM-211, TC-RUN-065, TC-RUN-061, TC-RUN-062, TC-RUN-063, TC-RUN-064, TC-WFM-212, TC-WFM-213, TC-WFM-214, TC-WFM-215, TC-RTB-040, TC-IF-203-18, TC-IF-203-19, TC-IF-203-20, TC-IF-203-21, TC-IF-203-22, TC-IF-302-15, TC-WFM-218, TC-WFM-219, TC-WFM-220
- Requirement: REQ-WFM-200
- Group: EX
- Kind: unit
- Text: The expected values of these checks shall be written as exact values (IDs, versions, texts, record lists, counts, report rows), with no tolerance and no check by "contains", except that a refusal's free text is checked by its fixed first words given in the test spec.
- Rationale: every outcome is an equality; a check by "contains" would let a report with an extra wrong row, or a move that adds a stray version, pass.
- Credibility aspect: reference accuracy
- Verified by: known answer
- Sign-off: skimmed as a group
- Status: Approved (Applies to extended by A-244, D-578; Approved before; the owner re-approves)

### TR-MIGRATION-002 – The review document comes from the extension
- Applies to: TC-WFM-201, TC-WFM-200, TC-WFM-206, TC-WFM-215
- Requirement: REQ-WFM-201
- Group: DA
- Kind: setup
- Text: The checks shall build the old `review` from `extensions/review/review_entry.review_workflow()` at test time and shall also assert the counts 17 steps (8 process, 9 data) and 16 connections, so that a changed extension fails the check instead of moving with it.
- Rationale: the real old row is the extension's document of 2026-10-28 (survey, D-562); a copied fixture could drift from what the owner's store holds; the fixed counts tie the check to the shape the requirements name.
- Credibility aspect: validity domain
- Verified by: known answer (the counts)
- Status: Approved

### TR-MIGRATION-003 – The six graphs are RUN's graphs
- Applies to: TC-WFM-209, TC-WFM-210, TC-RUN-065, TC-RUN-062, TC-RUN-064
- Requirement: REQ-WFM-216
- Group: DA
- Kind: setup
- Text: The import checks shall compare with the fixture graphs in `tests/fixtures/graphs` as converted with each skill's own budget, as RUN's equivalence runs converted them (`tools/eval.py store_skill_graph`, D-495), unchanged against commit `45260553` (A-242, D-574), and fail when a fixture differs from that commit.
- Rationale: the import must give exactly the graphs on which RUN decided the six skills (D-490, D-495), so no eval run is needed here; a fixture changed to match the import would hide a difference. Before A-242 the fixtures were converted with a fixed 300 s and differed from RUN's runs for research and verify_computable in `stop.max_seconds` (F-1).
- Credibility aspect: reference accuracy
- Verified by: inspection (git diff of the fixtures against `45260553`)
- Status: Approved

### TR-MIGRATION-004 – The fingerprint is computed by hand
- Applies to: TC-WFM-206, TC-WFM-207
- Requirement: REQ-WFM-212
- Group: DA
- Kind: setup
- Text: The expected fingerprint shall be a SHA-256 hex value written into the test, computed once outside the code under test from the canonical JSON (sorted keys, separators `,` and `:`) of the old rows of the check's store, with that JSON text written out beside it.
- Rationale: a fingerprint computed by the same function it checks would confirm any canonical form; the written-out JSON lets a reader recompute it.
- Credibility aspect: reference accuracy
- Verified by: known answer
- Status: Approved

### TR-MIGRATION-005 – Both backends, throw-away stores
- Applies to: TC-WFM-200, TC-WFM-205, TC-SLY-042, TC-WFM-218, TC-WFM-219
- Requirement: REQ-WFM-209
- Group: EP
- Kind: setup
- Text: These checks shall run once on a files store in a new temporary folder and once on a throw-away PostgreSQL 16 under podman (data on tmpfs), started by the check; the PostgreSQL run may skip only when podman, the image or psycopg 3 is missing, and Verify runs it with the venv `mia312`, where it must not skip. TC-WFM-218 and TC-WFM-219 run once, with the library store on a files store in a new temporary folder and the graph store on that throw-away PostgreSQL 16 (the installation with `"store": "database"`, A-243); they skip under the same conditions.
- Rationale: the move and the removal touch both backends (HR-001, HR-003); a skip on the host's Python 3.14 is expected, not on the venv (CLAUDE.md).
- Credibility aspect: validity domain
- Verified by: inspection (the Verify log names the PostgreSQL run)
- Status: Approved

### TR-MIGRATION-006 – The failing backend
- Applies to: TC-WFM-204, TC-WFM-207, TC-WFM-208, TC-WFM-213
- Requirement: REQ-WFM-207
- Source: TR-CORE-001, TR-CORE-002 (the failing backend counts writes and fails at a given one); TR-TRANSFER-004 (an interruption check fails on the write count first)
- Group: EP
- Kind: setup
- Text: Interruptions shall be made by `tests/helpers/core_stores.FailingBackend` (it counts appends, removals, cut backs and plain file writes), failing at a named operation number; each check shall first assert that the faulty run did at least one write and stopped at the named one, and records that break a rule shall be written below the save path through the backend itself.
- Rationale: an interruption check that writes nothing would pass with code that never writes. No extension was needed: `FailingBackend` already counts removals and file writes since TRANSFER. Exception (D-571): the archive of TC-WFM-207 (c) lies outside the store, so its failing write is made by an archive path below a plain file.
- Credibility aspect: fidelity of stand-ins
- Verified by: known answer (the write counts)
- Status: Approved

### TR-MIGRATION-007 – The fake model and counting tools
- Applies to: TC-RUN-065, TC-RUN-061, TC-RUN-062, TC-RUN-063, TC-RUN-064
- Requirement: REQ-RUN-064
- Source: TR-RUN-005 (the fake model server with the scripted replies of REQ-WFM-058)
- Group: EP
- Kind: setup
- Text: Runs shall use the fake model server with the scripted replies of REQ-WFM-058 and tools that count their calls; no check of this goal shall call a real model.
- Rationale: MIGRATION changes no model behaviour; the checks are about which graph runs and what the record says; "0 model calls" (REQ-RUN-064) needs a model that counts.
- Credibility aspect: fidelity of stand-ins
- Verified by: inspection (no check imports the Ollama client)
- Status: Approved

### TR-MIGRATION-008 – The app's wiring is the app's
- Applies to: TC-RUN-065
- Requirement: REQ-RUN-065
- Group: EP
- Kind: setup
- Text: The check shall obtain the graph store through the one function that `web_app.py` calls to give its Core the live graph backend, called with a throw-away files configuration, and an inspection shall show that `web_app.py` builds its Core's graph store only through that function.
- Rationale: `web_app.py` builds its Core at module level (line 635), so a check that wires its own Core would pass while the app still runs without a store.
- Credibility aspect: fidelity of stand-ins
- Verified by: inspection (the call in `web_app.py`)
- Status: Approved
- History: Applies to and Requirement renumbered from TC-RUN-060 and REQ-RUN-060 (D-582, A-246); Text unchanged

### TR-MIGRATION-009 – Each check can fail
- Applies to: TC-WFM-200, TC-WFM-201, TC-WFM-202, TC-WFM-203, TC-WFM-204, TC-WFM-205, TC-WFM-206, TC-WFM-207, TC-WFM-208, TC-SLY-042, TC-WFM-217, TC-WFM-209, TC-WFM-210, TC-WFM-211, TC-RUN-065, TC-RUN-061, TC-RUN-062, TC-RUN-063, TC-RUN-064, TC-WFM-212, TC-WFM-213, TC-WFM-214, TC-WFM-215, TC-WFM-216, TC-WFM-218, TC-WFM-219, TC-RTB-040, TC-IF-203-22, TC-IF-302-15, TC-WFM-220
- Requirement: HR-002
- Group: CR
- Kind: setup
- Text: In the task that turns a check green, a planted defect shall make it fail, logged in the implementation log: only the newest version moved; a note dropped; a derived document moved; one graph saved before the bad one is found; a version moved twice on a re-run; the trial writing to the live store; a fingerprint of other rows accepted; removal before the archive; a removed version left behind; a remove of `graphs`; an import that always adds a version; a changed import saved without the yes; chat imported; a Core without store in the app; no `graph_unused`; a store error raised; a run without its answer step started; a snapshot without graph items; a restore by pointer; a half restore; an old item not mapped; review seeded over an old row; a `workflows` write left in `sync_skills`; a moved graph saved into the library store instead of the graph store; a trial that copies only the library store; a removal that also removes from the graph store; a restore saved into the library store; review seeded into the library store (A-243); "not kept" compared with the first old version instead of the one before it; `migrate` records checked for version 1 only; the smallest instead of the greatest earlier moved version restored; the catch of store errors moved around the library's lookup (A-245).
- Rationale: a check that cannot fail proves nothing; the list names one defect per check, each the likeliest way the requirement is missed.
- Credibility aspect: discriminating power
- Verified by: inspection (the implementation log)
- Status: Approved

### TR-MIGRATION-010 – Protected checks stay unchanged
- Applies to: TC-IF-203-18, TC-IF-203-19, TC-IF-203-20, TC-IF-203-21, TC-IF-203-22, TC-IF-302-15, TC-WFM-212
- Requirement: REQ-WFM-222
- Group: CR
- Kind: setup
- Text: The IF-203 v2 and v3 rows, the IF-302 v15 rows and the G-V2.SNAPSHOT checks shall stay unchanged against `goal/v4` at `d3d449bb` and green after every task; the new suite rows come only through A-240 and A-241.
- Rationale: v4 and v16 only add; a changed old row would hide a changed answer for the library kinds.
- Credibility aspect: reference accuracy
- Verified by: inspection (git diff of the suites against `d3d449bb`)
- Status: Approved (Applies to extended by A-244, D-578; Approved before; the owner re-approves)

### TR-MIGRATION-011 – No check touches the owner's data
- Applies to: TC-WFM-200, TC-WFM-205, TC-WFM-207, TC-WFM-208, TC-SLY-042, TC-WFM-214, TC-RUN-065, TC-WFM-218, TC-WFM-219
- Requirement: HR-001
- Group: CR
- Kind: setup
- Text: Every check shall work in stores made in new temporary folders or throw-away databases, and shall fail when a configured path resolves inside the checkout's `data/` folder or a database URL other than the throw-away one is in the environment.
- Rationale: the real move and the removal are the owner's (D-560); a check run in the main checkout must never change his data.
- Credibility aspect: validity domain
- Verified by: known answer (a guard asserted in each check)
- Status: Approved

### TR-MIGRATION-012 – The smoke check on a copy
- Applies to: SMOKE-MIGRATION-001
- Requirement: REQ-WFM-209
- Group: SM
- Kind: setup
- Text: The smoke check shall run only on a copy of the owner's live data made just before it, by the owner, with the installed build, and shall compare the live data before and after itself (fingerprint of every record) and fail on any difference.
- Rationale: the trial must show on the real data that nothing real changes (FR-61) before the owner runs the real move.
- Credibility aspect: validity domain
- Verified by: known answer (the before and after fingerprints in its output)
- Status: Approved
