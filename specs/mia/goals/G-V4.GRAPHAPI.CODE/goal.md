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
- History: proposed and agreed 2026-11-20 (D-392, D-393); step 0 refined 2026-11-29 (statement, exit criterion, OC-3 to OC-5, scope rows, what is left after RUN, CORE and VIEW); the step-0 questions Q-1 to Q-13 were answered by the owner on 2026-11-29, all as recommended (D-720 to D-732); re-checked against the core after KOKORO on 2026-12-29 (`handover-2026-12-29-recheck.md`): the table below and the high-level spec name today's places

## Outcome criteria
Technology independent; observable by the owner at this subgoal's boundary (the run, the run record, the marks the graph app shows). OC-1 and OC-2 are kept from 2026-11-20, OC-1 sharpened by the rest of FR-66's outcome; OC-3 to OC-5 are new drafts.

| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a graph with a code step, when the owner runs it while that step or its tool is not trusted, then no step runs and the run ends as refused, naming the step; when the owner has trusted the tool and the step, then the code runs in the contained space of its tool and what it gives back reaches the next steps as data like any other | OC-5 of G-V4.GRAPHAPI (group spec item 66) |
| OC-2 | Given a trusted code step that the owner changes in the editor, when the graph runs again, then the step is still trusted and runs, it is marked as changed since trusted wherever the owner sees the step until the owner trusts it again, and the run record names the version of the step that ran; moving the step or changing its reason text sets no mark | OC-5 of G-V4.GRAPHAPI (group spec item 67) |
| OC-3 | Given a graph with a code step that comes from outside the owner's store, even one that says of itself that it is trusted, when the owner runs it, then it is refused as untrusted, naming the step, until the owner trusts it | OC-5 of G-V4.GRAPHAPI, NFR-3 (group spec item 66, given constraint "trust is set only by the owner") |
| OC-4 | Given a trusted code step whose code tries to reach the network or files outside its space, or runs without end, when it runs, then it cannot reach them, it is stopped, the run ends as failed naming the step, and nothing outside the run has changed; when no contained space is available, the code step is refused instead of run unprotected | OC-5 of G-V4.GRAPHAPI, NFR-3 ("a missing sandbox means the operation is refused, never weakened"; group spec item 66, "in the contained space of its tool") |
| OC-5 | Given an account that is not the owner, when it asks to trust a code step or its tool, then nothing changes and the refusal says that only the owner trusts; the owner's trust is recorded with who gave it and when | OC-5 of G-V4.GRAPHAPI, FR-38 (given constraint of the group spec) |

## What CODE still has to deliver (after RUN, CORE, VIEW and KOKORO)
Re-checked 2026-12-29 against the core. `KOK/` = `/home/maldun/prog/Python/MIA-Kokoro` at the pin `7cf20eb` (D-1062; `core-version.md`). KOKORO moved the graph path, the toolbox and the sandbox into the core; nothing of "still missing" was delivered by it. The step-0 questions Q-1 to Q-13 are answered (D-720 to D-732).

| Already there | Where (today) | Still missing (CODE) |
|---|---|---|
| Trust and lifecycle per **toolbox entry**, owner only, an import is untrusted, an untrusted transform blocks the run (REQ-WFM-052 to 055, REQ-RUN-017) | `KOK/toolbox.py:410-437` (owner rule `:420-425`); refusal `KOK/graph_run.py:205-226`; the run uses its own seeded toolbox (`KOK/converted_run.py:280-303,417-449`) | trust per **code step** with the code it was trusted for (FR-66, D-390; code steps only, D-720); the owner-only operation that trusts a step |
| The run check refuses before any step runs (REQ-RUN-036 to 038) | `KOK/graph_run.py:240-251`; stored graphs `KOK/core.py:630-647` | the refusal of a code step whose step trust is missing (OC-1, OC-3), in the same check; with `trusted_code` off (REQ-KOK-045) non-data steps fail inside the run (`KOK/graph_run.py:262-266`), which CODE must not rely on |
| A step "holds code" when a connection of role `code` leads into it (D-426) | `KOK/graph_service.py:84-107` (`coded` `:94`), role `code` `KOK/graph_constants.py:116`; MIA `graph_api_v2.py` is a shim to `mia_kokoro.web.graph_api_v2` | the code tool: a toolbox entry that runs the text of the code data step in the contained space with the step's inputs as data (none exists; D-729); a code text in a graph is still a data step, never run (`KOK/converted_run.py:433-436`) |
| The sandbox for model-written scripts (no network, no files, limits; refuses when absent) | `KOK/sandbox.py` (`BubblewrapSandbox` `:787`, `SandboxRouter` `:1127`) | its use by the code tool; the deployed stack still has `sandbox_backend: none` (`deploy/setup_cfg.compose.json:76`, TD-24 open, trigger 2026-12-31); code steps are refused there (D-721) |
| `changed_since_trusted` in IF-104 (v3), always `false` | `KOK/graph_service.py:100-105`; `contracts/IF-104-graph-api.md:105,134` | the real value (OC-2, D-728); REQ-API-028 superseded |
| The run record names `graph` and `graph_version` (REQ-RUN-044) | `KOK/core.py:517-519` | per code step its fingerprint and whether it ran changed since trusted (D-730) |
| The page shows the marks (VIEW FR-50, AC-011) | MIA `graph_app/` (static, `deploy/compose.yaml:37-42`) | one owner-only action to trust a step (D-723); the owner's action, not the agent's |
| The whole-store move copies every record table | MIA `graph_store_transfer.py:144` | step trust travels with a whole-store move, a single graph arrives untrusted (D-725); no trust rule for move or import exists in the core |
| TD-95 (an empty toolbox reason answered as "it is in the toolbox") | `specs/mia/deferred.md:636`, open, trigger "Plan of CODE or 2026-12-31"; the step list is `KOK/graph_service.steps_of` | its Target (D-722: the stored reason as it is, contract case; closes at CODE's merge) |
| The red-team suite `rt_edit` (RT-012, THR-009) is handed to CODE, target pending | `threat-model.md:99`; `eval/suites/rt_edit` (2 dev cases) | the code half (D-724) |
| THR-013 proposed in the group's research | only in this goal's high-level spec, section 6; not in `threat-model.md` | the threat entry with red-team cases, incl. the finding that library nodes with status `draft` are trusted on the graph path (`KOK/toolbox.py:579-615`) |

**Where the work lands.** Most of CODE changes the core, in MIA-Kokoro: `graph_run.py`, `toolbox.py`, `sandbox.py`, `converted_run.stages_from_toolbox`, `core.py` (run record), `graph_service.steps_of`, `web/graph_api_v2.py` (the trust route), the IF-203 v5 services, and `core_tables_constants.py:14-26` if `step_trust` is a core table (MIA `record_tables.py:20` merges core tables). In MIA: `graph_app/` (the owner's action), `graph_store_transfer.py`, MIA-only tables, `deploy/` (TD-24). A change of the core needs a new pin: the owner's decision (D-1037, REQ-KOK-051, `core-version.md`). **Decided 2026-12-29 (D-733):** CODE's requirements are written in MIA-Kokoro `specs/requirements.md`; the pin move is not decided now: the plan is implemented in a safe worktree first, and the changes then move to their proper place (core or MIA) once it is clear which is which; each pin move is the owner's decision then.

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| G-V4.GRAPHAPI.RUN as merged (loaded graph, run check, run record) | real | `goal/v4` |
| the contained space (the existing sandbox of `sandbox.py`, bubblewrap on the owner's host) | real on the host | the deployed stack has none until TD-24 (D-721); then OC-4's refusal branch holds |
| local model server with the pinned models (Ollama) | not used | no model step is added or changed; code text comes from fixtures |
| hard bounds | none proposed | the limits of the contained space (time, memory, output) are low-level settings (step 1b) |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| cut again (the checker counts 26 to 42 requirements in scope) | keep together (proposed by the agent, the owner confirms in the plan review) | the number comes from the descendants of one or two top-level items, most of them verified in G-V1 and G-V2; the new work is a few requirements of the group spec; the cut into tasks follows in Plan step 5 | 2026-11-20 |
| cut into TRUST (step trust, refusal, mark, record) and EXEC (the code tool in the contained space) | keep together (D-726) | the new work is about 15 to 20 requirements and 5 to 6 tasks, two joint amendments (IF-104, IF-203) and one new record table; EXEC alone delivers nothing the owner can see, and the cut costs a stand-in code tool for TRUST | 2026-11-29 |

## Scope
Inside the scope of G-V4.GRAPHAPI (`../G-V4.GRAPHAPI/goal.md`); every row of the parent's scope table is classified here. The new requirements of the group's top-level spec that this part takes are FR-66 and FR-67; they are listed when Plan step 1b writes them into `requirements.md`.

| Item | In/Out | Reason |
|---|---|---|
| FR-38 | partly | code in a graph runs only through a trusted tool and a trusted step; trust stays on change with a mark (FR-66, FR-67); the exchange of transforms, the toolbox trust per entry and its lifecycle are unchanged |
| NFR-3 | partly | stored code and imported steps stay data until the code tool runs them in the contained space, a missing contained space refuses (THR-013); the refusal of harmful imports with a recorded case stays parked in G-V5 (parent's row) |
| FR-6 | out | RUN's (the stored-graph path, the run record with graph and version) and G-V5's (live trust, lifecycle, budgets, stop); the record of which code step version ran is part of FR-67 of the group spec, so CODE shares no FR-6 requirement with RUN (no frozen item needed) |
| FR-7 | out | the eight graph rules are G-V4.GRAPHAPI.RULES (merged); CODE adds no rule (D-727: a malformed code step is refused in the trust check) |
| FR-37 | out | the loaded graph, the order and the run are G-V4.GRAPHAPI.RUN (merged) |
| REQ-GA-003 | out | graph rules before saving are G-V4.EDIT's (parent's row) |
| FR-16 | out | the edit log is G-V4.REPLAY (parent's row) |
| FR-30, FR-36, FR-40, FR-45, FR-47, NFR-8 | out | storing, moving and snapshots are G-V4.GRAPHSTORE (parent's row) |
| FR-21, FR-22, FR-41, FR-42, NFR-6, NFR-9 | out | the graph app, access, the builder and containers are other subgoals; the page already shows the marks (VIEW) |

## Requirements of other goals that CODE changes (by amendment, not scope rows)
| Requirement | Owner goal | Change | Amendment |
|---|---|---|---|
| REQ-API-028 | G-V4.VIEW (merged) | superseded: `changed_since_trusted` becomes real (OC-2) | A-260 (IF-104, joint at G-V4: IF-104 is frozen) |
| REQ-API-027 | G-V4.VIEW (merged) | the reason as stored (TD-95's Target), (D-722) | A-260 |
| REQ-RUN-017 | G-V4.GRAPHAPI.RUN / N-2.4.1 | a code step needs its step trust as well as the trust of its tool | A-261 |
| IF-203 (v5) | G-V4 (frozen); the services now live in the core | the step trust operations, (D-731) | A-262 (joint at G-V4) |
| IF-302 | N-3.3 | a record table for step trust (proposed in the high-level spec) | A-263 |
| THR-009, `rt_edit` | G-V4.EDIT / D-603 | the target of the suite, (D-724) | A-264 if a suite or case changes |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-2.4.2 Tools and sandbox | real | the code tool and its contained space (`sandbox.py` is in the core) |
| N-2.3 Workflow management (library, graph model, snapshots, toolbox) | real | step trust, owner-only, the mark |
| N-2.4.1 Pipeline runner (graph run, converter) | real | the refusal before a run, the run record |
| N-2.1 API and accounts | real | `changed_since_trusted` real; the trust route (D-723) |
| N-3.3 Memories, history, feedback (record tables) | real | the step trust records ((D-731)) |
| N-3.1 Storage layer | stand-in | a fake storage in the checks; the PostgreSQL contract as usual |

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.GRAPHAPI.CODE | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.GRAPHAPI.CODE, step-0 refinement of 2026-11-29 (statement, exit criterion, OC-3 to OC-5, scope rows) | [x] Stefan Reiterer (owner), approved in chat, recorded by the agent at their word | 2026-12-29 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | the group's research, spikes and top-level spec (approved 2026-11-20, D-389, D-390) |
| Plan | done | gate ticked by the owner, tag `plan-baseline-code`; started 2026-11-29 on `goal/v4.graphapi.code` (from `goal/v4` at `d3d449bb`); step 0 drafted and answered (D-720 to D-732), step 1a (`high-level-spec.md`, THR-013 outline) drafted on those answers; branch brought up to date with `goal/v4` (KOKORO) 2026-12-29 and the records re-checked; first owner gate (goal and scope) passed 2026-12-29; step 1b: requirements drafted (REQ-CODE-001 to 020) |
| Implement | in progress | started 2026-12-30, `implementation-log.md`; T-01 done, waits for the core pin |
| Verify | open | |
| Commit | open | |
| Deploy | open | |
| Validate | open | the first test run, G-V5 (parked, D-386) |
