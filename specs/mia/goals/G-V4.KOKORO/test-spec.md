# Test specification: G-V4.KOKORO

**Requirements:** `requirements.md` (REQ-KOK-001 to 051, Draft, Plan step 1b), under the high-level spec `high-level-spec.md` (HR-001 to HR-020, Approved 2026-12-13); the checks below name the requirements they verify and, through them, the interfaces IF-406 to IF-411   **Status:** Draft, first part: the contract checks of the core's boundary (Plan step 4, A-321)   **Date:** 2026-12-13

The checks of the interfaces come first because the parent decides interfaces, mocks and contract suites before any child starts (decomposition). The scenarios and test cases of the behaviour checks (OC-1 comparison, the hello agent, the import scan, the quality gate) are added in step 3b: 24 of the 51 requirements say "to be named in step 3" as their check until then.

Where they live: the suites are `tests/acceptance/contract/test_if_406_…` to `test_if_411_…` (staged in `specs/mia/amendments/A-321/`, installed by the owner); each runs on its mock (stage 1) and on the real provider (stage 2, skipped with a stated reason until SEAMS builds it). Their test requirements are TR-KOKORO-001 to 007 (`test-requirements.md`).

## Test cases
| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-IF-406-01 | REQ-KOK-001 | contract | 1 | a scripted model that says "hello" and an agent with one table "notes" | the skill answers "hello"; the put gives version 1 | the answer is the model's whole text; version 1 exactly |
| TC-IF-406-02 | REQ-KOK-002 | contract | 1 | two settings the contract refuses: store database without an address, store tape | each call is a ValueError; nothing is opened | exact |
| TC-IF-406-03 | REQ-KOK-003 | contract | 1 | two builds with different agents' parts, "ping" and "pong" | build one sees only "ping", build two only "pong" | exact |
| TC-IF-406-04 | REQ-KOK-004 | contract | 1 | a table set that defines "graphs" | a ValueError whose text names "tables of another set" | exact |
| TC-IF-407-01 | REQ-KOK-006 | contract | 1 | a table "notes" with a validator that wants a field "text", and a function "echo" | version 1 for the first, `invalid` for the second; the registry lists "echo" | exact |
| TC-IF-407-02 | REQ-KOK-007 | contract | 1 | a set with the core table "graphs"; two sets that both define "notes" | a ValueError each | exact |
| TC-IF-407-03 | REQ-KOK-008, REQ-KOK-010, REQ-KOK-014 | contract | 1 | two agents with a table "memory", one record id "m1" for both, and the second agent listening | each reads its own document; the second agent is told of its own write only | exact |
| TC-IF-407-04 | REQ-KOK-011, REQ-KOK-012 | contract | 1 | two parts named "x" with different functions; MIA's set with the empty name space; another agent's set | the first part stays; MIA's record is stored under the plain table name, the other agent's under a prefixed name | exact |
| TC-IF-408-01 | REQ-KOK-016 | contract | 1 | an empty context graph and a three-line document | three proposals wait (version 2), none is read; after the confirmation exactly that one is read | exact |
| TC-IF-408-02 | REQ-KOK-017 | contract | 1 | a context graph and a workflow graph | 422, 404, 404, 422 and no run | exact |
| TC-IF-408-03 | REQ-KOK-018 | contract | 1 | three confirmed items of 3, 1 and 3 tokens and a budget | best word overlap first, 7 tokens in all; with budget 2 nothing, 0 tokens | exact |
| TC-IF-408-04 | REQ-KOK-019 | contract | 1 | no such graph; a service without a builder | a ValueError; the run is failed with no_builder and the graph keeps version 1 | exact |
| TC-IF-409-01 | REQ-KOK-020 | contract | 1 | a scripted reply "hello" | the text "hello"; token counts in and out; the named model is the model of the call | exact |
| TC-IF-409-02 | REQ-KOK-021, REQ-KOK-024 | contract | 1 | a server that does not answer | the plain sentence of the user; the turn is free, nobody waits | exact |
| TC-IF-409-03 | REQ-KOK-022 | contract | 1 | one call holds the turn; a background call waits, then a chat call waits | the chat call is served first, then the background call | order exact; waits on queue state, not on time |
| TC-IF-409-04 | REQ-KOK-023, REQ-KOK-025 | contract | 1 | the profiles of the settings | None; a ValueError with the current profile unchanged; current is the full model | exact |
| TC-IF-410-01 | REQ-KOK-026 | contract | 1 | two accounts, one owner | owner write 200; second read 200; second write 403 not_owner | exact |
| TC-IF-410-02 | REQ-KOK-027, REQ-KOK-030 | contract | 1 | requests with no account; a check that raises | 401 not_logged_in twice; 500 check_failed, nothing changed | exact |
| TC-IF-410-03 | REQ-KOK-028 | contract | 1 | the second account is not an owner | its next write is 200 | exact |
| TC-IF-411-01 | REQ-KOK-010, REQ-KOK-013 | contract | 3 | two backends on one throw-away server, the second listening | the second hears it within 3 seconds | 3 s |
| TC-IF-411-02 | REQ-KOK-015 | contract | 3 | an empty store and a version 1 of one record | a conflict; exactly one version exists | exact |
| TC-IF-411-03 | REQ-KOK-008 | contract | 3 | two agents on one server, a table of one name and one record id | each reads its own; skipped until the name space is in the Storage layer | exact; skipped by design until SEAMS |

## Edge inputs
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-KOK-002 | a store setting that is neither files nor database; database without an address | TC-IF-406-02 | ValueError, nothing opened |
| REQ-KOK-004, REQ-KOK-007 | a table named like a core table; two sets with one table name | TC-IF-406-04, TC-IF-407-02 | refused |
| REQ-KOK-008, REQ-KOK-010, REQ-KOK-014 | one table name and one record id for two agents | TC-IF-407-03 | records apart, notices to the owner only |
| REQ-KOK-011, REQ-KOK-012 | MIA's empty name space | TC-IF-407-04 | the plain table name |
| REQ-KOK-018 | a budget below the first item's cost | TC-IF-408-03 | nothing read, 0 tokens |
| REQ-KOK-022 | the holder of the model turn calls again; a chat call arrives with background calls waiting | TC-IF-409-03 | chat first |
| REQ-KOK-027, REQ-KOK-030 | no account; a check that raises | TC-IF-410-02 | 401, 500 |
| REQ-KOK-015 | two writers of one version | TC-IF-411-02 | exactly one version |

## Statistical checks (M19)
None: the contract checks are deterministic. TC-IF-409-03 waits for the queue state, not for time (TR-KOKORO-006).

## Benchmarks and baselines
None for the interfaces; the bounds of IF-406 and IF-411 are set with the measures of the subgoals.

## Smoke tests (run in Phase 6, target environment)
None yet; the smoke of the separated MIA (OC-1 on the living MVP) is written with the subgoals.

## Validation criteria
Written with the requirements of step 1b (OC-2: a developer builds an agent from the description alone).

## Scenarios
<!-- one block per check, in plain language, approved before the check is built; the suites already exist as drafts (A-321), so a changed scenario changes the suite by amendment -->

### TC-IF-406-01 – Services from one call
- Verifies: REQ-KOK-001
- Given: a scripted model that says "hello" and an agent with one table "notes"
- When: the services are built with those settings and used: a skill is run, a record is put
- Then: the skill answers "hello"; the put gives version 1

### TC-IF-406-02 – A wrong store setting opens nothing
- Verifies: REQ-KOK-002
- Given: two settings the contract refuses: store database without an address, store tape
- When: the services are built
- Then: each call is a ValueError; nothing is opened

### TC-IF-406-03 – Two builds share nothing
- Verifies: REQ-KOK-003
- Given: two builds with different agents' parts, "ping" and "pong"
- When: both are built in one process
- Then: build one sees only "ping", build two only "pong"

### TC-IF-406-04 – A table of a core table's name is refused
- Verifies: REQ-KOK-004
- Given: a table set that defines "graphs"
- When: it is handed to the set-up
- Then: a ValueError whose text names "tables of another set"

### TC-IF-407-01 – An agent's table and function work
- Verifies: REQ-KOK-006
- Given: a table "notes" with a validator that wants a field "text", and a function "echo"
- When: a record with and one without the field is put; the registry is asked for its functions
- Then: version 1 for the first, `invalid` for the second; the registry lists "echo"

### TC-IF-407-02 – A table of another set is refused
- Verifies: REQ-KOK-007
- Given: a set with the core table "graphs"; two sets that both define "notes"
- When: each is viewed on a store
- Then: a ValueError each

### TC-IF-407-03 – Two agents on one store keep their records apart
- Verifies: REQ-KOK-008, REQ-KOK-010, REQ-KOK-014
- Given: two agents with a table "memory", one record id "m1" for both, and the second agent listening
- When: both write m1 with different documents
- Then: each reads its own document; the second agent is told of its own write only

### TC-IF-407-04 – The same agent twice is ignored; MIA keeps her names
- Verifies: REQ-KOK-011, REQ-KOK-012
- Given: two parts named "x" with different functions; MIA's set with the empty name space; another agent's set
- When: they are registered and write a record
- Then: the first part stays; MIA's record is stored under the plain table name, the other agent's under a prefixed name

### TC-IF-408-01 – Build, confirm, read
- Verifies: REQ-KOK-016
- Given: an empty context graph and a three-line document
- When: a build is started; then one proposed item is confirmed
- Then: three proposals wait (version 2), none is read; after the confirmation exactly that one is read

### TC-IF-408-02 – Refused documents and graphs start no run
- Verifies: REQ-KOK-017
- Given: a context graph and a workflow graph
- When: a build is started with a type the builder refuses, an unknown graph, a graph that is not a context graph, a model other than light or full
- Then: 422, 404, 404, 422 and no run

### TC-IF-408-03 – The budget and the order of read_context
- Verifies: REQ-KOK-018
- Given: three confirmed items of 3, 1 and 3 tokens and a budget
- When: the graph is read with a question, then with a budget of 2
- Then: best word overlap first, 7 tokens in all; with budget 2 nothing, 0 tokens

### TC-IF-408-04 – Unknown graph and missing builder fail plainly
- Verifies: REQ-KOK-019
- Given: no such graph; a service without a builder
- When: a read and a build are tried
- Then: a ValueError; the run is failed with no_builder and the graph keeps version 1

### TC-IF-409-01 – Chat and usage
- Verifies: REQ-KOK-020
- Given: a scripted reply "hello"
- When: chat and chat_with_usage are called, the second with a named model
- Then: the text "hello"; token counts in and out; the named model is the model of the call

### TC-IF-409-02 – An unreachable server is named, the next turn is served
- Verifies: REQ-KOK-021, REQ-KOK-024
- Given: a server that does not answer
- When: a call is made, then a turn is acquired and released
- Then: the plain sentence of the user; the turn is free, nobody waits

### TC-IF-409-03 – A chat call is served before background calls
- Verifies: REQ-KOK-022
- Given: one call holds the turn; a background call waits, then a chat call waits
- When: the holder releases
- Then: the chat call is served first, then the background call

### TC-IF-409-04 – Profiles: lookup, current, switch
- Verifies: REQ-KOK-023, REQ-KOK-025
- Given: the profiles of the settings
- When: an unknown one is looked up and switched to, then "full"
- Then: None; a ValueError with the current profile unchanged; current is the full model

### TC-IF-410-01 – An owner writes, another account only reads
- Verifies: REQ-KOK-026
- Given: two accounts, one owner
- When: each asks the guard to read and to write
- Then: owner write 200; second read 200; second write 403 not_owner

### TC-IF-410-02 – No account is not logged in
- Verifies: REQ-KOK-027, REQ-KOK-030
- Given: requests with no account; a check that raises
- When: the guard answers
- Then: 401 not_logged_in twice; 500 check_failed, nothing changed

### TC-IF-410-03 – A change of owner takes effect on the next request
- Verifies: REQ-KOK-028
- Given: the second account is not an owner
- When: the agent makes it an owner
- Then: its next write is 200

### TC-IF-411-01 – Two instances hear each other
- Verifies: REQ-KOK-010, REQ-KOK-013
- Given: two backends on one throw-away server, the second listening
- When: the first publishes a notice
- Then: the second hears it within 3 seconds

### TC-IF-411-02 – The second writer of one version is refused
- Verifies: REQ-KOK-015
- Given: an empty store and a version 1 of one record
- When: a second writer appends version 1 again
- Then: a conflict; exactly one version exists

### TC-IF-411-03 – Two agents' same-named tables apart on one server
- Verifies: REQ-KOK-008
- Given: two agents on one server, a table of one name and one record id
- When: both write
- Then: each reads its own; skipped until the name space is in the Storage layer
