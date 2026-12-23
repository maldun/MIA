# Test requirements: G-V4.KOKORO

**Test spec:** `test-spec.md`   **Status:** Approved (Plan step 4, A-321, 2026-12-13; written by the agent for the owner's review by group)

At the Plan gate TR-KOKORO-001 to 016 go into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script, as for the earlier goals.

**Catalog:** the repository has no test-requirement catalog (`test-requirements-catalog.md`), so no item is adopted.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values the contract checks expect, signed off as a group | TR-KOKORO-001 |
| 2 | DA | The mocks and the data the checks run on | TR-KOKORO-002, TR-KOKORO-007, TR-KOKORO-008, TR-KOKORO-009, TR-KOKORO-010 |
| 3 | EP | Entry points: mock side and real side of each suite, the reference database server, the turn-order wait, the hello agent, the quality gate, stage and red state | TR-KOKORO-003, TR-KOKORO-004, TR-KOKORO-006, TR-KOKORO-011, TR-KOKORO-013, TR-KOKORO-015, TR-KOKORO-016 |
| 4 | CR | Ability to fail of the interface and behaviour checks, the import scan | TR-KOKORO-005, TR-KOKORO-012, TR-KOKORO-014 |

### TR-KOKORO-001 – Exact values
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03, TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-018
- Group: EX
- Kind: unit
- Text: The expected values of the contract checks shall be exact: version numbers, counts, status codes, error codes, the plain sentence of an unreachable model server, and the names of the records, compared as whole values; the only tolerance is the 3 s wait of TC-IF-411-01.
- Rationale: every outcome is a number, a code, a word or an equality; a check that accepts a range cannot show that two agents kept their records apart.
- Credibility aspect: reference accuracy
- Verified by: known answer (the golden examples of IF-406 to IF-411)
- Status: Approved

### TR-KOKORO-002 – Fidelity of the mocks
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03
- Requirement: REQ-KOK-001
- Group: DA
- Kind: setup
- Text: Each mock of IF-406 to IF-410 shall do what its contract says and name in its header what it does not do (no real model, no files, no HTTP, no real validation rules); the replies of the scripted model come from a list, and the token counts are an estimate of characters divided by 4.
- Rationale: a mock that is looser than its contract proves nothing at stage 1; one that is stricter hides a defect of the real provider at stage 2. The same suite runs on both, so a difference shows at stage 2.
- Credibility aspect: stand-in fidelity
- Verified by: inspection (the mock against its contract) and the same suite on the real provider at stage 2
- Status: Approved

### TR-KOKORO-003 – Mock side and real side of each suite
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03
- Requirement: REQ-KOK-001
- Group: EP
- Kind: setup
- Text: Every check of IF-406 to IF-410 shall run twice, on its mock (stage 1, must pass) and on the real provider (stage 2); a real side that stays skipped after the provider is integrated shall count as a failure, and every skip shall name its reason.
- Rationale: the contract suites are the guard of the seams: SEAMS is not finished while a real side is skipped (the real-side reasons are removed when SEAMS builds the provider).
- Credibility aspect: validity domain
- Verified by: inspection (REAL_NOT_READY in `tests/helpers/contract.py`; the stage report of the goal)
- Status: Approved

### TR-KOKORO-004 – The reference database server of IF-411
- Applies to: TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-013
- Group: EP
- Kind: setup
- Text: The IF-411 checks shall run on a throw-away postgres:16 from the local image (data on tmpfs, a random local port, psycopg 3, the address in `MIA_TEST_DATABASE_URL`), shall never pull an image, and a skipped IF-411 check shall count as a failure at stage 3.
- Rationale: IF-411 is what the core relies on from the real server; a fake server would show nothing. The set-up is that of `tools/contract_postgres.sh`.
- Credibility aspect: reference accuracy
- Verified by: inspection (the set-up against this text) and the stage 3 run
- Status: Approved

### TR-KOKORO-005 – Ability to fail
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03, TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-008
- Group: CR
- Kind: setup
- Text: Each contract check shall fail on a planted defect of its mock (a mock that shares state between two builds, accepts a clashing table, lets a proposed item be read, serves a background call first, lets a non-owner write, or lets a second writer of one version through); the list of planted defects is kept with the checks and run with `tools/plant_defects.py` in Verify.
- Rationale: a check that cannot fail proves nothing (the same rule as for the earlier goals).
- Credibility aspect: validity domain
- Verified by: planted defect (the list, run in Verify)
- Status: Approved

### TR-KOKORO-006 – The turn-order check waits for queue state
- Applies to: TC-IF-409-03
- Requirement: REQ-KOK-022
- Group: EP
- Kind: setup
- Text: TC-IF-409-03 shall wait for the queue state (one background and one chat call waiting) and not for a fixed time, within at most 3 s, and shall pass 20 runs in a row.
- Rationale: a wait on time would make the check flaky; 20 runs is a guess to be settled by the first run (a statistical check of the stage ladder is not needed because the check is deterministic once the state is reached).
- Credibility aspect: repetitions and seeds
- Verified by: repetition (20 runs, Verify)
- Status: Approved

### TR-KOKORO-007 – No real model and no network in the interface checks
- Applies to: TC-IF-406-01, TC-IF-406-02, TC-IF-406-03, TC-IF-406-04, TC-IF-407-01, TC-IF-407-02, TC-IF-407-03, TC-IF-407-04, TC-IF-408-01, TC-IF-408-02, TC-IF-408-03, TC-IF-408-04, TC-IF-409-01, TC-IF-409-02, TC-IF-409-03, TC-IF-409-04, TC-IF-410-01, TC-IF-410-02, TC-IF-410-03, TC-IF-411-01, TC-IF-411-02, TC-IF-411-03
- Requirement: REQ-KOK-001
- Group: DA
- Kind: setup
- Text: The contract checks at stage 1 shall use no real model, no model server and no network; IF-411 shall use only the local throw-away server.
- Rationale: the checks must run anywhere, and a real model never decides a contract (D-882, D-884, D-885).
- Credibility aspect: measurement conditions
- Verified by: inspection (the imports and sockets of the checks)
- Status: Approved

### TR-KOKORO-008 – The corpus of MIA scenarios for the comparison
- Applies to: TC-KOK-017, TC-KOK-001
- Requirement: HR-015
- Group: DA
- Kind: setup
- Text: The scenarios of TC-KOK-017 shall run on a scripted model (the fake model server of the test suite, deterministic replies) with a fixed seed-free corpus of at least one scenario per skill and per route group (a guess until the corpus is counted from the recorded runs; settled in the first run of the corpus), and the reference (requests and results) shall be recorded on `goal/v4` at the cut, before the separation, and kept in the repository; a comparison compares the model requests (messages, schema, options) and the results, not timings.
- Rationale: identical means identical requests and results; only a scripted model is repeatable (research §9); a reference recorded after the change proves nothing.
- Credibility aspect: reference accuracy
- Verified by: inspection (the date and commit of the reference against the cut) and known answer
- Status: Approved

### TR-KOKORO-009 – The stores the read checks use
- Applies to: TC-KOK-010, TC-KOK-002, TC-KOK-005
- Requirement: REQ-KOK-040
- Group: DA
- Kind: setup
- Text: The checks on stored data shall use a read-only copy of the golden store (`cp2.multi` and the other fixture graphs) and a read-only copy of MIA's living store made for the purpose, never the live store, and shall compare record by record and, for the files store, byte by byte.
- Rationale: a read that changes the store is a defect the check must see; the live store must never be touched by a check.
- Credibility aspect: measurement conditions
- Verified by: inspection (the paths) and a planted write that the byte comparison finds
- Status: Approved

### TR-KOKORO-010 – The corpus of recorded runs
- Applies to: TC-KOK-011
- Requirement: HR-014
- Group: DA
- Kind: setup
- Text: The replay checks shall use runs recorded before the separation with their stored texts, at least one run recorded without stored texts, and the results recorded at that time; a run is not replaced by one recorded after the separation.
- Rationale: only runs with stored texts replay (research §9); a run recorded now would test the new code against itself.
- Credibility aspect: reference accuracy
- Verified by: inspection (the recording dates against the cut)
- Status: Approved

### TR-KOKORO-011 – The hello agent as the witness of the second agent
- Applies to: TC-KOK-008, TC-KOK-012, TC-KOK-018, TC-KOK-014, TC-KOK-007
- Requirement: HR-016
- Group: EP
- Kind: setup
- Text: The hello agent shall be the minimal agent of the prototype (`prototype/hello_agent.py`, six steps) on the scripted model; the fidelity statement shall say that it shows the core's calls and not a real model's behaviour, and the checks shall run it beside MIA on one store where the check says so.
- Rationale: a second agent is the proof that the core is not MIA; a real model decides no criterion here (D-978 (8)).
- Credibility aspect: stand-in fidelity
- Verified by: inspection (the statement against the agent's code)
- Status: Approved

### TR-KOKORO-012 – The import scan is complete and can fail
- Applies to: TC-KOK-006, TC-KOK-003
- Requirement: HR-004
- Group: CR
- Kind: setup
- Text: The import scan shall read static imports, imports inside function bodies and names given to `import_module` and `__import__`, and shall be shown to fail on one planted import of each kind (an MIA module, a web module, Flask outside the graph web part, a module named by a string).
- Rationale: a scan that cannot see a kind of import proves nothing about it (the prototype's scan missed the by-name defaults).
- Credibility aspect: validity domain
- Verified by: planted defect (four plants, run in Verify)
- Status: Approved

### TR-KOKORO-013 – The quality gate runs as configured
- Applies to: TC-KOK-015
- Requirement: HR-012
- Group: EP
- Kind: setup
- Text: The quality check command shall run the tools of DEP-5 at the pinned versions over the whole package with the configuration files as installed, shall report each tool's findings separately, and shall be shown to fail on one planted finding per tool.
- Rationale: a gate that cannot fail is not a gate; the limits are the skill's and are not ours to loosen (D-977).
- Credibility aspect: validity domain
- Verified by: planted defect (one per tool) and the installed amendment
- Status: Approved

### TR-KOKORO-014 – Ability to fail of the behaviour checks
- Applies to: TC-KOK-001, TC-KOK-002, TC-KOK-003, TC-KOK-004, TC-KOK-005, TC-KOK-006, TC-KOK-008, TC-KOK-009, TC-KOK-010, TC-KOK-011, TC-KOK-012, TC-KOK-013, TC-KOK-016, TC-KOK-017
- Requirement: HR-003
- Group: CR
- Kind: setup
- Text: Each of these checks shall fail on a planted defect: a build that changes a module variable, a core record kept per agent, an account record written by the graph web part, a route with a rule of its own, a web import in the library, a left-over word of MIA, a converted old record, a replay that differs, a transform that reaches the internet, an example of the description that is wrong, and a version changed without a record; the list is kept with the checks and run with `tools/plant_defects.py` in Verify.
- Rationale: a check that cannot fail proves nothing (the rule of every earlier goal).
- Credibility aspect: validity domain
- Verified by: planted defect (the list, run in Verify)
- Status: Approved

### TR-KOKORO-015 – Stage, red state and what builds the check
- Applies to: TC-KOK-001, TC-KOK-002, TC-KOK-003, TC-KOK-004, TC-KOK-005, TC-KOK-006, TC-KOK-007, TC-KOK-008, TC-KOK-009, TC-KOK-010, TC-KOK-011, TC-KOK-012, TC-KOK-013, TC-KOK-015, TC-KOK-016, TC-KOK-017, TC-KOK-018
- Requirement: HR-002
- Group: EP
- Kind: setup
- Text: These checks shall be written in Plan against a minimal stub of `mia_kokoro` and shall fail for the right reason (an assertion or the missing `mia_kokoro`, not a typing error); each shall name the task of SEAMS or FOLDER after which it must pass, and a check that stays red after that task is a finding.
- Rationale: the checks describe what the separation delivers; they turn green task by task, not at once.
- Credibility aspect: validity domain
- Verified by: inspection (the red run at the plan baseline)
- Status: Approved

### TR-KOKORO-016 – The rebuild run of a core module
- Applies to: TC-KOK-019
- Requirement: HR-020
- Group: EP
- Kind: setup
- Text: The rebuild run shall give a fresh agent the specification of one core module (its requirements, interfaces and accepted cases) and not its code or its tests of record, shall run the accepted cases on the rebuilt module, and shall be done once per module that a slice of FOLDER moves and again when a requirement of that module changes.
- Rationale: STAB-006 asks whether the specification is enough to rebuild; a rebuild by an agent that saw the code shows only that the code can be copied.
- Credibility aspect: reviewer independence
- Verified by: inspection (the brief of the fresh agent against this text)
- Status: Approved
