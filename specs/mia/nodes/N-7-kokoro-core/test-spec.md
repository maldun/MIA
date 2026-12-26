# Test specification: MIA-kokoro core (N-7), from goal G-V4.KOKORO

**Requirements:** `requirements.md` (REQ-KOK-001 to 053, Draft Plan step 1b), under the high-level spec `specs/mia/goals/G-V4.KOKORO/high-level-spec.md` (HR-001 to HR-020, Approved 2026-12-13); the checks below name the requirements they verify and, through them, the interfaces IF-406 to IF-411   **Status:** Approved first part: the contract checks of the core's boundary (Plan step 4, A-321)   **Date:** 2026-12-13

The checks of the interfaces come first because the parent decides interfaces, mocks and contract suites before any child starts (decomposition). The scenarios and test cases of the behaviour checks (OC-1 comparison, the hello agent, the import scan, the quality gate) are the checks TC-KOK-001 to 019 (step 3b), written after the contract checks; they are red until the task of SEAMS or FOLDER that builds what they check (TR-KOKORO-015).

Where they live: the suites are `tests/acceptance/contract/test_if_406_…` to `test_if_411_…` (staged in `specs/mia/amendments/A-321/`, installed by the owner); each runs on its mock (stage 1) and on the real provider (stage 2, skipped with a stated reason until SEAMS builds it). Their test requirements are TR-KOKORO-001 to 007 (`specs/mia/test-requirements.md`).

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
| TC-KOK-001 | REQ-KOK-005 | unit | 1 | the variables of the modules the core loads (`storage`, `agent_registry`, `common_operations`, `pipeline_model`, `core_tables`) copied as a snapshot; two set-up calls in one process, with different agents' parts | the snapshot after both calls equals the snapshot before the first | exact |
| TC-KOK-002 | REQ-KOK-009 | integration | 1 | one throw-away files store; services for agents anna and ben built on it; anna saves graph `g` (version 1); ben reads `g` | ben reads version 1 with the document anna saved, and ben's listener is told of it | exact |
| TC-KOK-003 | REQ-KOK-029 | integration | 1 | the graph web part built with an access check that denies every account, and an empty store; requests of three accounts, a read and a write each; an import scan of the part | every request is denied; the store holds no account, password or session record; the part imports no accounts module | exact |
| TC-KOK-004 | REQ-KOK-031, REQ-KOK-032 | integration | 1 | the golden store with `cp2.multi` version 4; `same_change_both_ways.py` of the prototype as the start; one change list as a route request (IF-104 v3 test client) and as a core call; then a stale `expected_version`; then a graph with an edge between two data steps | the same new version number and the same record of changes; the same refusal code and fields (`conflict` with `current`, `rules_broken` with the same rule) | exact |
| TC-KOK-005 | REQ-KOK-033 | integration | 1 | a snapshot that names a stored graph; the import of `graph_api_v2` and Flask blocked; `restore_snapshot` on the core alone | the graph is back as a new version; the number of blocked imports is 0 | exact |
| TC-KOK-006 | REQ-KOK-035, REQ-KOK-036 | static analysis | 0 | the package `mia_kokoro`; the scan of the prototype extended to names loaded by string; a scan of the static imports, the imports inside functions and the names given to `import_module` and `__import__` | 0 modules of MIA's agent or web part; 0 modules importing Flask outside the graph web part | exact |
| TC-KOK-007 | REQ-KOK-034 | integration | 1 | a fresh interpreter; `socket.socket` replaced by a function that fails; a scripted model; `import mia_kokoro`, the set-up, one workflow run | the run gives its scripted result; no socket was opened | exact |
| TC-KOK-008 | REQ-KOK-037, REQ-KOK-038 | integration | 1 | the hello agent on the core alone; the list of MIA words in the core (finding 6: names, authors, fallback texts); the hello agent's run (store, workflow, graph change, context build and read, evaluation); each default changed by a setting | 0 occurrences of the listed words in its output, records and log; a changed setting is the value used | exact (the list is that of finding 6) |
| TC-KOK-009 | REQ-KOK-039 | integration | 1 | the core's test suite; an import path without MIA's agent and web modules; the suite run once with and once without those modules on the path | the same number of tests run and pass | exact (equal counts) |
| TC-KOK-010 | REQ-KOK-040 | acceptance | 2 | a read-only copy of the golden store and one of MIA's living store (never the live one); records read on `goal/v4` before the separation, saved as the reference; every record of both copies read through the core | each record equals the reference record; the store files are byte-equal after the read | exact, record by record |
| TC-KOK-011 | REQ-KOK-041, REQ-KOK-044 | acceptance | 2 | the corpus of recorded runs with stored texts, and one recorded without; each run replayed | every replayable run gives its recorded result; the run without texts is named not replayable | exact |
| TC-KOK-012 | REQ-KOK-042, REQ-KOK-045 | integration | 1 | the hello agent with an untrusted and a trusted transform; each transform run; then with `trusted_code: False` (IF-406 v2); a script the agent did not write run in the core's sandbox, once reaching for the internet and this machine, once never ending | the trusted transform runs and the untrusted one is refused (`untrusted`); with trusted code off the trusted one is refused (`trusted_code_off`); the script reaches no address and is stopped at its time budget (skipped where no sandbox exists) | exact |
| TC-KOK-013 | REQ-KOK-043, REQ-KOK-049 | integration | 1 | the developer description; the examples cut out of it by a script; every example run as written; a search for the statement on trusted transforms | each example gives the output the description states; the statement is in the chapter on trust | exact |
| TC-KOK-014 | REQ-KOK-048 | validation | 4 | a developer who has not seen the core's code; the description; the scripted model; the developer builds an agent that runs workflows, changes graphs, builds a context, evaluates and opens the store | the agent runs the six steps beside MIA on one store | demonstration (once, in Verify; a person) |
| TC-KOK-015 | REQ-KOK-046, REQ-KOK-047 | static analysis | 1 | the one check command of DEP-5 over `mia_kokoro`; the configuration files as installed by the amendment; the check command; a diff of the configuration files against the amendment; a search for per-line exceptions; a search for code run from a text | 0 findings; 0 differences; 0 exceptions | exact |
| TC-KOK-016 | REQ-KOK-050, REQ-KOK-051 | integration | 1 | MIA's dependency file and the decision records of the repository; the stage check; then a changed version without a decision record | the file names one tag or commit equal to the version the core reports; the unrecorded change is reported | exact |
| TC-KOK-017 | HR-015 | acceptance | 2 | the corpus of MIA scenarios on a scripted model (TR-KOKORO-008), run on `goal/v4` at the cut and after each stage; every scenario run; its model requests and results compared with the run before the separation | 0 differences in the model requests and the results; every replayable recorded run gives its recorded result | exact |
| TC-KOK-018 | HR-016 | acceptance | 2 | the hello agent and MIA on one store; the scripted model; the hello agent's six steps, with MIA's services running on the same store | the six steps give their results; MIA's records are untouched | exact |
| TC-KOK-019 | HR-020 | validation | 4 | a core module rebuilt from the specification by a fresh agent without the code; MIA's accepted cases; the accepted cases run on the rebuilt module | every accepted case keeps its result | exact (once per rebuilt module, in Verify) |
| TC-KOK-021 | HR-015 | acceptance | 2 | the core's model client around the `ollama` library; a stand-in model server on 127.0.0.1; nine calls and one streamed answer; the requests and results recorded with the client of the commit before the separation (A-396) | every request body, answer and token count equals the record | exact |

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
| REQ-KOK-035 | a module loaded by a string, not an import | TC-KOK-006 | found |
| REQ-KOK-005 | a second build after a failed first one | TC-KOK-001 | the snapshot still equals |
| REQ-KOK-040 | a record of a table the agent does not register | TC-KOK-010 | read unchanged, not dropped |
| REQ-KOK-041 | a run recorded without stored texts | TC-KOK-011 | named not replayable |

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

### TC-KOK-001 – The set-up changes no other module's state
- Verifies: REQ-KOK-005
- Given: the module variables of the core's loaded modules, copied before anything is built
- When: an agent builds the core twice in one process, once with the parts "ping" and once with "pong"
- Then: every copied variable has its first value again, and neither agent sees the other's function

### TC-KOK-002 – Two agents share the core's records
- Verifies: REQ-KOK-009
- Given: one files store and two sets of services, anna's and ben's, each with a listener on the store
- When: anna saves the workflow `g` as version 1 and ben reads `g`
- Then: ben gets version 1 with the same document and author, and ben's listener has heard one notice for `g`

### TC-KOK-003 – The graph web part keeps no accounts
- Verifies: REQ-KOK-029
- Given: the graph web part on a store with no accounts, and an agent check that denies every request
- When: three different accounts send a read and a write each
- Then: all six are refused, the store still holds no account or session record, and the part's code imports no module that handles accounts

### TC-KOK-004 – The same change gives the same result as a route and as a core call
- Verifies: REQ-KOK-031, REQ-KOK-032
- Given: the golden store (twice, a copy for each way) with `cp2.multi` at version 4
- When: the same change is sent as a route request and as a core call, then each way is given a stale version and a graph that breaks a rule
- Then: both ways give the same version, the same record of changes and the same refusals, with the same codes and fields

### TC-KOK-005 – The library restores a graph without the web module
- Verifies: REQ-KOK-033
- Given: a snapshot that names a stored graph, and an import hook that fails on any web module
- When: the snapshot is restored on the core alone
- Then: the graph is a new version with the snapshot's content, and the hook has seen no import

### TC-KOK-006 – The import scan finds no agent, web module or Flask
- Verifies: REQ-KOK-035, REQ-KOK-036
- Given: the package `mia_kokoro` and the list of MIA's agent and web modules
- When: the scan reads every import, also inside function bodies and in strings given to `import_module`
- Then: it finds no such module, and Flask only in the graph web part

### TC-KOK-007 – The core runs as one package in the same process
- Verifies: REQ-KOK-034
- Given: a fresh interpreter in which opening a socket fails the test
- When: an agent imports `mia_kokoro`, builds the services and runs a workflow with a scripted model
- Then: the workflow gives its result and no socket was opened

### TC-KOK-008 – MIA's defaults are replaceable and a second agent sees none of them
- Verifies: REQ-KOK-037, REQ-KOK-038
- Given: the hello agent and the list of the core's defaults that name MIA
- When: the agent runs its six steps, then each default is replaced by a setting and used once
- Then: none of MIA's words appears in what the agent produced, and each replaced value is the one used

### TC-KOK-009 – The core's own tests run without MIA
- Verifies: REQ-KOK-039
- Given: the core's own tests and an import path that holds none of MIA's agent or web modules
- When: the suite runs with MIA's modules on the path and again without them
- Then: the two runs show the same number of tests run and passed

### TC-KOK-010 – Records written before the separation are read unchanged
- Verifies: REQ-KOK-040
- Given: a copy of MIA's store and the reference reading of each record made before the separation
- When: the core reads every record
- Then: each record equals its reference, every version read holds what its file holds (document included), and nothing in the store files changed

### TC-KOK-011 – A recorded run replays to its recorded result
- Verifies: REQ-KOK-041, REQ-KOK-044
- Given: the corpus of recorded runs, one of them recorded without stored texts
- When: every run is replayed on the core
- Then: the replayable runs give their recorded results and the other is named not replayable

### TC-KOK-012 – The trust rules hold for every agent, and trusted code can be switched off
- Verifies: REQ-KOK-042, REQ-KOK-045
- Given: the hello agent with one untrusted and one trusted transform, and the core's sandbox
- When: both transforms run, then the agent switches trusted code off and runs them again; a script the agent did not write runs in the sandbox, once reaching for the internet and this machine, once never ending
- Then: the trusted one runs and the untrusted one is refused in the first run, both are refused in the second, and the script reaches no address and is stopped at its time budget (today's rules, owner 2026-12-19: an untrusted transform does not run; the internet rule and the budgets hold for code in the sandbox)

### TC-KOK-013 – The description states the trust property and its examples run
- Verifies: REQ-KOK-043, REQ-KOK-049
- Given: the developer description of the core
- When: every example is run as written and the chapter on trust is read for the statement
- Then: each example gives the stated output and the statement that a trusted transform runs with the agent's own rights is there

### TC-KOK-014 – A developer builds the hello agent from the description alone
- Verifies: REQ-KOK-048
- Given: a developer who has only the developer description and a scripted model
- When: the developer builds an agent from the description
- Then: the agent runs workflows, changes a graph, builds and reads a context graph, evaluates and opens the store, beside MIA on one store

### TC-KOK-015 – The quality gate is clean and its configuration is unchanged
- Verifies: REQ-KOK-046, REQ-KOK-047
- Given: the package and the configuration files as the owner installed them
- When: the quality tools run over the package and the configuration is compared with the amendment
- Then: there are no findings, no raised limit and no per-line exception, code is run from a text only in the sandbox runner and in the trusted transform of `toolbox.py`, and the configuration equals the amendment

### TC-KOK-016 – MIA names one version and moves only on purpose
- Verifies: REQ-KOK-050, REQ-KOK-051
- Given: MIA's dependency file that names one tag and the core that reports its version
- When: the stage check runs; then the named version is changed without a decision record
- Then: the named version equals the reported one, and the unrecorded change is reported

### TC-KOK-017 – MIA gives the same results as before (OC-1)
- Verifies: HR-015
- Given: the corpus of MIA scenarios (each skill, a workflow run, a graph change, a context build, an evaluation run) with scripted model replies and their recorded requests and results from before the separation
- When: the corpus runs on MIA on the separated core
- Then: every model request and every result equals the recorded one

### TC-KOK-018 – A second agent runs on the core alone beside MIA (OC-2)
- Verifies: HR-016
- Given: the hello agent and MIA's services on one store
- When: the hello agent runs workflows, changes a graph, builds and reads a context, evaluates and opens the store
- Then: each step gives its result, and MIA's records are the same as before

### TC-KOK-019 – A rebuilt core keeps the accepted results (STAB-006)
- Verifies: HR-020
- Given: a core module that a fresh agent rebuilt from the specification, and MIA's accepted cases
- When: the accepted cases run on the rebuilt module
- Then: each case gives its accepted result

### TC-KOK-020 – A second agent works with the core's own files
- Verifies: REQ-KOK-052, REQ-KOK-053
- Given: the installed core, a scripted model, and an agent in an empty folder with one skill and one pipeline of its own
- When: the agent builds, confirms and reads a context graph, extracts with `extract.rules` and verifies with `verify.single`
- Then: each step gives its expected result, the agent's own entries and every default entry are offered, and MIA holds none of the moved files

### TC-KOK-021 – The model client sends what it sent before the separation
- Verifies: HR-015
- Given: the core's model client, a stand-in model server, and the requests recorded with the client of the commit before the separation
- When: the calls run against the stand-in server
- Then: every request body, answer and token count equals the record
