# Requirements: Pipeline runner (N-2.4.1, low-2 level)

**Parent:** `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/requirements.md` (N-2.4)   **Decomposition:** `specs/mia/decomposition.yaml`   **Status:** Draft (Plan, 2026-10-25)

Runs a workflow step by step under budgets: model calls and model management, priority of the chat, learning choices. Provides IF-202 and IF-105; consumes IF-203 (the workflow), IF-103 (model server), IF-401 (events) and IF-402 (tools). A hub by nature: every step of a workflow passes it. Knows no particular workflow. Refines the top-level requirements named in each `Parent`; the details of low-level nodes follow when this node is cut. Numbers marked *Plan* are fixed in the node that owns the measurement.

## Requirements

### REQ-RUN-001 – Internet tasks only on command
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall start a task that reaches the internet only by a command of a user.
- Rationale: refines REQ-WFX-002
- Parent: REQ-WFX-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: a chat message alone starts no internet task (exact)
- Verified by: TC-RUN-001
- Status: Verified
- History: –

### REQ-RUN-002 – Switch the model
- Level: low-2   Subject: TaskRuntime
- Text: When a user asks for the light or the full model and confirms, the Pipeline runner shall switch the model for all users and free GPU memory on request.
- Rationale: refines REQ-WFX-003
- Parent: REQ-WFX-003
- Priority: Must
- Verification method: Test, Demonstration
- Acceptance criterion: AC-23: /light! and /full! switch after confirmation; memory is freed on request
- Verified by: TC-RUN-002
- Status: Verified
- History: –

### REQ-RUN-003 – Model server unreachable
- Level: low-2   Subject: TaskRuntime
- Text: If the model server is unreachable or does not accept the connection within 10 s, then the Pipeline runner shall say so in plain words.
- Rationale: refines REQ-WFX-004
- Parent: REQ-WFX-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: with the fake server down the user gets the plain message (exact)
- Verified by: TC-RUN-003
- Status: Verified
- History: 2026-10-31 A-39 (D-129, D-130): the connect timeout of 10 s named; the time of a generation is not limited

### REQ-RUN-004 – Optional learning
- Level: low-2   Subject: TaskRuntime
- Text: Where learning is switched on, the Pipeline runner shall learn only from logged signals in discrete choices of configuration and graph weights and log every learned choice next to the default.
- Rationale: refines REQ-WFX-011
- Parent: REQ-WFX-011
- Priority: Could
- Verification method: Test
- Acceptance criterion: AC-22: a learned choice is logged with the default and can be switched off and reversed
- Verified by: TC-RUN-004
- Status: Approved
- History: –

### REQ-RUN-005 – Context window share
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall keep every model input inside 50 % of the context window.
- Rationale: refines REQ-WFX-012
- Parent: REQ-WFX-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-22: over the lookup suites 100 % of inputs are at most 4096 tokens at num_ctx 8192
- Verified by: TC-RUN-005
- Status: Approved
- History: 2026-10-31 D-128: the measurement of AC-22 (server token counts over the lookup suites) is out of G-V1, back with eval-spec.md; the refusal by estimate stays in

### REQ-RUN-006 – Model calls of the first try
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall use fewer than 15 model calls for the first try of a question on the light model.
- Rationale: refines REQ-WFX-013
- Parent: REQ-WFX-013
- Priority: Must
- Verification method: Measurement
- Acceptance criterion: AC-22: on the lookup suites the maximum is below 15
- Verified by: TC-RUN-006
- Status: Approved
- History: –

### REQ-RUN-007 – First text in 10 seconds
- Level: low-2   Subject: TaskRuntime
- Text: When a chat message is answered on the light model, the Pipeline runner shall send the first text within 10 s.
- Rationale: refines REQ-WFX-018
- Parent: REQ-WFX-018
- Priority: Must
- Verification method: Measurement
- Acceptance criterion: AC-19: median over 20 runs is within 10 s, also while a review slice runs
- Verified by: TC-RUN-007
- Status: Verified
- History: –

### REQ-RUN-008 – Budgets and what is missing
- Level: low-2   Subject: TaskRuntime
- Text: If a task exceeds a budget of steps, seconds, calls or tokens, then the Pipeline runner shall end it with what it has and say what is missing.
- Rationale: refines REQ-WFX-019
- Parent: REQ-WFX-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-19: each of the four budgets ends a scripted run with a message naming it
- Verified by: TC-RUN-008
- Status: Verified
- History: –

### REQ-RUN-009 – Chat before background
- Level: low-2   Subject: TaskRuntime
- Text: While a chat message waits, the Pipeline runner shall let a long background task yield the model server.
- Rationale: refines REQ-WFX-020
- Parent: REQ-WFX-020
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-19: with a review slice running a chat message gets its first text within 10 s
- Verified by: TC-RUN-009
- Status: Approved
- History: 2026-10-31 D-128: verified by the order of the turns; the 10 s part of AC-19 is out of G-V1 with REQ-RUN-007

### REQ-RUN-010 – One model at a time
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall use one language model at a time on the 16 GB GPU and serve several users by the queue.
- Rationale: refines REQ-WFX-021
- Parent: REQ-WFX-021
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-19: two simultaneous messages are answered one after the other
- Verified by: TC-RUN-010
- Status: Verified
- History: –

### REQ-RUN-011 – Use IF-103 only
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall use the model server only through the interface IF-103 as specified in contracts/IF-103-model-server.md.
- Rationale: refines REQ-WFX-023
- Parent: REQ-WFX-023
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: the contract suite test_if_103_model_server.py passes against the Workflow execution (stage 2)
- Verified by: TC-RUN-011
- Status: Approved
- History: –

### REQ-RUN-012 – Use the library, the tools and the log only through their interfaces
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall fetch a workflow only through IF-203, call the tools of tool nodes only through IF-402 and write events only through IF-401.
- Rationale: refines REQ-WFX-019
- Parent: REQ-WFX-019
- Priority: Must
- Verification method: Inspection, Test
- Acceptance criterion: AC-1: with the mocks of the three interfaces a scripted workflow runs end to end; no other import of a neighbour exists (the `sandbox` import of the script nodes is allowed until FB-03, A-38)
- Verified by: TC-RUN-012
- Status: Verified
- History: 2026-10-31 A-38 (D-128): "call tools" narrowed to the tools of tool nodes; script nodes and the web checks reach the sandbox and the web directly until the next iteration (FB-03); 2026-10-31 A-39 (D-130): AC-1 names the allowed `sandbox` import

### REQ-RUN-013 – Know no particular workflow
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall run any valid workflow of the library without code that names one workflow.
- Rationale: refines REQ-WFX-023
- Parent: REQ-WFX-023
- Priority: Must
- Verification method: Inspection, Test
- Acceptance criterion: AC-9: the lookup, verify and review entries run with the same runner; a new valid entry runs without a change of code
- Verified by: TC-RUN-013
- Status: Approved
- History: 2026-10-31 D-128: the review entry of AC-9 is out of G-V1 (T-08 deferred to the next iteration with FB-02, FB-03); lookup and verify run on the runner

### REQ-RUN-014 – Realise IF-202
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall realise the interface IF-202 of the Workflow execution as specified in contracts/IF-202-run-workflow.md.
- Rationale: refines IF-202
- Parent: IF-202
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-19, AC-28: the contract suite test_if_202_run_workflow.py passes against the Pipeline runner (stage 2)
- Verified by: TC-RUN-014
- Status: Verified
- History: –

### REQ-RUN-015 – Realise IF-105
- Level: low-2   Subject: TaskRuntime
- Text: The Pipeline runner shall realise the evaluation interface IF-105 as specified in contracts/IF-105-evaluation-access.md by running a case with the same code as IF-202, recording the model pin, seed and temperature in the run_start event and returning the cost.
- Rationale: refines REQ-WFX-024
- Parent: REQ-WFX-024
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-2, AC-8: the contract suite test_if_105_evaluation_access.py passes against the Pipeline runner (stage 2)
- Verified by: TC-RUN-015
- Status: Verified
- History: –

## Iteration 2 (goal G-V2, skill rework: foundation)

## Groups
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | EX | Execution of the new graph: order, trust, master nodes, failure (FR-37, FR-38) | REQ-RUN-016, REQ-RUN-017, REQ-RUN-018, REQ-RUN-019 |
| 2 | ST | Stages: inputs, outputs and settings of a transform (FR-37; G-V2.CONVERT, A-124) | REQ-RUN-030, REQ-RUN-031, REQ-RUN-032, REQ-RUN-033, REQ-RUN-034, REQ-RUN-035 |

### REQ-RUN-016 – Run in topological order
- Level: low-2   Subject: TaskRuntime
- Group: EX
- Text: When a workflow graph is run, the Pipeline runner shall run its transforms and master nodes in the order of REQ-WFM-166 and REQ-WFM-167, each reading its input data nodes and writing its output data nodes.
- Rationale: in force: "…in a topological order…"; changed so that the run uses the one order with its tie rule (FR-65, HR-002); the acceptance criterion in force is kept
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a graph with three transforms runs in an order that respects its edges and the output nodes hold the results (exact, in force); and the run order of two independent transforms follows their positions (exact)
- Verified by: TC-RUN-016, TC-RUN-041
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed (the one order, D-475 (2)); Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

### REQ-RUN-017 – Untrusted does not run
- Level: low-2   Subject: TaskRuntime
- Text: If a workflow graph contains a transform or master node whose status is untrusted, then the Pipeline runner shall refuse to start the run, naming the node and its status.
- Rationale: refines FR-38; SC-09, AC-32
- Parent: FR-38
- Group: EX
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: the marker side effect of an untrusted transform does not happen and the refusal names its ID (exact); after the owner sets it trusted the same graph runs
- Verified by: TC-RUN-017
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-RUN-018 – Master node runs like a transform
- Level: low-2   Subject: TaskRuntime
- Text: When a workflow graph contains a master node, the Pipeline runner shall run it once, at its place in the topological order, as it runs a transform.
- Rationale: refines FR-37; the owner decided at review (2026-11-07): a master node is a special case of a transform and is treated the same; repeating it up to its stop criterion (debates, FR-39) is a later goal
- Parent: FR-37
- Group: EX
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a master node between two data nodes runs once after its input data nodes are written and its output data node holds the result (exact); a master node with status untrusted is refused as in REQ-RUN-017
- Verified by: TC-RUN-018
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; rewritten at review (2026-11-07): was "refuse a run with a master node"

### REQ-RUN-019 – Failed node stops the run
- Level: low-2   Subject: TaskRuntime
- Text: If a transform or master node fails during a run, then the Pipeline runner shall stop the run and name the failed node in the run result.
- Rationale: refines FR-37; unhappy path of REQ-RUN-016 found at review (2026-11-07), added at the owner's answer; nodes after the failed one must not run on missing data
- Parent: FR-37
- Group: EX
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: with the second of three transforms failing, the third does not run and the result names the second (exact)
- Verified by: TC-RUN-019
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new at review

### REQ-RUN-030 – Stage gets inputs, outputs and settings
- Level: low-2   Subject: TaskRuntime
- Text: When a transform or master node is run as a Stage, the Pipeline runner shall hand it the values of its input data nodes by name, the values of its output data nodes by name and the settings object of its settings node.
- Rationale: refines FR-37; D-248: a transform sees its input, output and settings nodes; the name of an input or output is the `as` field of its edge, else the data node ID; the settings node is the input data node whose edge carries `role: settings`, `{}` when there is none
- Parent: FR-37
- Group: ST
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a Stage with two inputs (one renamed by the edge field `as`), one output and a settings node receives exactly those three objects (exact)
- Verified by: TC-RUN-030
- Status: Approved
- History: G-V2.CONVERT A-124 (owner approval 2026-11-15, D-249), new; taken in unchanged by G-V4.GRAPHAPI.RUN (group RN) and approved with it; Status set at its merge 2026-11-28

### REQ-RUN-031 – Per-output writes
- Level: low-2   Subject: TaskRuntime
- Text: When a Stage returns an object with an `outputs` entry, the Pipeline runner shall write each value to the output data node of that name, and otherwise shall write the one result to every output data node.
- Rationale: refines FR-37; D-248 C and A-124 R3; an object with other keys besides `outputs` is an ordinary value; an unknown output name fails the node (REQ-RUN-019)
- Parent: FR-37
- Group: ST
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a Stage with two outputs gets two different values written; a Stage returning a plain value writes it to both; an unknown output name fails the node and the run result names it (exact)
- Verified by: TC-RUN-031
- Status: Approved
- History: G-V2.CONVERT A-124 (owner approval 2026-11-15, D-249), new; taken in unchanged by G-V4.GRAPHAPI.RUN (group RN) and approved with it; Status set at its merge 2026-11-28

### REQ-RUN-032 – Plain callables unchanged
- Level: low-2   Subject: TaskRuntime
- Text: While a callable is not a Stage, the Pipeline runner shall call it with the values of its input data nodes by data node ID and write its result to every output data node.
- Rationale: refines FR-37; A-124 R1: the new call is additive, REQ-RUN-016 to 019 keep their verified behaviour
- Parent: FR-37
- Group: ST
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: TC-RUN-016 to TC-RUN-019 give the same results with the new code, and a plain function runs next to a Stage in one graph (exact)
- Verified by: TC-RUN-032
- Status: Approved
- History: G-V2.CONVERT A-124 (owner approval 2026-11-15, D-249), new; taken in unchanged by G-V4.GRAPHAPI.RUN (group RN) and approved with it; Status set at its merge 2026-11-28

### REQ-RUN-033 – Broken wiring refused before any node ran
- Level: low-2   Subject: TaskRuntime
- Text: If a transform has more than one settings edge, or two of its output data nodes have the same name, then the Pipeline runner shall refuse the run before any node ran and name the transform.
- Rationale: refines FR-37; A-124 R4: a name that is not unique cannot be handed over; the check is made with the graph, like REQ-RUN-017
- Parent: FR-37
- Group: ST
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: nothing ran and the refusal names the transform (exact), with an accepted twin that runs
- Verified by: TC-RUN-033
- Status: Approved
- History: G-V2.CONVERT A-124 (owner approval 2026-11-15, D-249), new; taken in unchanged by G-V4.GRAPHAPI.RUN (group RN) and approved with it; Status set at its merge 2026-11-28

### REQ-RUN-034 – Start values of data nodes
- Level: low-2   Subject: TaskRuntime
- Text: When a Stage is about to run, the Pipeline runner shall give each data node it reads or writes the value of the run, else the value the Stage's prepare function gave for it, else the value of the graph node, else nothing.
- Rationale: refines FR-37; D-250: the usual start values come from the run, some transforms need their own (an empty store, a counter, a default input); the caller always wins so replays and checks can override; prepare runs once, right before its Stage, and sees the arguments as they stand without its help
- Parent: FR-37
- Group: ST
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: with a graph value, a prepare value and a run value for one node, the Stage gets the run value; without the run value the prepare value; without both the graph value; without any, nothing (exact)
- Verified by: TC-RUN-034
- Status: Approved
- History: G-V2.CONVERT A-124 (owner decision 2026-11-15, D-250), new; taken in unchanged by G-V4.GRAPHAPI.RUN (group RN) and approved with it; Status set at its merge 2026-11-28

### REQ-RUN-035 – Order edge
- Level: low-2   Subject: TaskRuntime
- Text: Where an input edge of a transform carries the role order, the Pipeline runner shall run the transform after the node that writes that data node and shall not hand that data node to the transform.
- Rationale: refines FR-37; D-251 (owner chose option A): the old runner runs pipeline steps in the order of the pipeline, a graph orders independent nodes by what they read; an artificial dependency through a data node keeps the old order (A-123 P4) without the function seeing it
- Parent: FR-37
- Group: ST
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a transform with an order edge runs after the writer of that data node, which it would not without the edge, and its inputs hold no entry for it (exact)
- Verified by: TC-RUN-035
- Status: Approved
- History: G-V2.CONVERT A-124 addition (owner decision 2026-11-16, D-251), new; taken in unchanged by G-V4.GRAPHAPI.RUN (group RN) and approved with it; Status set at its merge 2026-11-28

## Iteration 4 (goal G-V4.GRAPHAPI.RULES, one rule set for graphs; moved at the merge 2026-11-22)
Requirements of the subgoal G-V4.GRAPHAPI.RULES (goal record `specs/mia/goals/G-V4.GRAPHAPI.RULES/`: plan, test requirements TR-RULES-001 to 009, verification report). Verified 2026-11-22 (verdict ticked by the owner); Verify findings decided in D-461: V-1 fixed (`f478e040`), V-2 corrected in the contract (A-185), V-4 accepted as stated, V-3, V-6, V-7 noted. The rule set is offered through IF-301 v4 (`contracts/IF-301-graph-tables.md`, A-170, A-185).

Terms (kind, rule report, run check, unsupplied input): see the section "Terms of G-V4.GRAPHAPI.RULES" in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`.

## Groups of G-V4.GRAPHAPI.RULES
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 5 | RR | The run: refused before the first step, every part named, trust after (FR-64, HR-003, HR-006) | REQ-RUN-036, REQ-RUN-037, REQ-RUN-038, REQ-RUN-039 |

### REQ-RUN-036 – Run check before the first step
- Level: low-2   Subject: TaskRuntime
- Group: RR
- Text: When a graph is run, the Pipeline runner shall ask the run check of IF-301 with the given values before the first step runs, and run no step when it answers refused.
- Rationale: refines HR-003 and FR-64 "before any step has run"; today the runner refuses only a missing end and a cycle (REQ-RUN-016, `graph_run.py`)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: for each refusal reason of HR-006 (cycle, two writers, missing step, two identical connections, unsupplied input, context graph, unknown kind) the run ends `refused` and the marker function of every step was called 0 times (exact)
- Binding: fixed
- Verified by: TC-RUN-036
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: prototype round 04, CP19); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

### REQ-RUN-037 – A refused run names every part
- Level: low-2   Subject: TaskRuntime
- Group: RR
- Text: If the run check answers refused, then the Pipeline runner shall end the run refused, naming the parts of every item in the check's order and keeping repeated IDs.
- Rationale: refines HR-003 and OC-2 "each broken part is named"; repeats are kept so a cycle keeps its first step at the end, as today (the scratch run of 2026-11-22 lost it when repeats were removed: three unit checks of `tests/test_graph_run_findings.py` failed)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the graph `wf-cycle` is refused naming `D1, T1, D2, T2, D1`; the graph with the missing end `X8` names the connection `X8>T1`; the converted `chat` skill without values names `input.text` (exact)
- Binding: fixed
- Verified by: TC-RUN-037
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: prototype round 04, CP19; scratch run 2026-11-22); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

### REQ-RUN-038 – Trust after the run check
- Level: low-2   Subject: TaskRuntime
- Group: RR
- Text: While the run check answers ready, the Pipeline runner shall check the trust of the steps as REQ-RUN-017 says.
- Rationale: refines HR-003; D-416 (3): a graph that breaks the rules is refused whatever its trust; trust per step is G-V4.GRAPHAPI.CODE
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph with a cycle and an untrusted transform is refused naming the cycle, without the trust status; the same graph without the cycle is refused naming the untrusted transform and its status (exact)
- Binding: fixed
- Verified by: TC-RUN-038
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: D-416 (3)); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

### REQ-RUN-039 – Inputs a prepare function may give
- Level: low-2   Subject: TaskRuntime
- Group: RR
- Text: When the Pipeline runner asks the run check, it shall count every input of a step whose function has a prepare function as a given value.
- Rationale: refines HR-003 and keeps REQ-RUN-034 (D-250) as it is: a prepare function may give a default input, which the run check cannot see in the graph, and "else nothing" stays for such an input. Without this the protected TC-RUN-034 is refused in two cases (scratch run 2026-11-22); with it every protected run test passes unchanged. It narrows FR-64 a little (a prepare function that gives nothing leaves the input empty instead of refused); chosen by the owner (D-418 (1))
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the TC-RUN-034 graph (`DB` read by a Stage `T` with a prepare function, no value anywhere) runs; the same graph with a plain function for `T` is refused naming `DB` and `T` is not called (exact)
- Binding: fixed
- Verified by: TC-RUN-039
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: scratch run 2026-11-22 of the protected run tests with the run check in front; owner's choice D-418 (1)); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge"). Accepted as stated (Verify V-4, D-461): an input of a Stage with a prepare function makes its data step given for the whole run.

## Iteration 4 (goal G-V4.GRAPHAPI.RUN, the stored graph as one graph for the order, the rules and the run; moved at the merge 2026-11-28)
Requirements of the subgoal G-V4.GRAPHAPI.RUN (goal record `specs/mia/goals/G-V4.GRAPHAPI.RUN/`: plan, test requirements TR-RUN-001 to 012, verification report). Verified 2026-11-28 (both boxes ticked by the owner, the first Verify and the re-verify); Verify findings: V-1 closed (tag set), V-2 by A-192, V-3 fixed (`6895ad44`, D-492), V-4 deferred as TD-99, V-5 closed (REQ-RUN-048 Approved, TD-96 to TD-98 signed off), V-6 accepted as known (D-494). The texts are those of the goal file with the approved changes in force (A-188 to A-192, the plan gate); the Status lines stay Approved until the owner sets Verified. Terms (loaded graph, stored-graph path, graph of a skill, run record): see the section "Terms of G-V4.GRAPHAPI.RUN" in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`. The run record's fields `graph` and `graph_version` (REQ-RUN-044) are written into N-2.4.3's run log.

## Groups of G-V4.GRAPHAPI.RUN
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 4 | RN | The run reads the loaded graph, one step at a time (FR-65, HR-001, HR-002, HR-003) | REQ-RUN-040, REQ-RUN-041, REQ-RUN-047 (A-190) (and REQ-RUN-030 to 035 taken in unchanged, below) |
| 5 | SP | A skill runs from its stored graph, and its run record says which (HR-004) | REQ-RUN-042, REQ-RUN-043, REQ-RUN-044, REQ-RUN-045, REQ-RUN-046 (A-190), REQ-RUN-048 (A-191) |

REQ-RUN-016 (group OR, changed) is replaced in place above; REQ-RUN-030 to 035 (group RN) are taken in unchanged, their Status set to Approved.

### REQ-RUN-040 – One step at a time
- Level: low-2   Subject: TaskRuntime
- Group: RN
- Text: While a graph is running, the Pipeline runner shall start a step only after the step before it in the order has finished.
- Rationale: refines FR-65 "no two steps run at the same time"; the items of a map step with `workers` above 1 run in parallel inside that one step and are not steps of the graph (high-level spec, key decisions)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: in a run of a graph with four independent transforms whose functions record their start and end times and sleep 0.05 s, every start is after the end of the step before in the order (exact)
- Verified by: TC-RUN-042
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-RUN-041 – The run reads the loaded graph
- Level: low-2   Subject: TaskRuntime
- Group: RN
- Text: When a graph is run, the Pipeline runner shall take the types of the steps and the roles and names of the connections from the graph that `load` gives for it.
- Rationale: refines HR-001: `_kinds`, the `reads` map, `_given` and the edge scans of `graph_run.py` go; the run sees what the order and the rules see
- Parent: HR-001
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: `graph_run.py` reads steps and connections only through a loaded graph; no list of `graph["nodes"]` or `graph["edges"]` is scanned in it (inspection); TC-RUN-016 to 019 and 030 to 039 stay green unchanged (exact)
- Verified by: TC-RUN-043
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-RUN-047 – The graph run stands on its own
- Level: low-2   Subject: TaskRuntime
- Group: RN
- Text: The modules of the graph run (`graph_run.py`), of the graph rule set (`graph_rule_set.py`) and of the graph tables (`graph_tables.py`, `graph_rules.py`) shall import only the Python standard library, networkx, jsonschema, referencing and each other.
- Rationale: the owner wants the graph runner re-usable outside MIA as a module boundary only (D-485): the files can be copied out later; no package and no command line of their own. The order of steps (`order_of`) moves into the rule set for it; `graph_model.order_of` stays the same function for its callers. Changed by A-229 (D-653): the context rules of IF-301 v6 check a step against its category with `check_record` and read the header with the functions of the record guard (`header_parts`, `budget_ok`, `category_schemas`), so the guard and the rule report cannot disagree (D-633); the boundary grows by the graph tables and their two existing libraries
- Parent: HR-001
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: the import statements of `graph_run.py`, `graph_rule_set.py`, `graph_tables.py` and `graph_rules.py`, read with Python's `ast`, name only modules of `sys.stdlib_module_names`, `networkx`, `jsonschema`, `referencing` and these four (exact)
- Verified by: TC-RUN-049
- Status: Approved
- History: G-V4.GRAPHAPI.RUN T-03, 2026-11-27, new by amendment A-190 (D-485, owner's word in the questionnaire); Approved confirmed in Emacs on 2026-11-27; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified. G-V4.CONTEXT T-02, 2026-11-29, text and criterion changed by A-229 (D-653)

REQ-RUN-030 to REQ-RUN-035 (Stage gets inputs, outputs and settings; per-output writes; plain callables unchanged; broken wiring refused before any node ran; start values; order edge) are taken in **unchanged** from G-V2 (Draft there, built and checked by TC-RUN-030 to 035) for approval with this group: they state what the run does with the loaded graph's roles and names (HR-003, OC-3). Their texts stay in `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md`; only their status changes, at the merge, to Approved.

### REQ-RUN-042 – A skill with a stored graph runs from it
- Level: low-2   Subject: TaskRuntime
- Group: SP
- Text: When a skill runs whose graph is in the store, the Pipeline runner shall run the newest version of that graph, loaded by IF-301, with the step functions of the toolbox.
- Rationale: refines HR-004 and OC-1, OC-4: the path from storage to a run is RUN's (D-473 (1)); the graph of a skill is named `<pipeline name>@<pipeline version>`, as the converted graphs are today
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the converted graph of verify_claim saved through CORE's save path into a throw-away store, a run of verify_claim on scripted replies reads that graph (the read is recorded) and gives the answer of the in-memory converted run (exact)
- Verified by: TC-RUN-044
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Relaxed and Target lines at the merge 2026-11-28 (TD-96, TD-99, signed off); `Relaxed: TD-96` and its Target removed at the merge 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION, TD-96, TD-99 done: REQ-RUN-062 to 064; Text and criterion unchanged)
### REQ-RUN-043 – Without a stored graph, as before
- Level: low-2   Subject: TaskRuntime
- Group: SP
- Text: While a skill has no graph in the store, the Pipeline runner shall run it as before this change.
- Rationale: MIGRATION imports the skills later (D-473 (1)); until then nothing changes for a skill without a stored graph; SWITCH removes the old runner (D-474)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with an empty store, a run of each of the six skills on scripted replies gives the same model calls and answer as at `goal/v4` (exact)
- Verified by: TC-RUN-045
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-RUN-044 – The run record names the graph and its version
- Level: low-2   Subject: TaskRuntime
- Group: SP
- Text: When a skill runs from its stored graph, the Pipeline runner shall write the graph ID and the version that ran into the fields `graph` and `graph_version` of the run record.
- Rationale: refines HR-004 (owner, D-475 (3)); MIGRATION's OC-3 ("says which graph and version it used") and CODE's FR-67 (the version that ran) use it; a run without a stored graph writes neither field
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the run of TC-RUN-044 with the graph saved twice (versions 1 and 2) has a run record with `graph` = `verify.single@1` and `graph_version` = 2; a run with an empty store has neither field (exact)
- Verified by: TC-RUN-046
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-RUN-045 – A stored graph that cannot run is refused, named
- Level: low-2   Subject: TaskRuntime
- Group: SP
- Text: If the stored graph of a skill is refused by the run check, then the Pipeline runner shall end the run refused, name the graph ID and its version and run no step.
- Rationale: a stored graph may have been changed in the editor since it was imported; it is refused like any graph (REQ-RUN-036, 037) and the owner learns which graph and version
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a stored version 2 of the graph of verify_claim that has a cycle, the run ends `refused` naming `cycle`, `verify.single@1` and version 2, and the marker of every step was called 0 times (exact)
- Verified by: TC-RUN-047
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-RUN-046 – The answer of a run from the stored graph
- Level: low-2   Subject: TaskRuntime
- Group: SP
- Text: When a skill runs from its stored graph, the Pipeline runner shall give as the answer the value of the data step that the skill's pipeline names as its result.
- Rationale: the stored form names no answer step, and not every step gives an answer (owner, D-485); the pipeline of the library names its result, as for the in-memory converted run (`skill_converter.run_converted`), so the answer of research is `var.answer#2`, not one of its other data steps that no step reads. The run still runs the stored graph only; the pipeline is converted in memory for this name alone
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: for each of the six skills saved into a throw-away store, the answer of the run from the stored graph on the scripted replies equals the answer recorded for the old runner by the oracle of TR-RUN-002 (0 differences)
- Verified by: TC-RUN-048
- Status: Approved
- History: G-V4.GRAPHAPI.RUN T-03, 2026-11-27, new by amendment A-190 (D-485, owner's word in the questionnaire); Approved confirmed in Emacs on 2026-11-27; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Relaxed and Target lines at the merge 2026-11-28 (TD-97, signed off); `Relaxed: TD-97` and its Target removed at the merge 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION, TD-97 done: REQ-RUN-062 to 064; Text and criterion unchanged)
### REQ-RUN-048 – A variant run does not use the stored graph
- Level: low-2   Subject: TaskRuntime
- Group: SP
- Text: When a skill runs with a pipeline given by the caller, the Pipeline runner shall run that pipeline as before this change, without reading the store.
- Rationale: a variant (`Core.run(..., pipeline=...)`, as the eval harness and the evidence tests use it) is not the skill's graph, so the skill's stored graph does not stand for it; the code of T-03 already does so (`core.py` `run`), and no requirement said it (implementation log, "Unspecified behavior", row 1; owner D-488). How variants run once stored graphs are the only path is for G-V4.GRAPHAPI.SWITCH
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the skill's graph saved in a throw-away store, a run with a variant pipeline reads the store 0 times, its run record has no `graph` field, and its model calls and answer equal those of the same variant without a store (0 differences)
- Verified by: TC-RUN-050
- Status: Approved
- History: G-V4.GRAPHAPI.RUN before Verify, 2026-11-28, new by amendment A-191 (D-488, owner's questionnaire); Approved confirmed in Emacs on 2026-11-28; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

## Iteration 5 (goal G-V4.TINY, `/tiny!`: a third, small model for chat and light tasks; moved at the merge 2026-11-29)
Requirements of the subgoal G-V4.TINY (goal record `specs/mia/goals/G-V4.TINY/`: plan, test requirements TR-TINY-001 to 005, verification report). Verified 2026-11-29 (box ticked by the owner); Verify notes decided in D-814: N-1 open as an accepted deviation (FB-12, the memory_write run record names the profile `light` in tiny mode), N-2 by A-282 (REQ-RUN-050, below), N-3 by this move, N-4 the preflight stays strict (noted at Deploy), N-5 nothing. The texts are those of the goal file (A-280, A-281 installed) with A-282 in force. Decisions D-810 to D-814; model pin MP-tiny in `eval-spec.md`. All eleven are `Binding: fixed`.

## Groups of G-V4.TINY
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 6 | TY | The tiny profile and the command: own keys, switch, back, not configured, listed with confirmation, header, pulled at start, named in the run record (FB-10) | REQ-RUN-050 (A-282), REQ-RUN-051, REQ-RUN-052, REQ-RUN-053, REQ-RUN-054, REQ-RUN-055, REQ-RUN-056, REQ-RUN-057 |
| 7 | TM | Which tasks follow tiny mode: chat-following tasks and memory_write use it, skills keep their pins (FB-10) | REQ-RUN-058, REQ-RUN-059, REQ-RUN-060 |

### REQ-RUN-050 – The tiny model from its own keys
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: Where `version_tiny` is configured, the Pipeline runner shall offer a model profile `tiny` with the model `version_tiny` and the options `llm_options_tiny`. `tiny` is a valid `default_profile`, like `light`: MIA then starts on the tiny model, and nothing is unloaded (A-282).
- Rationale: FB-10 decision (3); `version_light` is the pin MP-light and must not be reused (handover 2026-11-29). The options go to the model server as written (plus `num_thread` from `cpu_threads`, as for the other profiles), so `"num_gpu": 0` keeps the model on the CPU.
- Parent: REQ-WFX-003, FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: with `version_tiny="tiny:3b"`, `llm_options_tiny={"num_ctx": 4096, "num_gpu": 0}` and `cpu_threads=4`, the profile `tiny` is (`tiny:3b`, {`num_ctx`: 4096, `num_gpu`: 0, `num_thread`: 4}) and the profile `light` is unchanged (exact); with `default_profile="tiny"` MIA starts with the model `tiny:3b` and the profile `tiny` (exact, A-282)
- Verified by: TC-RUN-052, `tests/test_tiny_profile_edges.py::test_tiny_can_be_the_default_profile` (A-282)
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified. 2026-11-29 tightened at the merge by A-282 (D-814 (2), approved by the owner): `tiny` as `default_profile`, one sentence and one acceptance line, the check `test_tiny_can_be_the_default_profile`.

### REQ-RUN-051 – Switch to the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: When a user sends `/tiny!` and confirms, the Pipeline runner shall switch the model of all users to the tiny model and unload the model used before.
- Rationale: FB-10 decision (1); same behaviour as `/light!` (REQ-RUN-002, D-118 (2))
- Parent: REQ-RUN-002, FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: from the full profile, `/tiny!` gives the answer `Switched to tiny model (tiny:3b).`, the current model is `tiny:3b`, and exactly one unload (`generate(model="big:26b", keep_alive=0)`) was sent (exact)
- Verified by: TC-RUN-053
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-052 – Back from the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: When the tiny model is active and a user sends `/light!` or `/full!` and confirms, the Pipeline runner shall switch to that model and unload the tiny model.
- Rationale: FB-10 OC-2; the owner asked for `/light!` or `/full!` as the way back
- Parent: REQ-RUN-002, FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: from tiny, `/light!` makes `small:12b` current and sends one unload of `tiny:3b`; from tiny, `/full!` makes `big:26b` current and sends one unload of `tiny:3b` (exact)
- Verified by: TC-RUN-053
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-053 – No tiny model configured
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: If a user sends `/tiny!` and no `version_tiny` is configured, then the Pipeline runner shall keep the current model and answer that no tiny model is configured.
- Rationale: the keys are optional (D-810 (4)); same answer form as `/light!` without `version_light`
- Parent: REQ-RUN-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: answer `No tiny model configured!`, the current model unchanged, no unload sent (exact)
- Verified by: TC-RUN-054
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-054 – `/tiny!` listed and confirmed
- Level: low-2   Subject: ConversationCore
- Group: TY
- Text: The ConversationCore shall list `/tiny!` among its commands with a description and with confirmation required.
- Rationale: D-810 (4): confirmation as for `/light!` (REQ-RUN-002, D-128 F5); the page's confirmation is generic over the list (`sendConfirmed`, `tests/js/confirm.test.mjs`)
- Parent: REQ-RUN-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the command list holds exactly one `/tiny!` entry, `confirm` true, a description of at least one word (exact)
- Verified by: TC-RUN-055
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-055 – The header names the tiny model
- Level: low-2   Subject: ConversationCore
- Group: TY
- Text: While the tiny model is active, the ConversationCore shall name the tiny model and the profile `tiny` in the chat status.
- Rationale: D-810 (4); the header shows `model` of the chat status (`ui/REQUIREMENTS_CHAT.md` line 75, 179)
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: after `/tiny!`, `chat_status` has `model` = `version_tiny` and `profile` = `tiny` (exact)
- Verified by: TC-RUN-056
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-056 – Pulled at start
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: When MIA starts with `ollama_pull` on and `version_tiny` configured, the Pipeline runner shall pull the tiny model if the model server does not have it.
- Rationale: D-810 (4), pulled at start like `version` and `version_light`
- Parent: FB-10
- Priority: Should
- Verification method: Test
- Acceptance criterion: with a fake server holding only `big:26b`, start pulls `small:12b` and `tiny:3b`; without `version_tiny` it pulls only `small:12b` (exact)
- Verified by: TC-RUN-057
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-057 – The run record names the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TY
- Text: Where `version_tiny` is configured, the Pipeline runner shall list the tiny model with its digest in the environment of every run record.
- Rationale: a run on the tiny model must be traceable to its pin (13d run environment, `web_app._run_environment`, today `version` and `version_light`)
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: the model names asked for digests are `version`, `version_light` and `version_tiny`, in this order, each once (exact)
- Verified by: TC-RUN-057
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-058 – Chat-following tasks use the tiny model
- Level: low-2   Subject: TaskRuntime
- Group: TM
- Text: While the tiny model is active, the Pipeline runner shall run the chat turns, the time update and the spoken expression lines without their own `expression_model` on the tiny model with its options.
- Rationale: D-810 (2); these follow the current model today (`comm.version`, `comm.llm_options`)
- Parent: FB-10
- Priority: Must
- Verification method: Test, Inspection
- Acceptance criterion: after `/tiny!`, a chat turn is sent with model `tiny:3b` and the `tiny` options (exact); the expression and time-update call sites read the current model (inspection in Verify)
- Verified by: TC-RUN-058
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-059 – memory_write follows tiny mode
- Level: low-2   Subject: TaskRuntime
- Group: TM
- Text: While the tiny model is active, the Pipeline runner shall run the skill memory_write on the tiny model with its options.
- Rationale: D-810 (2): memory_write runs after every chat turn; on its pinned light model it would load gemma4:12b back onto the GPU after each message. Its quality on MP-tiny is informative only (D-810 (5)).
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: in tiny mode the model call of memory_write names `tiny:3b` and its options carry `num_gpu` 0 of `llm_options_tiny`; in light and in full mode it names `small:12b` as before (exact) (D-811 (1))
- Verified by: TC-RUN-059
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

### REQ-RUN-060 – Skills keep their pinned models
- Level: low-2   Subject: TaskRuntime
- Group: TM
- Text: While the tiny model is active, the Pipeline runner shall run every skill other than memory_write on the model of the profile the skill names.
- Rationale: FB-10 "the skills keep their pinned models"; their eval criteria are measured on MP-light. Includes the digest of a skill run (`skill_digest.py`, profile light).
- Parent: FB-10
- Priority: Must
- Verification method: Test
- Acceptance criterion: in tiny mode the first model call of the skill summarize (profile light) names `small:12b` (exact)
- Verified by: TC-RUN-060
- Binding: fixed
- Status: Approved
- History: Approved in batch in Emacs on 2026-11-29; verified (G-V4.TINY verification report, box ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.TINY/requirements.md` at the merge; the Status stays as approved until the owner sets Verified.

## Iteration 4 (goal G-V4.GRAPHSTORE.MIGRATION, skills run from their stored graph in the app; moved at the merge 2026-12-01)
Requirements of the subgoal G-V4.GRAPHSTORE.MIGRATION (goal record `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/`). REQ-RUN-065 was REQ-RUN-060 in the goal file; it was renumbered because G-V4.TINY's REQ-RUN-060 is in this file (D-582, A-246). Terms: see the section "Terms of G-V4.GRAPHSTORE.MIGRATION" in `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`. Status as in the goal file until the owner sets Verified.

## Groups of G-V4.GRAPHSTORE.MIGRATION (N-2.4.1)
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | SW | Skills run from their stored graph in the app, and the run says why not (HR-006, HR-007) | REQ-RUN-065, REQ-RUN-061, REQ-RUN-062, REQ-RUN-063, REQ-RUN-064 |

### REQ-RUN-065 – The app runs skills with the live store
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: When the app starts, the Pipeline runner shall look up the stored graphs of skills in the live graph backend.
- Rationale: refines HR-006; FR-62 in use; today the app builds `Core` without `graph_store=` and only `tools/eval.py` sets one
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the app built on a files store with the imported verify_claim graph runs verify_claim from it on scripted replies; its run record has `graph` `verify.single@1` and `graph_version` 1 (exact)
- Verified by: TC-RUN-065
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; renumbered from REQ-RUN-060 (D-582, A-246); Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-RUN-061 – A run without a stored graph says so
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: When a skill runs without a stored graph, the Pipeline runner shall write into the run record the field `graph_unused` with the reason `none_stored`, or `variant` for a run of a given pipeline.
- Rationale: refines HR-006; FR-62 ("given a skill that has no stored graph yet, then it runs as before and the run says so"); additive, as RUN's two fields
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a run of chat with an empty store has `graph_unused` `{"reason": "none_stored"}` and no `graph`; a variant run (REQ-RUN-048) has `{"reason": "variant"}`; a run from a stored graph has no `graph_unused` (exact)
- Verified by: TC-RUN-061
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-RUN-062 – A stored graph that is not used is named (TD-96)
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: When a skill with a stored graph runs on another path, the Pipeline runner shall write `graph_unused` with the reason, the graph ID and the version.
- Rationale: refines HR-006; settles TD-96 (owner D-561 (4), direction D-562 (5)): such a run is recorded, not refused, so the run path stays as today
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a stored graph with an `ask_user` step run with `ask` (reasons `ask_user` while `ask` is given, `not_convertible` for a pipeline that no longer converts) gives `graph_unused` `{"reason": "ask_user", "graph": <id>, "version": 1}`; a skill whose pipeline no longer converts gives `{"reason": "not_convertible", ...}` (exact)
- Verified by: TC-RUN-062
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-RUN-063 – A store error does not stop the skill (TD-99)
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: If the lookup of a skill's graph meets an error of the store other than `not_found` (a storage error, or any other error such as a lost database connection), then the Pipeline runner shall run the skill without its stored graph and record the reason `store_error`.
- Rationale: refines HR-006; settles TD-99 (owner D-561 (4), direction D-562 (5)): an unreachable store must not stop every skill once the app has the live store (REQ-RUN-065)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store whose `graph_versions` raises `StorageError("unavailable")` gives a finished run of verify_claim on scripted replies with `graph_unused` `{"reason": "store_error", "detail": "unavailable"}` (the error's code); one that raises `ConnectionError` gives the same with `detail` `unavailable`; an error of the library's lookup of the skill's pipeline (not of the store) still raises and is not recorded as `store_error` (A-245); the TD-99 pin of RUN's unit test changes with it (exact)
- Verified by: TC-RUN-063
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-3), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-RUN-064 – A stored graph without its answer step is refused (TD-97)
- Level: low-2   Subject: TaskRuntime
- Group: SW
- Text: If a skill's stored graph lacks the skill's answer step, then the Pipeline runner shall end the run `refused` before any model or tool call, naming that step.
- Rationale: refines HR-007; settles TD-97 (owner D-561 (4)); as REQ-RUN-045 does for a broken rule
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the stored verify_claim graph saved without its answer step gives status `refused`, an error naming the step ID, the graph `verify.single@1` and `version 2`, and zero model and tool calls on the scripted model (exact)
- Verified by: TC-RUN-064
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)
