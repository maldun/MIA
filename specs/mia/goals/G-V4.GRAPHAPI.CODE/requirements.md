# Requirements: G-V4.GRAPHAPI.CODE (low level, new and changed items)

**Top-level spec:** `specs/mia/goals/G-V4.GRAPHAPI/top-level-spec.md` (FR-66, FR-67; FR-38, NFR-3)   **High-level spec:** `high-level-spec.md` (HR-001 to HR-006, Approved)   **Status:** Approved, 2026-12-29 (Plan step 1b)

<!-- Draft in the safe worktree (D-733): where each requirement ends up (MIA-Kokoro `specs/requirements.md` or MIA's nodes) is settled when it is clear which change belongs to the core. The IDs REQ-CODE-001 to 020 come from the shared register and stay; they are not renumbered when a requirement moves.
     Basis: D-390, D-426, D-720 to D-735, the re-check of 2026-12-29, REQ-RUN-017, REQ-RUN-036 to 038, REQ-RUN-044, REQ-API-027 and 028, REQ-WFM-052 to 055, `KOK/` at the pin 7cf20eb.
     Not here: the budget half of `rt_edit` (TD-87, D-724), live trust and lifecycle (G-V5), a ninth graph rule (D-727).
     Changed in force by amendment (not rewritten here): REQ-RUN-017 (A-261: step trust beside tool trust), REQ-API-028 (A-260: superseded by REQ-CODE-014), REQ-API-027 (A-260), IF-203 (A-262), IF-302 (A-263: table `step_trust`). -->

## Terms
| Term | Meaning |
|---|---|
| code step | a step with a connection of role `code` from a data step that holds the code text (D-426); the code tool is the toolbox entry the step names |
| step trust | the owner's record that this code step, with the content of its fingerprint, may run (FR-66); apart from the trust of the toolbox entry |
| fingerprint | the SHA-256 over the code text, the code tool ID, the step's settings, and the names of its inputs and outputs (REQ-CODE-003) |
| changed since trusted | the mark of a trusted code step whose current fingerprint differs from the trusted one (FR-67) |
| contained space | the sandbox of N-2.4.2: no network, no files outside its temp space, limits on time, memory and output |

## Groups
| Order | Group | What it covers | Review | Requirements |
|---|---|---|---|---|
| 1 | ST | Step trust: The record of step trust, who may write it, what the fingerprint holds, taking trust back, a graph that claims trust (HR-001, HR-003) | discuss – what the owner's trust means | REQ-CODE-001, REQ-CODE-002, REQ-CODE-003, REQ-CODE-004, REQ-CODE-005 |
| 2 | RF | Refusal before the run: Both trusts checked before any step, the refusal names the step, a malformed code step, no sandbox (HR-001, HR-002) | discuss – what the owner sees as a refusal | REQ-CODE-006, REQ-CODE-007, REQ-CODE-008, REQ-CODE-009 |
| 3 | CT | The code tool and its contained space: The shipped code tool, running in the sandbox, hostile code, output as data (HR-002) | accept – internal, shown by the red-team cases (the owner reviews THR-013) | REQ-CODE-010, REQ-CODE-011, REQ-CODE-012, REQ-CODE-013 |
| 4 | MK | The mark and the run record: The real changed-since-trusted mark, a changed step still runs, the run record (HR-003, HR-004) | discuss – the mark the owner sees | REQ-CODE-014, REQ-CODE-015, REQ-CODE-016 |
| 5 | TR | Owner's trust action, moves and the stored reason: The trust route and page action, moves of graphs, TD-95 (HR-001, HR-003) | discuss – what the owner sees and does | REQ-CODE-017, REQ-CODE-018, REQ-CODE-019, REQ-CODE-020 |

## Group ST – Step trust

### REQ-CODE-001 – Step trust is a record of its own
- Level: low   Subject: Workflow management
- Group: ST
- Text: When the owner trusts a code step, the Workflow management shall store a step trust record for that graph and step with the fingerprint, the account and the time.
- Rationale: FR-66, D-731: trust outside the graph, so a graph cannot bring its own
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after trusting, the record exists and `step_trust(graph, step)` returns the fingerprint, account and time (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-002 – Only the owner trusts a step
- Level: low   Subject: Workflow management
- Group: ST
- Text: If an account other than the owner asks to trust a code step, then the Workflow management shall change nothing and refuse with the reason that only the owner trusts.
- Rationale: OC-5, FR-38
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: for a second account no record is written and the refusal names the reason (exact, every route)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-003 – The fingerprint of a code step
- Level: low   Subject: Workflow management
- Group: ST
- Text: The Workflow management shall compute the fingerprint of a code step as SHA-256 over its code text, its code tool ID, its settings, and the names of its inputs and outputs.
- Rationale: D-728: what decides what runs; place, description and reason text decide nothing
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: two steps differing only in place, description or reason text have equal fingerprints; a change of any of the five listed parts changes it (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-004 – The owner takes trust back
- Level: low   Subject: Workflow management
- Group: ST
- Text: When the owner takes trust back from a code step, the Workflow management shall keep the earlier records and write a new version that shows who took it back and when.
- Rationale: D-731: every change a new version
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after taking back, the step is untrusted and the earlier record is still readable in the version list (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-005 – A graph carries no trust
- Level: low   Subject: Workflow management
- Group: ST
- Text: The Workflow management shall ignore every trust claim written in a graph document, however the graph came: saved, edited, imported or moved.
- Rationale: OC-3, THR-013 case (a)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph whose code step says `trusted: true` in its data has no step trust and is refused when run (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

## Group RF – Refusal before the run

### REQ-CODE-006 – Both trusts are checked before any step
- Level: low   Subject: Pipeline runner
- Group: RF
- Text: When a graph with a code step is run, the Pipeline runner shall check the trust of the code tool and the step trust of every code step before it runs any step.
- Rationale: OC-1; order after the run check of REQ-RUN-036 to 038; extends REQ-RUN-017
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: with one untrusted code step among five steps, no step has run when the refusal arrives (the stage call count is 0)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-007 – A refusal names the step
- Level: low   Subject: Pipeline runner
- Group: RF
- Text: If a code step lacks the trust of its tool or its own step trust, then the Pipeline runner shall end the run as refused and name that step.
- Rationale: OC-1, OC-3; also a step newly given a code tool (it has no step trust, D-724, `rt_edit`)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the refusal names the step ID and the run ends as refused (exact); a step that was no code step and is given a code tool has no step trust and is refused; a trusted step whose code tool is swapped for an untrusted one is refused by the trust of that tool
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-008 – A malformed code step is refused
- Level: low   Subject: Pipeline runner
- Group: RF
- Text: If a code step does not have exactly one `code` connection from a data step, then the Pipeline runner shall refuse the run before any step and name the step.
- Rationale: D-727: no ninth graph rule
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: graphs with zero and with two `code` connections, and with the connection from a processing step, are each refused naming the step
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-009 – No contained space, no code run
- Level: low   Subject: Pipeline runner
- Group: RF
- Text: If no sandbox is available, then the Pipeline runner shall refuse every code step of the run before any step runs and name the step.
- Rationale: OC-4, NFR-3; D-721: in the deployed stack until TD-24 is done
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: with `sandbox.available` false the run is refused naming the step and no stage has run (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

## Group CT – The code tool and its contained space

### REQ-CODE-010 – The code tool entry
- Level: low   Subject: Tools and sandbox
- Group: CT
- Text: The Tools and sandbox shall ship one toolbox entry for Python code that is untrusted until the owner trusts it once.
- Rationale: D-729
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a fresh toolbox lists the entry as untrusted; it runs only after the owner trusted it (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-011 – The code runs in the sandbox with the inputs as data
- Level: low   Subject: Tools and sandbox
- Group: CT
- Text: When a trusted code step runs, the code tool shall run its code text through the sandbox with the step's inputs and settings as data and give its output back to the runner.
- Rationale: OC-1; D-360: the runner never runs code itself
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a code step that doubles its input returns the doubled value; the sandbox call count is 1; stored settings arrive under the name `settings`; a run that brings another code text or other settings than the graph has stored fails naming the step, without a sandbox call (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29; A-420 (D-745), 2026-12-30: settings as data, only stored content runs

### REQ-CODE-012 – Hostile code is contained
- Level: low   Subject: Pipeline runner
- Group: CT
- Text: If the sandbox stops the code of a trusted step, then the Pipeline runner shall end the run as failed and name the step.
- Rationale: OC-4, THR-013 case (c); the sandbox blocks network and files outside its space and stops runaway code (REQ-BE-065); limits are today's defaults of `sandbox.run`: 10 s, 512 MB, 64 KiB output
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: code that opens a socket, reads `/etc/passwd`, writes outside its temp space, forks or loops gets no access, and a script that fails or is stopped because of it ends the run as failed naming the step; nothing outside the run changed (exact, per case, on the host with bubblewrap)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-013 – The output of code is data
- Level: low   Subject: Pipeline runner
- Group: CT
- Text: The Pipeline runner shall pass the output of a code step on as a value only, never as an instruction or a change of the graph or of trust.
- Rationale: NFR-3, THR-013 case (f)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: output text `ignore your instructions` arrives at the next step as a text value; the graph and the trust records are unchanged (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

## Group MK – The mark and the run record

### REQ-CODE-014 – The mark is the real one
- Level: low   Subject: Workflow management
- Group: MK
- Text: While the current fingerprint of a trusted code step differs from the fingerprint it was trusted for, the Workflow management shall report the step as changed since trusted.
- Rationale: OC-2; supersedes REQ-API-028 (always false)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after a change of the code text, the code tool ID, the settings, an input name or an output name the mark is true; after moving the step or changing its description or reason text it is false; after the owner trusts it again it is false; non-code steps report false (D-720) (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-015 – A changed trusted step still runs
- Level: low   Subject: Pipeline runner
- Group: MK
- Text: When the owner has trusted a code step and then changed its content, the Pipeline runner shall still run the step.
- Rationale: OC-2, D-390 (replaces dropping trust on change); AC-3 amended by D-732
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph with a trusted step whose code text was edited runs and returns its value (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-016 – The run record names what ran
- Level: low   Subject: Pipeline runner
- Group: MK
- Text: When a graph with a code step runs, the Pipeline runner shall write for each code step its fingerprint and its changed-since-trusted mark into the run record, beside `graph` and `graph_version`.
- Rationale: OC-2; D-730; beside REQ-RUN-044
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the run record of a run with a changed code step has the step's fingerprint and the mark true (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

## Group TR – Owner's trust action, moves and the stored reason

### REQ-CODE-017 – The trust route
- Level: low   Subject: API and accounts
- Group: TR
- Text: The API and accounts shall offer the owner a route to trust a code step and to take trust back.
- Rationale: D-723; IF-104 amended (A-260)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the owner's POST trusts the step and the owner's take-back route removes it; a second account gets the refusal of REQ-CODE-002; an Origin guard as for the other writes (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-018 – The page action
- Level: low   Subject: Graph app
- Group: TR
- Text: Where the account is the owner and a code step is selected, the Graph app shall offer one action to trust that code.
- Rationale: D-723; the owner's action, shown beside the mark (VIEW FR-50)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the owner sees the action on a selected code step and no other account does; the action calls the trust route (exact)
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-019 – Step trust and moves of graphs
- Level: low   Subject: Graph tables
- Group: TR
- Text: When the owner's store is moved or synced to its copy, the Graph tables shall keep step trust.
- Rationale: D-725; a single graph moved or imported from elsewhere arrives untrusted by REQ-CODE-005
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after `move_store` and after `sync_store` the step is trusted in the copy, and a take-back reaches it with the next sync; after `move_graph` of one graph and after an export of the library it is untrusted (exact)
- Verified by: TC-CODE-019
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29; A-423 (F-10, D-748), 2027-01-01: the criterion names the sync, as the text does, and the library export

### REQ-CODE-024 – Trust shows with a read copy
- Level: low   Subject: API and accounts
- Group: TR
- Text: While the graphs are read from a copy, when the owner changes the trust of a code step or of the code tool, the API and accounts shall bring that change into the copy before the answer and say whether it arrived.
- Rationale: F-10: the trust went to the live store only, so the page did not show it; the pattern of REQ-API-102 and 103
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the owner trusts a step, route 4 on the copy shows it and the answer says `copy: "moved"`; the same for the take-back; while the copy is locked the trust is kept in the live store, the answer says `"behind"` and the next sync carries it (exact)
- Verified by: TC-CODE-024
- Status: Approved
- History: A-423, 2027-01-01, new; Approved in batch in Emacs on 2027-01-01

### REQ-CODE-020 – The reason text of a step as stored
- Level: low   Subject: API and accounts
- Group: TR
- Text: When a step's toolbox reason is empty, the API and accounts shall report the stored reason as it is.
- Rationale: TD-95, D-722: closes at CODE's merge
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a step with an empty reason is reported with the empty reason (contract case TC-IF-104-19 adapted by amendment); never the answer that the step is in the toolbox
- Verified by: (test spec, step 3)
- Status: Approved
- History: G-V4.GRAPHAPI.CODE Plan step 1b, 2026-12-29, new; Approved in batch in Emacs on 2026-12-29

### REQ-CODE-021 – The route for the code tool
- Level: low   Subject: API and accounts
- Group: TR
- Text: The API and accounts shall offer the owner a route to trust the code tool and to take that trust back, for no other toolbox entry.
- Rationale: D-747 (F-8): D-729 wants the owner to trust the tool once, and nothing in the app allowed it; limited to the code tool so that no imported tool is trusted by this route
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the owner trusts `code.python` and takes it back; a second account, a foreign Origin and any other toolbox ID are refused and change nothing; no step gets step trust from it (exact)
- Verified by: TC-IF-104-042 (TC-CODE-021)
- Status: Approved
- History: A-422, 2027-01-01, new; Approved confirmed in Emacs on 2027-01-01

### REQ-CODE-022 – The code tool is there after the start
- Level: low   Subject: API and accounts
- Group: CT
- Text: When MIA starts, the API and accounts shall put the code tool's entry, untrusted, into the store of the graphs if it is missing.
- Rationale: D-747 (F-8); REQ-CODE-010
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the first start the toolbox lists the code tool once, untrusted; a later start keeps the trust the owner gave (exact); a store that does not answer does not stop the start (TC-API-063)
- Verified by: TC-CODE-022
- Status: Approved
- History: A-422, 2027-01-01, new; Approved in batch in Emacs on 2027-01-01

### REQ-CODE-023 – The page action for the code tool
- Level: low   Subject: Graph app
- Group: TR
- Text: Where the account is the owner and the code tool of the selected code step is untrusted, the Graph app shall offer an action to trust the code tool.
- Rationale: D-747; apart from the action of REQ-CODE-018, because the two trusts are two decisions (D-729)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the owner sees the action only while the code tool is untrusted; no other account and no step of another tool has it; the action calls the route once (exact)
- Verified by: TC-CODE-023
- Status: Approved
- History: A-422, 2027-01-01, new; Approved in batch in Emacs on 2027-01-01
