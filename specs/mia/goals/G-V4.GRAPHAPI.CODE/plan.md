# Plan: G-V4.GRAPHAPI.CODE (step trust, the code tool in the sandbox, the trust check before the run)

**Goal:** `specs/mia/goals/G-V4.GRAPHAPI.CODE/goal.md`   **Requirements:** `requirements.md` of this folder (REQ-CODE-001 to 020; all Approved 2026-12-29)   **High-level spec:** `high-level-spec.md` (HR-001 to HR-006)   **Checks:** `test-spec.md` (TC-CODE-001 to 020, contract rows, SMOKE-CODE-001), `test-requirements.md` (TR-CODE-001 to 006, Draft)

Line of work `goal/v4.graphapi.code` (worktree `.claude/worktrees/goal-v4-code`), merges into `goal/v4`; supervised. Six tasks. No new dependency. After BUILDER, before SWITCH (CODE uses the run record's `graph` and `graph_version` of RUN).

## Deployment and feedback (M51)
- Environment for the current-state deployment: none of its own. CODE adds one action to the graph page and routes of IF-104 v5; the page of the stack shows them after the usual refresh of the living MVP. The code tool needs bubblewrap on the owner's host (DEP-2); `sandbox.available` decides (OC-4).
- Deploy command: the one of the stack (`deploy/`), unchanged; SMOKE-CODE-001 runs on the owner's host in Deploy (trust the code tool and a step "double the input", run, then a step that reads `/etc/passwd`).
- Feedback slices: none; the owner tries the page action and a code step after T-05 on the living MVP; findings become tasks or amendments.
- Living prototype (M46): none for CODE (`specs/mia/goals/G-V4/prototype/status.md` covers the graph page).
- Source of each fact (P26): `requirements.md` of this folder; the generated block of `specs/mia/architecture.sysml` (`python3 -I tools/gen_node_requirements_model.py .`, already run at Plan step 2).

## Before the first task (the owner)
1. Amendments A-260, A-262 to A-268 are installed (2026-12-29). Open: tick the joint-amendment agreement of EDIT, REPLAY and CONTEXT for IF-104 v4 and IF-203 v6 (parent `goal.md`), review TR-CODE-001 to 006 (Draft).
2. Decide the new core pin: the changes of T-01 to T-04 are made in a safe worktree of MIA-Kokoro first (D-733); each pin move is the owner's decision (`/home/maldun/prog/Python/MIA-Kokoro`, pin 7cf20eb today).
3. Tag `plan-baseline-code`; tick the plan gate below. Then Implement starts in a fresh session on this branch.
4. Before T-02 (real sandbox runs) and T-06: tell the running sessions (`ListAgents`, "real run, please hold model tests"): no model is used, but the shared host is busy.

## Interfaces fixed by the red tests
- IF-302 v17 table `step_trust` (record `<graph>/<step>`, `{fingerprint | null, by, time}`, versioned, not deletable); IF-203 v6: library `put_step_trust`, `step_trust_history`; Toolbox `fingerprint`, `trust_step`, `untrust_step`, `step_trust`, `step_trust_history`, `changed_since_trusted`, `run_check(graph, sandbox_available=True)` with reasons `malformed_code_step`, `no_sandbox`, `tool_untrusted`, `step_untrusted`; errors `owner_only`, `unknown_step`, `invalid`/`not_code_step`, `not_trusted`. The signatures of `Toolbox` and `WorkflowLibrary` do not change (D-738).
- `Toolbox.seed_code_tool()` puts the entry `code.python`, untrusted (D-740); `Toolbox(..., sandbox=<object with available and run(code, data)>)` (D-741); the stage gives the code text and the other inputs as data (`{"D1": 21}`), a result other than `ok` fails the step.
- `GraphRunner(trust, code_check=None)`; `code_check(graph)` gives the refusals of `run_check`; refusal is `RunResult("refused", [steps in graph order], <reason of the first>, shown)`; `RunResult.code_steps` is `[{step, fingerprint, changed_since_trusted}]` or `None` (D-739).
- IF-104 v5 (A-269, D-744; v4 is CTXQUALITY's create route): routes 16 `POST /api/v2/graphs/<id>/trust-step` and 17 `.../untrust-step`, owner only, Origin guard; `steps[].step_trust` and the real `changed_since_trusted`; `reason` as stored (D-737, A-260).
- Page: `panel.stepActions(step, kind, info, me)` and `api.trustStep(graphId, step)` (D-742).

## State at the red commit
Red by assertion or by missing method (installed suites run in this worktree, 2026-12-29): `tests/acceptance/test_code_step_run.py` (8, no `code_check`), `test_code_step_trust.py` (8, no Toolbox methods, no table), `test_code_tool.py` (3, no `sandbox` option; TC-CODE-012 skips visibly where there is no sandbox), `contract/test_if_203_v6_step_trust.py` (real side 2 of 4), `contract/test_if_302_record_tables.py` (real side 2 of 36), `contract/test_if_104_v4_graph_api.py` (real side 6 of 9), `tests/js/graph-step-trust-page.test.mjs` (2). The mock sides pass. Not pinned by a red test yet: TC-CODE-016 record side and SMOKE-CODE-001 (D-743).

Regression set: after every task the unit suite (`discover -s tests`) and every acceptance script one by one (not in parallel in this worktree), `node --test "tests/js/*.test.mjs"`, and the IF-104 v1 to v3, IF-203 v1 to v5 suites; green except the CODE checks of later tasks and the known reds of the line. `trace_check.py` shows only the warnings "REQ-CODE-nnn in architecture.sysml but not in requirements.md" until the merge.

## Tasks
| Task | Implements | Green when | Depends on |
|---|---|---|---|
| T-01 Step trust records and services | REQ-CODE-001 to 004, 014, 019 | TC-CODE-001 to 004, 014, 019; TC-IF-203-023, 024 (real); TC-IF-302-016, 017 (real) | red tests installed |
| T-02 The code tool in the sandbox | REQ-CODE-010 to 013 | TC-CODE-010 to 013 | T-01 |
| T-03 The check before the run and the run record | REQ-CODE-005 to 009, 015, 016 | TC-CODE-005 to 009, 015, 016 (runner and record side); TC-IF-203-025 (real) | T-01, T-02 |
| T-04 The trust route, the mark and the stored reason | REQ-CODE-002 (route), 014, 017, 020 | TC-IF-104-039 to 041 (real), TC-CODE-017, 020 | T-01 |
| T-05 The page action | REQ-CODE-018 | TC-CODE-018 | T-04 |
| T-06 Red-team cases, smoke, closing the findings | THR-013 (RT-035 to 040), TD-95 | the map RT-035 to 040 to its checks all green; SMOKE-CODE-001 on the owner's host | T-03 to T-05 |

### T-01: Step trust records and services
- Implements: REQ-CODE-001, 002, 003, 004, 014, 019
- Tests to turn green: TC-CODE-001 to 004, 014, 019 (`tests/acceptance/test_code_step_trust.py`, files and PostgreSQL); the real side of TC-IF-203-023, 024 and TC-IF-302-016, 017
- Touches (MIA-Kokoro, safe worktree first): `toolbox.py` (the methods, owner rule beside `:420-425`), `workflow_library.py` (`put_step_trust`, `step_trust_history`), the core record tables (`core_tables_constants.py:14-26` or the MIA `record_tables.py:20` merge: table `step_trust`, versioned, not deletable); new unit tests
- Must not touch: protected material; the constructor and options of `Toolbox` and `WorkflowLibrary` (pinned by `test_kokoro_parent_behaviour.py` and `test_core_characterization.py`); `graph_store_transfer.py` (a whole-store move copies every table already, D-725)
- Demonstrator after this task: in a REPL, `toolbox.trust_step(graph, "C1", "anna")` then `step_trust_history("g1", "C1")` shows the record; the mark flips when the code text changes
- Done when: the listed tests green, the regression set holds; each defect of TR-CODE-001/004 (fingerprint over the whole step data, take-back deleting the record, any account may trust) makes its check fail (logged)

### T-02: The code tool in the sandbox
- Implements: REQ-CODE-010 to 013
- Tests to turn green: TC-CODE-010 to 013 (`test_code_tool.py`; TC-CODE-012 on the owner's host)
- Touches (MIA-Kokoro): `toolbox.py` (`sandbox` option, `seed_code_tool`), `converted_run.stages_from_toolbox` (the stage of `code.python`); `sandbox.py` unchanged
- Must not touch: protected material; `sandbox.py`; the AST policy
- Depends on: T-01. Tell the running sessions before the real sandbox cases (open point 4 above)
- Demonstrator after this task: a code step "double the input" run by the stage returns 42 from the real sandbox; a step reading `/etc/passwd` fails
- Done when: the listed tests green; a stage that runs the code text in the MIA process makes TC-CODE-011 and 012 fail (logged)
- Stop and report: a hostile case passes the sandbox's wall (that is THR-005 territory), or the stage needs a permission beyond the plan

### T-03: The check before the run and the run record
- Implements: REQ-CODE-005 to 009, 015, 016
- First (spike, then amendment, D-743): run a stored code graph through `Core` to fix the seam of the record (`code_steps` copied into the run record beside `graph` and `graph_version`, `core.py:517-519`); write the red check of TC-CODE-016 (record side) as an amendment with new numbers from the register before the code
- Tests to turn green: the real side of TC-IF-203-025; `test_code_step_run.py` (TC-CODE-005 runner side, 006 to 009, 013, 015, 016); TC-CODE-016 record side (after the amendment)
- Touches (MIA-Kokoro): `graph_run.py` (`code_check`, `RunResult.code_steps`, beside `:205-251`), `core.py` (record field, the `code_check` handed to the runner), `converted_run`
- Must not touch: protected material; the answers of the run check of IF-301; `RunResult` unpacking in existing tests (the new field has a default)
- Depends on: T-01, T-02
- Demonstrator after this task: a graph with an untrusted code step is refused naming the step; after the owner trusts it and the tool it runs and the run log names the fingerprint
- Done when: the listed tests green with TC-RUN-016 to 019 and 030 to 039 unchanged; each defect "check after the first step", "refusal without the step name", "trusted claim in the graph data believed" fails its check (logged)

### T-04: The trust route, the mark and the stored reason
- Implements: REQ-CODE-002 (route), 014, 017, 020
- Tests to turn green: the real side of TC-IF-104-039 to 041 (`contract/test_if_104_v5_graph_api.py` and `.test.mjs`), TC-CODE-017, 020; TC-IF-104-19 of v2 stays green on its own files
- Touches (MIA-Kokoro): `web/graph_api_v2.py` (routes 16, 17, owner only, Origin guard), `graph_service.steps_of` (`:84-107`: `step_trust`, the real mark, `reason` as stored; the made-up text at `:76` goes: TD-95); MIA `graph_api_v2.py` is a shim
- Must not touch: protected material; routes 1 to 14 beyond the added fields; the v2 and v3 mocks
- Depends on: T-01
- Demonstrator after this task: `POST /api/v2/graphs/g1/trust-step {"step": "C1"}` as the owner gives 200 with the fingerprint; a second account gets `forbidden`
- Done when: the listed tests green, the regression set holds; a route without the Origin guard fails TC-CODE-017 (logged)

### T-05: The page action
- Implements: REQ-CODE-018
- Tests to turn green: `tests/js/graph-step-trust-page.test.mjs` (TC-CODE-018); own unit test of the click handler (D-742)
- Touches (MIA): `graph_app/panel.js` (`stepActions`), `graph_app/api.js` (`trustStep`), `graph_app/viewer.js` (the button and its handler); texts go in as text only (REQ-GA-029)
- Must not touch: protected material; the editor's forms; other panel rows
- Depends on: T-04
- Demonstrator after this task: on the living MVP the owner selects a code step and sees one action; a second account does not
- Done when: the listed tests green, `node --test "tests/js/*.test.mjs"` green

### T-06: Red-team cases, smoke, closing the findings
- Implements: THR-013 mitigations as checked (RT-035 to 040 map to TC-CODE-005, 015+016, 012, 002+017, 009, 013); TD-95 closes at the merge
- Tests: the map of `test-spec.md` all green; SMOKE-CODE-001 (`tests/smoke/smoke_code.py`, written as an amendment after T-04 with the pattern of `smoke_builder.py`, run on the owner's host)
- Touches: the new smoke script (by amendment), `specs/mia/threat-model.md` status lines (people), `implementation-log.md`
- Depends on: T-03 to T-05
- Done when: the map is green, `agent_check.py` shows no THR-013 error, the smoke is green on the owner's host

## Open points before the gate
- TC-CODE-016 record side and SMOKE-CODE-001 are written inside T-03 and T-06 (D-743); say if the owner wants them in Plan first.
- TC-CODE-012 mostly meets the AST policy (4 of 5 cases `rejected`); the wall itself is tested with the policy off in `tests/test_sandbox.py` (D-741).
- Joint-amendment ticks of EDIT, REPLAY and CONTEXT (IF-104 v4, IF-203 v6) are the owner's.
- ID blocks: D-720 to D-749 used to D-743, A-260 to A-269 used to A-269 (A-261 unused, D-738); a new A block is needed for T-03 and T-06.

## At the merge (Commit phase, not a task)
- Move REQ-CODE-001 to 020 into the node files (N-2.3 Workflow management, N-2.4.1 Pipeline runner, N-2.4.2 Tools and sandbox, N-3.1 API and accounts, N-3.2 Graph tables, the Graph app), with REQ-API-027 extended and REQ-API-028 superseded by REQ-CODE-014 (A-260 note); regenerate the model block; close TD-95; update `threat-model.md` status for THR-013.
- The core pin: the owner moves it to the commit with T-01 to T-04 (MIA-Kokoro); this is not an agent action.
- Merge request: no eval changes, no model pin (HR-006: no model step).

## Plan gate
- [X] Plan package approved by the owner: goal, high-level spec, requirements, checks and test code. Date: (open)
