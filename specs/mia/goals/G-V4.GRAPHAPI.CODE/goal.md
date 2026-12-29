# Goal G-V4.GRAPHAPI.CODE – Code in graphs through trusted tools

Proposed 2026-11-20 by the owner (maldun), D-392: G-V4.GRAPHAPI is cut into three smaller subgoals. Agreed 2026-11-20 (D-393). Plan step 0 drafted 2026-11-29 on `goal/v4.graphapi.code` (cut from `goal/v4` at `d3d449bb`, after RUN's merge); the refinements below are drafts until the owner's answers to the step-0 questionnaire (handover `../../handover-2026-11-29-g-v4-code-plan-step0.md`). The top-level requirements are those of the group's spec (`../G-V4.GRAPHAPI/top-level-spec.md`): FR-66 and FR-67.

- Kind: subgoal
- Parent: G-V4.GRAPHAPI
- Statement: A piece of code stored in a graph runs only inside the contained space of a tool the owner has trusted and only from a step whose current code the owner has trusted; a trusted step the owner changes keeps running with a visible "changed since trusted" mark and the run record names what ran; a step that comes from outside starts untrusted.
- Exit criterion: OC-1 to OC-5 below, each decided by the checks named for it in `test-spec.md` (deterministic tests and red-team cases written in Plan steps 3 and 4; no model is needed for any of them)
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.graphapi.code
- Subgoals: –
- Order: after G-V4.BUILDER is closed, before G-V4.GRAPHAPI.SWITCH (owner 2026-12-28, D-757)
- Depends on: G-V4.GRAPHAPI.RUN (merged into `goal/v4`, `1392e5ff`, `e3286ec4`: the loaded graph, the run check before any step, the run record with `graph` and `graph_version`); G-V4.VIEW (merged: the marks `code` and `changed_since_trusted` in IF-104 v2, REQ-API-027, REQ-API-028); G-V4.GRAPHSTORE.CORE and TRANSFER (merged: stored form, whole-store move of every record table)
- Status: Agreed
- Numbers reserved for CODE (main session, 2026-11-29): decisions D-720 to D-749, amendments A-260 to A-269, threat THR-013; RT-, EV-, TD- numbers only if needed, the next free across branches (on 2026-11-29: RT-015, TD-100; no EV- id is in use)
- History: proposed and agreed 2026-11-20 (D-392, D-393); step 0 refined 2026-11-29 (statement, exit criterion, OC-3 to OC-5, scope rows, what is left after RUN, CORE and VIEW)

## Outcome criteria
Technology independent; observable by the owner at this subgoal's boundary (the run, the run record, the marks the graph app shows). OC-1 and OC-2 are kept from 2026-11-20, OC-1 sharpened by the rest of FR-66's outcome; OC-3 to OC-5 are new drafts.

| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a graph with a code step, when the owner runs it while that step or its tool is not trusted, then no step runs and the run ends as refused, naming the step; when the owner has trusted the tool and the step, then the code runs in the contained space of its tool and what it gives back reaches the next steps as data like any other | OC-5 of G-V4.GRAPHAPI (group spec item 66) |
| OC-2 | Given a trusted code step that the owner changes in the editor, when the graph runs again, then the step is still trusted and runs, it is marked as changed since trusted wherever the owner sees the step until the owner trusts it again, and the run record names the version of the step that ran; moving the step or changing its reason text sets no mark | OC-5 of G-V4.GRAPHAPI (group spec item 67) |
| OC-3 | Given a graph with a code step that comes from outside the owner's store, even one that says of itself that it is trusted, when the owner runs it, then it is refused as untrusted, naming the step, until the owner trusts it | OC-5 of G-V4.GRAPHAPI, NFR-3 (group spec item 66, given constraint "trust is set only by the owner") |
| OC-4 | Given a trusted code step whose code tries to reach the network or files outside its space, or runs without end, when it runs, then it cannot reach them, it is stopped, the run ends as failed naming the step, and nothing outside the run has changed; when no contained space is available, the code step is refused instead of run unprotected | OC-5 of G-V4.GRAPHAPI, NFR-3 ("a missing sandbox means the operation is refused, never weakened"; group spec item 66, "in the contained space of its tool") |
| OC-5 | Given an account that is not the owner, when it asks to trust a code step or its tool, then nothing changes and the refusal says that only the owner trusts; the owner's trust is recorded with who gave it and when | OC-5 of G-V4.GRAPHAPI, FR-38 (given constraint of the group spec) |

## What CODE still has to deliver (after RUN, CORE and VIEW)
Checked in the code and the records on 2026-11-29 (`goal/v4` at `d3d449bb`).

| Already there | Where | Still missing (CODE) |
|---|---|---|
| Trust and lifecycle per **toolbox entry** (transform ID), only the owner trusts, an import is untrusted, an untrusted transform blocks the run (REQ-WFM-052 to 055, REQ-RUN-017) | `toolbox.py`, IF-203 v1, `graph_run.py:52` | trust per **code step** with the code it was trusted for (FR-66 "the tool and that step", D-390; which steps: Q-1); the owner-only operation that trusts a step |
| The run check refuses before any step runs (REQ-RUN-036 to 038) | `graph_run.py`, IF-301 v4/v5 | the refusal of a code step whose step trust is missing (OC-1, OC-3), in the same check before any step |
| A step "holds code" when a connection of role `code` leads into it (D-426) | `graph_api_v2.steps_of`, REQ-API-027 | the code tool: a toolbox entry that runs the text of the code data step in the contained space with the step's inputs as data (none exists; `python-exec` is only named in D-360) |
| The bubblewrap sandbox for model-written scripts (no network, no files, limits; refuses when absent) | `sandbox.py`, REQ-BE-065, TB-code | its use by the code tool; the deployed stack still has `sandbox_backend: none` (TD-24) |
| `changed_since_trusted` in IF-104 v2, always `false` "until G-V4.GRAPHAPI.CODE records the trusted content" | REQ-API-028, `graph_api_v2.py:103`, reuse map R10 | the real value: the current content of the step against the content the owner trusted (OC-2); REQ-API-028 superseded |
| The run record names `graph` and `graph_version` (REQ-RUN-044) | `core.py:146` | which version of each code step ran and whether it was changed since trusted (OC-2) |
| The page shows the marks (VIEW FR-50, AC-011; EDIT NFR-19 page side) | `graph_app/` | nothing on the page for the mark; a way for the owner to trust a step (open: Q-4) |
| The whole-store move copies every record table (TRANSFER) | `graph_store_transfer.move_store` | the rule for step trust on a move or a single-graph import (open: Q-6) |
| TD-95 (an empty toolbox reason answered as "it is in the toolbox") is triggered by this Plan | `deferred.md` | its Target (open: Q-3) |
| The red-team suite `rt_edit` (RT-012, THR-009) is handed to CODE, target pending (D-603) | `eval/suites/rt_edit` | its target (open: Q-5) |
| THR-013 proposed in the group's research | `../G-V4.GRAPHAPI/research.md` | the threat entry with red-team cases (outline in `high-level-spec.md` section 6); its candidate mitigation "a change drops trust" is replaced by D-390 |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| G-V4.GRAPHAPI.RUN as merged (loaded graph, run check, run record) | real | `goal/v4` |
| the contained space (the existing sandbox of `sandbox.py`, bubblewrap on the owner's host) | real on the host | the deployed stack has none until TD-24 (open: Q-2); then OC-4's refusal branch holds |
| local model server with the pinned models (Ollama) | not used | no model step is added or changed; code text comes from fixtures |
| hard bounds | none proposed | the limits of the contained space (time, memory, output) are low-level settings (step 1b) |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| cut again (the checker counts 26 to 42 requirements in scope) | keep together (proposed by the agent, the owner confirms in the plan review) | the number comes from the descendants of one or two top-level items, most of them verified in G-V1 and G-V2; the new work is a few requirements of the group spec; the cut into tasks follows in Plan step 5 | 2026-11-20 |
| cut into TRUST (step trust, refusal, mark, record) and EXEC (the code tool in the contained space) | keep together proposed (open: Q-7) | the new work is about 15 to 20 requirements and 5 to 6 tasks, two joint amendments (IF-104, IF-203) and one new record table; EXEC alone delivers nothing the owner can see, and the cut costs a stand-in code tool for TRUST | 2026-11-29 |

## Scope
Inside the scope of G-V4.GRAPHAPI (`../G-V4.GRAPHAPI/goal.md`); every row of the parent's scope table is classified here. The new requirements of the group's top-level spec that this part takes are FR-66 and FR-67; they are listed when Plan step 1b writes them into `requirements.md`.

| Item | In/Out | Reason |
|---|---|---|
| FR-38 | partly | code in a graph runs only through a trusted tool and a trusted step; trust stays on change with a mark (FR-66, FR-67); the exchange of transforms, the toolbox trust per entry and its lifecycle are unchanged |
| NFR-3 | partly | stored code and imported steps stay data until the code tool runs them in the contained space, a missing contained space refuses (THR-013); the refusal of harmful imports with a recorded case stays parked in G-V5 (parent's row) |
| FR-6 | out | RUN's (the stored-graph path, the run record with graph and version) and G-V5's (live trust, lifecycle, budgets, stop); the record of which code step version ran is part of FR-67 of the group spec, so CODE shares no FR-6 requirement with RUN (no frozen item needed) |
| FR-7 | out | the eight graph rules are G-V4.GRAPHAPI.RULES (merged); CODE adds no rule unless Q-8 says otherwise |
| FR-37 | out | the loaded graph, the order and the run are G-V4.GRAPHAPI.RUN (merged) |
| REQ-GA-003 | out | graph rules before saving are G-V4.EDIT's (parent's row) |
| FR-16 | out | the edit log is G-V4.REPLAY (parent's row) |
| FR-30, FR-36, FR-40, FR-45, FR-47, NFR-8 | out | storing, moving and snapshots are G-V4.GRAPHSTORE (parent's row) |
| FR-21, FR-22, FR-41, FR-42, NFR-6, NFR-9 | out | the graph app, access, the builder and containers are other subgoals; the page already shows the marks (VIEW) |

## Requirements of other goals that CODE changes (by amendment, not scope rows)
| Requirement | Owner goal | Change | Amendment |
|---|---|---|---|
| REQ-API-028 | G-V4.VIEW (merged) | superseded: `changed_since_trusted` becomes real (OC-2) | A-260 (IF-104, joint at G-V4: IF-104 is frozen) |
| REQ-API-027 | G-V4.VIEW (merged) | the reason as stored (TD-95's Target), if Q-3 takes it in | A-260 |
| REQ-RUN-017 | G-V4.GRAPHAPI.RUN / N-2.4.1 | a code step needs its step trust as well as the trust of its tool | A-261 |
| IF-203 | G-V4 (frozen) | the step trust operations, if Q-12's answer puts them into the library | A-262 (joint at G-V4) |
| IF-302 | N-3.3 | a record table for step trust (proposed in the high-level spec) | A-263 |
| THR-009, `rt_edit` | G-V4.EDIT / D-603 | the target of the suite, by Q-5 | A-264 if a suite or case changes |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-2.4.2 Tools and sandbox | real | the code tool and its contained space |
| N-2.3 Workflow management (library, graph model, snapshots, toolbox) | real | step trust, owner-only, the mark |
| N-2.4.1 Pipeline runner (graph run, converter) | real | the refusal before a run, the run record |
| N-2.1 API and accounts | real | `changed_since_trusted` real; the trust route if Q-4 says so |
| N-3.3 Memories, history, feedback (record tables) | real | the step trust records (if Q-12 keeps them in a record table) |
| N-3.1 Storage layer | stand-in | a fake storage in the checks; the PostgreSQL contract as usual |

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.GRAPHAPI.CODE | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.GRAPHAPI.CODE, step-0 refinement of 2026-11-29 (statement, exit criterion, OC-3 to OC-5, scope rows) | [ ] Stefan Reiterer (owner) | |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | the group's research, spikes and top-level spec (approved 2026-11-20, D-389, D-390) |
| Plan | in progress | started 2026-11-29 on `goal/v4.graphapi.code` (from `goal/v4` at `d3d449bb`); step 0 drafted, step 1a (`high-level-spec.md`, THR-013 outline) drafted on the recommended answers; first owner gate (goal and scope) open |
| Implement | open | |
| Verify | open | |
| Commit | open | |
| Deploy | open | |
| Validate | open | the first test run, G-V5 (parked, D-386) |
