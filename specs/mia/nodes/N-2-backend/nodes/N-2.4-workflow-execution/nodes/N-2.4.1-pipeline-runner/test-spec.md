# Test specification: Pipeline runner (N-2.4.1)

**Requirements:** specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md   **Status:** Draft (Plan for node N-2.4.1, 2026-10-26)

Tests of this part alone against the mocks of its neighbours. Interfaces: IF-202 and IF-105 (provider), each tested by its contract suite against the mock and the real part. Behaviour that depends on the model is decided by eval suites on the pinned model (`eval-spec.md`); here the fake model server stands in for it. Existing tests (`tests/test_*.py`) are extended, not rewritten. Stages (M27): 1 = commit gate, under 2 minutes; 2 = up to 10 minutes; 3 = up to 30 minutes; 4 = eval runs and measurements.

## Test cases

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
| --- | --- | --- | --- | --- | --- | --- |
| TC-RUN-001 | REQ-RUN-001 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-23: a chat message alone starts no internet task | exact |
| TC-RUN-002 | REQ-RUN-002 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-23: /light! and /full! switch after confirmation; memory is freed on request | as stated |
| TC-RUN-003 | REQ-RUN-003 | Component | 1 | unit test with the fake model server and the mocks of the interfaces | AC-23: with the fake server down the user gets the plain message | exact |
| TC-RUN-004 | REQ-RUN-004 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-22: a learned choice is logged with the default and can be switched off and reversed | as stated |
| TC-RUN-005 | REQ-RUN-005 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-22: over the lookup suites 100 % of inputs are at most 4096 tokens at num_ctx 8192 | as stated |
| TC-RUN-006 | REQ-RUN-006 | Eval / measurement | 4 | the suite or measurement named in the criterion, on the pinned model (agent-app rules: dev split for feedback, holdout for the decision) | AC-22: on the lookup suites the maximum is below 15 | per the criterion; never decided on one run |
| TC-RUN-007 | REQ-RUN-007 | Eval / measurement | 4 | the suite or measurement named in the criterion, on the pinned model (agent-app rules: dev split for feedback, holdout for the decision) | AC-19: median over 20 runs is within 10 s, also while a review slice runs | per the criterion; never decided on one run |
| TC-RUN-008 | REQ-RUN-008 | Component | 1 | unit test with the fake model server and the mocks of the interfaces | AC-19: each of the four budgets ends a scripted run with a message naming it | as stated |
| TC-RUN-009 | REQ-RUN-009 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-19: with a review slice running a chat message gets its first text within 10 s | as stated |
| TC-RUN-010 | REQ-RUN-010 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-19: two simultaneous messages are answered one after the other | as stated |
| TC-RUN-011 | REQ-RUN-011 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-23: the contract suite test_if_103_model_server.py passes against the Workflow execution (stage 2) | as stated |
| TC-RUN-012 | REQ-RUN-012 | Inspection | 1 | the code and the log files of the repository | AC-1: with the mocks of the three interfaces a scripted workflow runs end to end; no other import exists | as stated |
| TC-RUN-013 | REQ-RUN-013 | Inspection | 1 | the code and the log files of the repository | AC-9: the lookup, verify and review entries run with the same runner; a new valid entry runs without a change of code | as stated |
| TC-RUN-014 | REQ-RUN-014 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-19, AC-28: the contract suite test_if_202_run_workflow.py passes against the Pipeline runner (stage 2) | as stated |
| TC-RUN-015 | REQ-RUN-015 | Component | 2 | component test with the mocks of the neighbouring interfaces | AC-2, AC-8: the contract suite test_if_105_evaluation_access.py passes against the Pipeline runner (stage 2) | as stated |
| TC-RUN-016 | REQ-RUN-016 | Component | 2 | unit test with the fake model server and scripted transforms | AC-31: a graph with three transforms runs in an order that respects its edges and the output data nodes hold the results | exact |
| TC-RUN-017 | REQ-RUN-017 | Component | 2 | unit test with a transform whose only effect is writing a marker file | AC-32: the marker is not written and the refusal names the node and its status untrusted; after the owner sets it trusted the same graph runs and writes the marker | exact |
| TC-RUN-018 | REQ-RUN-018 | Component | 2 | unit test with a master node between two data nodes | AC-31: the master node runs once after its input data node is written and its output data node holds the result | exact |
| TC-RUN-019 | REQ-RUN-019 | Component | 2 | unit test with three scripted transforms, the second failing | AC-31: the third transform does not run and the run result names the second | exact |
| TC-RUN-030 | REQ-RUN-030 | Component | 2 | unit test: a Stage with two inputs (one renamed by `as`), one output and a settings node | AC-31: the Stage receives exactly the three objects | exact |
| TC-RUN-031 | REQ-RUN-031 | Component | 2 | unit test: a Stage with two outputs; one that returns a plain value; one that names an unknown output | AC-31: two different values written; the plain value in both nodes; the unknown name fails the node and the result names it | exact |
| TC-RUN-032 | REQ-RUN-032 | Component | 2 | unit test: a plain function and a Stage in one graph | AC-31: the plain function is called as before; TC-RUN-016 to 019 unchanged | exact |
| TC-RUN-033 | REQ-RUN-033 | Component | 2 | unit test: two settings edges into one transform; two outputs with one name; the same graph corrected | AC-32: nothing ran and the refusal names the transform; the corrected graph runs | exact |
| TC-RUN-034 | REQ-RUN-034 | Component | 2 | unit test: a Stage with prepare, a graph node with a value, three runs (graph only, prepare, run values) | AC-31: the Stage gets the run value, else the prepare value, else the graph value, else nothing; prepare ran once before the Stage | exact |
| TC-RUN-035 | REQ-RUN-035 | Component | 2 | unit test: a transform with an order edge from a data node written by another transform | AC-31: the writer runs first and the Stage's inputs hold no entry for the order node | exact |

## Assumptions (checked in validation)

- ASM-N2-001: the model server is replaced by the fake model server of `pipeline.py` in all stage 1 to 3 tests; no test needs a GPU before stage 4.
- ASM-N2-002: the storage is the mock of IF-102 until N-3 is integrated (step 1 of N-0).

## Scenarios (G-V2.MODEL; the older checks of this file have none yet)

### TC-RUN-016 – topological order
- Verifies: REQ-RUN-016
- Given: a graph D1 -> T1 -> D2 -> T2 -> D3 and D1 -> T3 -> D4, with scripted transforms that append their ID to a list and write a result
- When: the graph is run
- Then: T1 ran before T2; D2 and D3 hold the results of T1 and T2; D4 holds the result of T3; each transform got the contents of its input data nodes

### TC-RUN-017 – untrusted does not run
- Verifies: REQ-RUN-017
- Given: a graph with a trusted transform and an untrusted transform `T9` that writes a marker file when it runs
- When: the graph is run; then the owner sets `T9` trusted and it is run again
- Then: the first run is refused before any node ran, no marker exists and the refusal names `T9` and `untrusted`; the second run writes the marker

### TC-RUN-018 – master node runs like a transform
- Verifies: REQ-RUN-018
- Given: a graph D1 -> M1 -> D2 with a trusted master node `M1` (maximum of 3 repetitions) that writes a result; a copy where `M1` is untrusted
- When: each graph is run
- Then: in the first, `M1` ran once and D2 holds its result; the second is refused naming `M1` and `untrusted`

### TC-RUN-019 – failed node stops the run
- Verifies: REQ-RUN-019
- Given: a chain T1 -> T2 -> T3 where T2 raises an error
- When: the graph is run
- Then: T3 did not run and the run result names `T2`

## Scenarios (G-V2.CONVERT, checks TC-RUN-030 to 035)

### TC-RUN-030 – A Stage gets inputs, outputs and settings
- Verifies: REQ-RUN-030
- Given: a Stage on a transform with two input data nodes (one renamed by `as`), one output data node and a settings node
- When: the graph is run
- Then: the Stage receives exactly three objects: the two inputs by name (the renamed one under its `as`), the output by name, and the settings value

### TC-RUN-031 – Outputs are written one by one
- Verifies: REQ-RUN-031
- Given: a Stage with two outputs, in three runs: it returns `{"outputs": {a: 1, b: 2}}`, it returns a plain value, it names an unknown output
- When: each graph is run
- Then: two different values are written; the plain value is written to both nodes; the unknown name fails the node and the result names it

### TC-RUN-032 – Plain functions run as before
- Verifies: REQ-RUN-032
- Given: a plain function and a Stage in one graph
- When: the graph is run
- Then: the plain function is called with the contents of its input data nodes as before; `TC-RUN-016` to `TC-RUN-019` are unchanged

### TC-RUN-033 – Broken wiring is refused before anything runs
- Verifies: REQ-RUN-033
- Given: a graph with two settings edges into one transform, one with two outputs of one name, and the same graph corrected
- When: each is run
- Then: for the broken ones nothing ran and the refusal names the transform; the corrected graph runs

### TC-RUN-034 – Start values come in a fixed order
- Verifies: REQ-RUN-034
- Given: a Stage with `prepare` and a data node that has a graph value, in three runs (graph value only; with prepare; with a value given to the run)
- When: each is run
- Then: the Stage gets the run value, else the prepare value, else the graph value, else nothing; `prepare` ran once before the Stage

### TC-RUN-035 – An order edge orders and gives no input
- Verifies: REQ-RUN-035
- Given: a transform with an order edge from a data node written by another transform
- When: the graph is run
- Then: the writer runs first and the Stage's inputs hold no entry for the order node

## Test cases of G-V4.GRAPHAPI.RULES (moved at the merge 2026-11-22; test requirements TR-RULES-001 to 009)
All checks of RULES are exact (rule names, IDs, orders, counts, equalities): no statistical check, no benchmark (no hard bound, D-416 (4)). Accepted cases (`specs/mia/goals/G-V4/accepted-cases.md`): AC-017 is witnessed by TC-GTB-046 and TC-WFM-180, AC-018 by TC-RUN-036, TC-RUN-037 and TC-GTB-044. The validation criterion VAL-RULES-01 stays in the goal record `specs/mia/goals/G-V4.GRAPHAPI.RULES/test-spec.md`.

| Test ID | Verifies | Level | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|
| TC-RUN-036 | REQ-RUN-036 | component | seven graphs, one per refusal reason of HR-006 (cycle, two writers, connection to a missing step, two identical connections, unsupplied input, context graph, unknown kind); a marker function per step | each run ends `refused`; every marker was called 0 times; a sound twin runs and calls its markers | exact counts |
| TC-RUN-037 | REQ-RUN-037 | component | `wf-cycle` (`D1 → T1 → D2 → T2 → D1`); a graph whose connection `X8>T1` comes from a missing step; the converted `chat` skill without values | refused naming `D1, T1, D2, T2, D1`; `X8>T1`; `input.text` | exact lists |
| TC-RUN-038 | REQ-RUN-038 | component | a graph with a cycle and an untrusted transform; the same graph without the cycle | the first refused naming the cycle, no trust status; the second refused naming the untrusted transform and its status | exact |
| TC-RUN-039 | REQ-RUN-039 | component | the TC-RUN-034 graph (`DB` read by a Stage `T` with a prepare function, no value anywhere); the same graph with a plain function for `T` | the first runs (`done`); the second is refused naming `DB` and `T` was not called | exact |
| TC-RUN-040 | REQ-RUN-036, HR-006 | component | the 15 converted skill graphs, each with a value for each of its unsupplied inputs | each run check is ready; no skill is refused by a rule | 15 of 15 |

## Smoke tests of G-V4.GRAPHAPI.RULES (run in Phase 6, target environment)
| Test ID | Verifies | Target | Conditions | Expected result |
|---|---|---|---|---|
| SMOKE-RULES-001 | REQ-RUN-036, HR-006 | the owner's host, the installed release, a throw-away files store | the 15 skills run checked with their usual inputs; the round 04 sample `sample.broken` run | each skill ready; `sample.broken` refused naming `e2`, no step run |

## Scenarios (G-V4.GRAPHAPI.RULES, approved by the owner 2026-11-22, D-422)

### TC-RUN-036 – No step runs when the run check refuses
- Verifies: REQ-RUN-036
- Given: seven graphs, one per refusal reason of HR-006: a cycle, two writers, a connection to a missing step, two identical connections, an unsupplied input, a context graph, a graph of kind `swarm`; every step is a marker function that counts its calls; a sound twin of the first
- When: each is run
- Then: each run ends `refused` and every marker was called 0 times
- And: the sound twin runs and every one of its markers was called once (the markers can fire)
- And: witnesses AC-018

### TC-RUN-037 – A refused run names every part, repeats kept
- Verifies: REQ-RUN-037
- Given: `wf-cycle` (`D1 → T1 → D2 → T2 → D1`); a graph whose connection `X8>T1` comes from the missing step `X8`; the converted `chat` skill
- When: each is run, `chat` without values
- Then: the runs are refused naming `D1, T1, D2, T2, D1`, then `X8>T1`, then `input.text`
- And: witnesses AC-018

### TC-RUN-038 – Trust is checked after the run check
- Verifies: REQ-RUN-038
- Given: a graph with a cycle and an untrusted transform `T2`; the same graph without the cycle
- When: each is run
- Then: the first is refused naming the cycle and no trust status
- And: the second is refused naming `T2` and its status `untrusted` (REQ-RUN-017)

### TC-RUN-039 – An input a prepare function may give is not refused
- Verifies: REQ-RUN-039
- Given: the graph of TC-RUN-034 (`DB` read by the Stage `T`, no value in the graph or the run), once with a prepare function on `T` that gives nothing, once with a plain function for `T`
- When: each is run
- Then: the first runs to `done` (D-418 (1))
- And: the second is refused naming `DB` and `T` was not called

### TC-RUN-040 – Today's skills still run
- Verifies: REQ-RUN-036, HR-006
- Given: the 15 converted skill graphs, each with the value `"x"` for each of its unsupplied inputs
- When: each is checked for a run
- Then: all 15 are ready; none is refused by a rule

### SMOKE-RULES-001 – Skills run, a broken graph does not
- Verifies: REQ-RUN-036, HR-006
- Given: the owner's host with the installed release; a throw-away files store
- When: each of the 15 skills is run checked with its usual inputs, and the round 04 sample `sample.broken` is run
- Then: each skill's run check is ready; `sample.broken` is refused naming `e2` and no step ran
- And: the throw-away store is removed afterwards; MIA's own store is not written

## Test cases of G-V4.GRAPHAPI.RUN (moved at the merge 2026-11-28)
Unchanged from `specs/mia/goals/G-V4.GRAPHAPI.RUN/test-spec.md` (with A-188 to A-192); their test requirements TR-RUN-001 to 012 are in `specs/mia/test-requirements.md`. All checks are exact.

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-RUN-041 | REQ-RUN-016 | component | 0 | two independent transforms `t2`, `t1` (listed in this order), each with a marker that records its call | `t2` is called before `t1`; listed `t1`, `t2`, `t1` first | exact |
| TC-RUN-042 | REQ-RUN-040 | component | 1 | a graph with four independent transforms whose functions record start and end (monotonic clock) and sleep 0.05 s | every start is at or after the end of the step before it in the order | exact order of times |
| TC-RUN-043 | REQ-RUN-041 | inspection and regression | 1 | `graph_run.py` after the change; TC-RUN-016 to 019 and 030 to 039 unchanged | `graph_run.py` scans no `graph["nodes"]` or `graph["edges"]`; it reads steps and connections only through a loaded graph; the named checks are green and their files unchanged against `goal/v4` | inspection yes; all green |
| TC-RUN-044 | REQ-RUN-042 | component | 1 | the converted graph of verify_claim saved into a throw-away files store; scripted replies; the read of N-2.3 wrapped to count | a run of verify_claim reads that graph once, newest version, and gives the answer of the in-memory converted run | exact |
| TC-RUN-045 | REQ-RUN-043 | component | 2 | an empty throw-away store; the six skills on the scripted replies of REQ-WFM-058; the oracle of TR-RUN-002 | each run makes the recorded model calls and gives the recorded answer | 0 differences |
| TC-RUN-046 | REQ-RUN-044 | component | 1 | the store of TC-RUN-044 with the graph saved twice (versions 1 and 2); an empty store | the run record has `graph` = `verify.single@1` and `graph_version` = 2; with the empty store the record has neither field | exact |
| TC-RUN-047 | REQ-RUN-045 | component | 1 | the store of TC-RUN-044 with a version 2 that has a cycle; a marker per step | the run ends `refused` naming `cycle`, `verify.single@1` and version 2; every marker was called 0 times; version 1 alone runs and calls the markers | exact counts |
| TC-RUN-048 | REQ-RUN-046 | component | 2 | the six skills, each saved into a throw-away store; the scripted replies of REQ-WFM-058; the oracle of TR-RUN-002 | each run from the stored graph gives the answer the oracle recorded for the old runner (A-190) | 0 differences |
| TC-RUN-050 | REQ-RUN-048 | component | 1 | verify_claim and research, each saved into a throw-away store together with its variant's graph (`verify.jury@1`, `research.baseline@1`); the scripted replies of REQ-WFM-058 | the variant run asks the store 0 times (`graph_versions` and `read_graph`), its record has no `graph`, its model calls and answer equal the same variant's without a store (A-191, A-192) | 0 differences |
| TC-RUN-049 | REQ-RUN-047 | inspection | 0 | the import statements of `graph_run.py`, `graph_rule_set.py`, `graph_tables.py` and `graph_rules.py`, read with `ast` | only modules of the standard library, `networkx`, `jsonschema`, `referencing` and these four (A-190, A-229) | exact |

TC-RUN-016 (AC-31) stays as it is and verifies REQ-RUN-016 together with TC-RUN-041. TC-RUN-030 to 035 verify REQ-RUN-030 to 035 unchanged and are part of the regression of TC-RUN-043.

## Edge inputs of G-V4.GRAPHAPI.RUN
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-RUN-040 | a map step with `workers` 2 | TC-RUN-042 | its items may overlap inside the step; the next step starts after the map step ended (D-475, key decisions) |
| REQ-RUN-042 | the graph saved twice | TC-RUN-046 | version 2 runs |
| REQ-RUN-045 | version 2 refused, version 1 sound | TC-RUN-047 | refused; the runner does not fall back to version 1 |
| REQ-RUN-046 | research: 22 data steps that no step reads, the result `var.answer#2` among them | TC-RUN-048 | the value of `var.answer#2`, as the old runner's answer |
| REQ-RUN-047 | an import inside a function or under `try` | TC-RUN-049 | counted: every import statement of the module is read, wherever it stands |
| REQ-RUN-048 | the variant named by the caller is a different pipeline than the skill's own | TC-RUN-050 | the variant runs on the old runner; the store is not read |

## Smoke tests of G-V4.GRAPHAPI.RUN (run in Phase 6, target environment)
| Test ID | Verifies | Target | Conditions | Expected result |
|---|---|---|---|---|
| SMOKE-RUN-001 | REQ-RUN-042, REQ-RUN-044 | the owner's host, the installed release, a throw-away files store | verify_claim saved into the store and run once on MP-light with one claim of EV-verdicts dev | the run ends `done`; its run record names `verify.single@1` and version 1 |

## Scenarios (G-V4.GRAPHAPI.RUN, reviewed by group 2026-11-24, D-478; A-190 to A-192)

### TC-RUN-041 – The run follows the positions
- Verifies: REQ-RUN-016
- Given: a graph with two independent transforms listed `t2`, `t1`, each with a marker that appends its name to a list; the same graph listed `t1`, `t2`
- When: each graph is run
- Then: the first list is `t2`, `t1`; the second `t1`, `t2`

### TC-RUN-042 – One step at a time
- Verifies: REQ-RUN-040
- Given: a graph with four independent transforms; each function records its start and end on a monotonic clock and sleeps 0.05 s between them; a map step with `workers` 2 after them
- When: the graph is run
- Then: each step starts at or after the end of the step before it in the order
- And: the step after the map step starts after the map step ended (its items may overlap inside it)

### TC-RUN-043 – The run reads the loaded graph (inspection and regression)
- Verifies: REQ-RUN-041
- Given: `graph_run.py` after the change; TC-RUN-016 to 019 and TC-RUN-030 to 039 as they are on `goal/v4`
- When: a reviewer reads the module with the checklist of TR-RUN-008, and the named checks run
- Then: `graph_run.py` scans no list `graph["nodes"]` or `graph["edges"]`; types, roles and names come from the loaded graph
- And: the named checks are green and their files are unchanged against `goal/v4`

### TC-RUN-044 – A skill with a stored graph runs from it
- Verifies: REQ-RUN-042
- Given: a throw-away files store with the converted graph of verify_claim saved through CORE's save path as `verify.single@1`; the read of N-2.3 wrapped so that it counts its calls; scripted replies; the answer of the in-memory converted run of the same claim, taken in the same check
- When: verify_claim runs one claim
- Then: the graph was read once, by its ID, at its newest version
- And: the answer equals the answer of the in-memory converted run

### TC-RUN-045 – Without a stored graph, as before
- Verifies: REQ-RUN-043
- Given: an empty throw-away store; the scripted replies of REQ-WFM-058; the model calls and answers of the six skills recorded in the oracle at `goal/v4`
- When: each of the six skills runs its scripted input
- Then: each makes the recorded model calls (order, prompt, options) and gives the recorded answer (0 differences)

### TC-RUN-046 – The run record names graph and version
- Verifies: REQ-RUN-044
- Given: the store of TC-RUN-044 with `verify.single@1` saved twice (versions 1 and 2, the second with a changed description); an empty store
- When: verify_claim runs once against each store
- Then: the run record of the first run has `graph` = `verify.single@1` and `graph_version` = 2
- And: the run record of the second run has neither field

### TC-RUN-047 – A stored graph that cannot run is refused, named
- Verifies: REQ-RUN-045
- Given: the store of TC-RUN-044 with a version 2 of `verify.single@1` that has a cycle; a marker function per step
- When: verify_claim runs
- Then: the run ends `refused`, naming the rule `cycle`, the graph `verify.single@1` and version 2
- And: every marker was called 0 times, and the runner did not fall back to version 1
- And: with only version 1 in the store the run ends `done` and calls its markers (TR-RUN-006)

### TC-RUN-048 – The answer of a run from the stored graph (A-190)
- Verifies: REQ-RUN-046
- Given: each of the six skills saved into its own throw-away store; the scripted replies of REQ-WFM-058 (TR-RUN-005); the answers the oracle of TR-RUN-002 recorded for the old runner
- When: each skill runs its scripted input from the stored graph
- Then: each run read its stored graph once and gives the recorded answer
- And: research, whose stored graph has 22 data steps that no step reads, answers with the value of its result step `var.answer#2`

### TC-RUN-049 – The graph run stands on its own (inspection, A-190, A-229)
- Verifies: REQ-RUN-047
- Given: the source of `graph_run.py`, `graph_rule_set.py`, `graph_tables.py` and `graph_rules.py`
- When: every import statement in them is read with Python's `ast` (also inside functions and `try` blocks)
- Then: each imported module is in `sys.stdlib_module_names`, is `networkx`, `jsonschema` or `referencing`, or is one of the four (a relative import `from . import x` counts as `x`)
- And: a module that imports `graph_model` is reported (the sound twin of the check, TR-RUN-007)

### TC-RUN-050 – A variant run does not use the stored graph (A-191, A-192)
- Verifies: REQ-RUN-048
- Given: verify_claim and research, each with its own graph and its variant's graph (`verify.jury@1`, `research.baseline@1`, converted and bound under the skill's settings) saved into its own throw-away store with the counted read (TR-RUN-009), where asking for a graph's versions (`graph_versions`) counts as a read too (A-192); the scripted replies of REQ-WFM-058 (TR-RUN-005)
- When: each skill runs its scripted input with its variant, once against its store and once on a Core without a store
- Then: the store was asked for no graph's versions and read 0 times, and the run record has no `graph` and no `graph_version`
- And: the model calls (order, prompt, options) and the answer equal those of the run without a store (verify_claim: 3 calls, research: 1, both `done`)
- And: the sound twin, the same skill without a variant against the same kind of store (both graphs saved), asks for its own graph's versions once and reads its own graph once (both counters can fire, TR-RUN-007)

### SMOKE-RUN-001 – One skill from its stored graph on the target
- Verifies: REQ-RUN-042, REQ-RUN-044
- Given: the owner's host with the installed release, MP-light, a throw-away files store with verify_claim saved
- When: verify_claim runs one claim of EV-verdicts dev
- Then: the run ends `done` and its run record names `verify.single@1` and version 1

## Test cases of G-V4.TINY (moved at the merge 2026-11-29)
From `specs/mia/goals/G-V4.TINY/test-spec.md` (with A-280, A-281), checks unchanged; the rows are put into this file's table form, the setup and expected result taken from the scenarios below. Test file: `tests/acceptance/test_tiny_profile.py`. Their test requirements TR-TINY-001 to 005 are in `specs/mia/test-requirements.md`. The fake model server and the model names big:26b, small:12b, tiny:3b are those of TR-TINY-001. All checks are exact (TR-TINY-003).

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-RUN-052 | REQ-RUN-050 | unit | 1 | `version_tiny` tiny:3b, `llm_options_tiny` {num_ctx 4096, num_gpu 0}, `cpu_threads` 4 | profile `tiny` is tiny:3b with num_ctx 4096, num_gpu 0, num_thread 4; profile `light` unchanged | exact |
| TC-RUN-053 | REQ-RUN-051, REQ-RUN-052 | component (web_app) | 1 | MIA on the full model, all three models configured, a fake server that records unloads; `/tiny!`, then `/light!` and `/full!` from tiny | `Switched to tiny model (tiny:3b).`, tiny:3b current, big:26b unloaded once; from tiny each way back unloads only tiny:3b, once | exact |
| TC-RUN-054 | REQ-RUN-053 | component | 1 | MIA on the full model, no `version_tiny`; `/tiny!` | `No tiny model configured!`, big:26b stays, no unload | exact |
| TC-RUN-055 | REQ-RUN-054 | unit | 1 | the command list of the chat service | exactly one `/tiny!` entry, confirmation required, a description | exact |
| TC-RUN-056 | REQ-RUN-055 | component | 1 | MIA switched to tiny; the chat status asked | `model` tiny:3b, `profile` tiny | exact |
| TC-RUN-057 | REQ-RUN-056, REQ-RUN-057 | unit, component | 1 | a fake server holding only big:26b; start with and without `version_tiny`; the environment of a run | small:12b and tiny:3b pulled in this order (without `version_tiny` only small:12b); digests asked for big:26b, small:12b, tiny:3b, in this order, each once | exact |
| TC-RUN-058 | REQ-RUN-058 | component | 1 | MIA switched to tiny; a chat turn (inspection of the expression and time-update call sites in Verify) | the chat call names tiny:3b with num_gpu 0 in its options | exact |
| TC-RUN-059 | REQ-RUN-059 | component | 1 | MIA switched by `/tiny!`, `/light!`, `/full!`; the memory of "I live in Graz." written each time | tiny:3b (options with num_gpu 0) in tiny mode, small:12b in light and in full mode | exact |
| TC-RUN-060 | REQ-RUN-060 | component | 1 | MIA switched to tiny; the skill summarize (profile light) | its first model call names small:12b | exact |

The check of A-282 (REQ-RUN-050, `default_profile` `tiny`) is the agent's unit test `tests/test_tiny_profile_edges.py::test_tiny_can_be_the_default_profile` (not protected, D-814 (2)).

## Edge inputs of G-V4.TINY
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-RUN-053 | no `version_tiny` | TC-RUN-054, TC-RUN-057 (pull part) | no switch, no pull of a tiny model |
| REQ-RUN-051 | `/tiny!` while already on tiny | agent's unit test (T-01) | same model, no unload (`set_profile` unloads only on a change) |
| REQ-RUN-050 | `llm_options_tiny` missing | agent's unit test (T-01) | the profile has no options apart from `num_thread` |
| REQ-RUN-050 | `default_profile` `tiny` | `test_tiny_can_be_the_default_profile` (A-282) | starts on tiny:3b, profile `tiny` |

## Smoke tests of G-V4.TINY (run in Phase 6, target environment)
| Test ID | Verifies | Target | Conditions | Expected result |
|---|---|---|---|---|
| SMOKE-RUN-002 | REQ-RUN-050, REQ-RUN-051, REQ-RUN-058, REQ-RUN-059 | the owner's host, the deployed stack, real Ollama (TR-TINY-004) | `version_tiny` llama3.2, `structured_memory` on, gemma4:12b-it-qat loaded; then the CPU step with `"num_gpu": 0` | see the scenario below |

## Informative runs of G-V4.TINY (no pass or fail)
| Test ID | Verifies | Stage | Setup | Result |
|---|---|---|---|---|
| INFO-MEM-TINY | – (no criterion, D-810 (3), (5)) | 3 | `tools/memory_dev_run.py`, 21 dev cases, 3 repeats, MP-light and MP-tiny (TR-TINY-005) | both tables in `specs/mia/goals/G-V4.TINY/implementation-log.md` |

## Scenarios (G-V4.TINY, approved by the owner 2026-11-29, D-812; A-281)
### TC-RUN-052 – The tiny profile from its own keys
- Verifies: REQ-RUN-050
- Given: a configuration with `version` big:26b, `version_light` small:12b, `version_tiny` tiny:3b, `llm_options_tiny` {num_ctx 4096, num_gpu 0}, `cpu_threads` 4
- When: MIA builds its model profiles
- Then: the profile `tiny` is tiny:3b with num_ctx 4096, num_gpu 0 and num_thread 4
- And: the profile `light` is small:12b with num_ctx 8192 and num_thread 4, as before

### TC-RUN-053 – To tiny and back
- Verifies: REQ-RUN-051, REQ-RUN-052
- Given: MIA on the full model, all three models configured, a fake model server that records unloads
- When: a user sends `/tiny!` (confirmed)
- Then: the note says `Switched to tiny model (tiny:3b).`, the shared model is tiny:3b, and the full model was unloaded once
- And: from tiny, `/light!` makes small:12b current and `/full!` makes big:26b current, each unloading only tiny:3b, once

### TC-RUN-054 – No tiny model configured
- Verifies: REQ-RUN-053
- Given: MIA on the full model, no `version_tiny`
- When: a user sends `/tiny!`
- Then: the note says `No tiny model configured!`, the model stays big:26b, nothing is unloaded

### TC-RUN-055 – Listed and confirmed
- Verifies: REQ-RUN-054
- Given: the command list of the chat service
- When: the `/tiny!` entries are counted
- Then: there is exactly one, it needs a confirmation, and it has a description

### TC-RUN-056 – The header names the tiny model
- Verifies: REQ-RUN-055
- Given: MIA switched to tiny
- When: the page asks for the chat status
- Then: `model` is tiny:3b and `profile` is tiny

### TC-RUN-057 – Pulled at start, named in the run record
- Verifies: REQ-RUN-056, REQ-RUN-057
- Given: a model server holding only big:26b
- When: MIA starts with all three models configured
- Then: small:12b and tiny:3b are pulled, in this order; without `version_tiny` only small:12b
- And: the environment of a run asks digests for big:26b, small:12b, tiny:3b, in this order, each once

### TC-RUN-058 – A chat turn in tiny mode
- Verifies: REQ-RUN-058
- Given: MIA switched to tiny
- When: a chat turn is sent
- Then: the model server receives model tiny:3b with num_gpu 0 in its options

### TC-RUN-059 – memory_write follows tiny mode
- Verifies: REQ-RUN-059
- Given: MIA switched by `/tiny!`, then `/light!`, then `/full!`
- When: the memory of the message "I live in Graz." is written each time
- Then: the model call names tiny:3b in tiny mode and small:12b in light and in full mode
- And: in tiny mode its options carry num_gpu 0 (D-811 (1): memory_write must not load the tiny model onto the GPU when the owner keeps it on the CPU)

### TC-RUN-060 – Skills keep their pinned model
- Verifies: REQ-RUN-060
- Given: MIA switched to tiny
- When: the skill summarize (profile light) runs
- Then: its first model call names small:12b

### SMOKE-RUN-002 – `/tiny!` on the owner's host
- Verifies: REQ-RUN-051, REQ-RUN-058, REQ-RUN-059
- Given: the deployed stack with `version_tiny` llama3.2 and `structured_memory` on, gemma4:12b-it-qat loaded
- When: the owner sends `/tiny!`, confirms, and writes "I live in Graz."
- Then: `ollama ps` shows llama3.2 and no gemma4 model, the header shows llama3.2, the answer comes, and the Memory tab gets at most the record "lives in Graz"
- And: after `/light!`, `ollama ps` shows gemma4:12b-it-qat and no llama3.2
- And (CPU step, D-811 (2)): with `"num_gpu": 0` in `llm_options_tiny` of `deploy/setup_cfg.local.json` and MIA restarted, `/tiny!` and one message with `structured_memory` on leave `ollama ps` showing llama3.2 at `100% CPU` and no gemma4 model; the local setting is removed afterwards

### INFO-MEM-TINY – memory_write on MP-tiny beside MP-light (informative)
- Verifies: – (feedback for the owner, D-810 (5); no pass or fail)
- Given: the 21 dev cases of `specs/mia/eval-drafts/memory_sample.jsonl` (owner-labelled, T-04), 3 repeats, MP-light and MP-tiny
- When: `tools/memory_dev_run.py` runs once per pin
- Then: both per-case tables and totals are written beside each other into the implementation log; the holdout is not read

## Test cases of G-V4.GRAPHSTORE.MIGRATION (moved at the merge 2026-12-01)
Unchanged from `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/test-spec.md` (with A-240 to A-245); their test requirements TR-MIGRATION-001 to 012 go into `specs/mia/test-requirements.md` by the owner's script `tools/apply_merge_g_v4_migration.sh`. All checks are exact; no check needs a model. The numbering of the check of REQ-RUN-065 is TC-RUN-065 (renumbered, D-582, A-246).

| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-RUN-065 | REQ-RUN-065 | component | 2 | the app's Core built by the app's own start function on a throw-away files store holding the imported verify_claim graph (TR-MIGRATION-008); scripted replies | verify_claim runs from the stored graph; its run record has `graph` `verify.single@1` and `graph_version` 1 | exact |
| TC-RUN-061 | REQ-RUN-061 | component | 1 | an empty store; chat; a variant run of verify_claim with `verify.jury@1`; verify_claim with its stored graph | chat: `graph_unused` `{reason: none_stored}`, no `graph`; variant: `{reason: variant}`; stored: no `graph_unused` | exact |
| TC-RUN-062 | REQ-RUN-062 | component | 1 | (a) a stored graph with an `ask_user` step, run with `ask`; (b) a stored verify_claim graph whose pipeline is made unconvertible in a test library copy | (a) `graph_unused` `{reason: ask_user, graph: <id>, version: 1}`; (b) `{reason: not_convertible, graph: verify.single@1, version: 1}`; both runs end as on the old path | exact |
| TC-RUN-063 | REQ-RUN-063 | component | 1 | a store whose `graph_versions` raises `StorageError("unavailable")`; (A-244) one whose `graph_versions` raises `ConnectionError` (a driver error); (A-245) a sound store and a library whose lookup of the pipeline fails (an error that is no LibraryError) once the run's own pipeline lookup is done; verify_claim; scripted replies | each run ends `done` with the answer of the path without a stored graph; `graph_unused` `{reason: store_error, detail: unavailable}`; RUN's TD-99 pin in `tests/test_core_stored_graph.py` replaced; (A-245) the run raises the library's error, no `store_error` recorded, no model or tool call | exact |
| TC-RUN-064 | REQ-RUN-064 | component | 1 | the stored verify_claim graph saved again without its answer step (version 2); a scripted model counting calls; tools counting calls | status `refused`; error names the step ID, `verify.single@1` and `version 2`; 0 model calls, 0 tool calls | exact counts |

## Edge inputs of G-V4.GRAPHSTORE.MIGRATION
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-RUN-063 | a store error other than `not_found`; a driver error that is no StorageError (A-244); an error of the library's lookup, not of the store (A-245) | TC-RUN-063 | the run goes on, the error recorded (`unavailable` for the driver error); the library's error raises |

## Scenarios (G-V4.GRAPHSTORE.MIGRATION)
### TC-RUN-065 – The app runs a skill from its stored graph
- Renumbered from TC-RUN-060 (D-582, A-246: G-V4.TINY holds TC-RUN-060)
- Verifies: REQ-RUN-065
- Given: a throw-away files store with the imported verify_claim graph; the app's Core built by the app's own start function; scripted replies
- When: verify_claim runs
- Then: it runs from the stored graph
- And: its run record has `graph` `verify.single@1` and `graph_version` 1

### TC-RUN-061 – A run without a stored graph says so
- Verifies: REQ-RUN-061
- Given: an empty store; chat; a variant run of verify_claim with `verify.jury@1`; verify_claim with its stored graph
- When: each runs
- Then: chat's record has `graph_unused` `{reason: none_stored}` and no `graph`; the variant's has `{reason: variant}`
- And: the run from the stored graph has no `graph_unused`

### TC-RUN-062 – A stored graph that is not used is named
- Verifies: REQ-RUN-062
- Given: (a) a stored graph with an `ask_user` step; (b) a stored verify_claim graph whose pipeline no longer converts in a test copy of the library
- When: (a) runs with `ask` given; (b) runs
- Then: (a) records `graph_unused` `{reason: ask_user, graph: <id>, version: 1}`; (b) `{reason: not_convertible, graph: verify.single@1, version: 1}`
- And: both runs end as on the path without a stored graph

### TC-RUN-063 – A store error does not stop the skill
- Verifies: REQ-RUN-063
- Given: a store whose lookup of versions raises `StorageError("unavailable")`; verify_claim; scripted replies
- When: verify_claim runs
- Then: it ends `done` with the answer of the path without a stored graph
- And: its record has `graph_unused` `{reason: store_error, detail: unavailable}`; the same holds when the lookup raises `ConnectionError`, as a database driver does (A-244)
- And (A-245): when the store is sound but the library's lookup of the skill's pipeline fails during the stored-graph lookup (after the run's own pipeline lookup), the run raises the library's error, records no `store_error`, and makes no model or tool call

### TC-RUN-064 – A stored graph without its answer step is refused
- Verifies: REQ-RUN-064
- Given: the stored verify_claim graph saved again without its answer step (version 2); a model and tools that count their calls
- When: verify_claim runs
- Then: the run ends `refused` with an error naming the step ID, `verify.single@1` and `version 2`
- And: the model and the tools were called 0 times
