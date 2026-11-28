# Goal G-V4.EDITPLUS – Graph editor: arrangement save, copy of a step, live store, viewer defects

Split from G-V4.EDIT on 2026-11-28 by the owner (maldun), D-608, so that EDIT's editor core reaches `goal/v4` alone and CONTEXT's Implement can start (D-631). Draft by the agent, for the owner's gate; no requirements or tests exist yet.

- Kind: subgoal
- Parent: G-V4
- Statement: On EDIT's editor core, the owner keeps the arrangement of a graph's steps, copies a step into another graph of the same kind, and edits the live store while MIA runs on a copy; the four viewer defects deferred from VIEW are fixed.
- Exit criterion: OC-1 to OC-4 below, checked by tests still to be written in Plan
- Subgoals: –
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.editplus
- Depends on: G-V4.EDIT merged into `goal/v4` (the editor core, IF-104 v3 with `copy-step` written by A-210); G-V4.VIEW (the arrangement route, IF-302 `arrangements`); G-V4.GRAPHSTORE.TRANSFER (the live store and its copy)
- Status: Proposed
- History: proposed 2026-11-28 by the split of D-608; items and outcome criteria moved from G-V4.EDIT unchanged in text (EDIT's OC-3, OC-7, OC-8, OC-10)

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a graph in which the owner has placed steps, when the owner opens it again, then the steps are where they were last left, the same for everyone who opens the graph, without this being a new version of the graph | OC-8 of G-V4 (FR-22; D-366); EDIT's outcome 3 before the split |
| OC-2 | Given a step in one graph, when the owner copies it into another graph, then the other graph has an independent copy with its own history | OC-8 of G-V4 (FR-22); EDIT's outcome 7 before the split |
| OC-3 | Given MIA running on a copy of the graphs, when the owner keeps a change, then it is stored in the live store and reaches the copy at the next sync; when the live store cannot be reached, then the editor is read-only and says so | OC-6, OC-8 of G-V4 (FR-22, NFR-8); EDIT's outcome 8 before the split |
| OC-4 | Given the viewer that EDIT builds on, when opening a graph fails for any reason, or two graphs are chosen quickly, or a step is untrusted or missing, then the failure is named in one line and the picture stays, only the graph chosen last is drawn, an untrusted step and a missing step differ at a glance, and every processing step shows its trust in the left column | OC-8 of G-V4 (FR-22; TD-91 to TD-94, D-600 (2)); EDIT's outcome 10 before the split |

## Source
EDIT's top-level spec `../G-V4.EDIT/top-level-spec.md` (approved 2026-11-20, D-389): FR-74, FR-94, FR-95; the Targets of TD-91 to TD-94 (`specs/mia/deferred.md`).

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`), cut from G-V4.EDIT's scope (D-608).

| Item | In/Out | Reason |
|---|---|---|
| FR-74 | in | page side: the arrangement save (the backend route is VIEW's; AC-014's save step witnessed here, D-425 B) |
| FR-94 | in | copy of a step into another graph of the same kind: route `copy-step` as IF-104 v3 (A-210) writes it, and the page |
| FR-95 | in | writes go to the live store while MIA runs on a copy; read-only from `store.live_reachable` and `me.owner` (D-471 (3)) |
| REQ-GA-045 | in | TD-91: one line in the status band for any other failure, the picture stays (D-600 (2)) |
| REQ-GA-027 | in | TD-92, its Target: an untrusted and a missing step differ at a glance (D-600 (2)) |
| REQ-GA-037 | in | TD-93, its Target: every processing or loop-controlling step shows its trust fields (D-600 (2)) |
| REQ-GA-021 | in | TD-94, its Target: only the graph chosen last is drawn (D-600 (2)) |
| REQ-API-044, REQ-API-050 | out | the backend side of the arrangement save and refusals, Verified in G-V4.VIEW; used unchanged |

The editor core (FR-68 to FR-73, FR-91, FR-92, NFR-18, NFR-19, REQ-GA-002 to REQ-GA-004) is G-V4.EDIT's (D-608). FR-74, FR-94 and FR-95 are items of EDIT's top-level spec, which the goal check reads only in EDIT's folder.

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-5 Graph app (page) | real | on EDIT's editor core |
| N-2.1 API and accounts | real | builds `copy-step` of IF-104 v3 |
| N-3.1 Storage layer (files and PostgreSQL backends, copy) | real | writes go to the live store |

## Agreement
| Subgoal       | Agreed by | Date |
|---------------|-----------|------|
| G-V4.EDITPLUS | [X] maldun | 2026-11-28 |

## Dependencies and bounds
| Item | Real or stand-in | Note |
|---|---|---|
| G-V4.EDIT's editor core and IF-104 v3 (A-210) | real | EDITPLUS plans after EDIT's merge into `goal/v4` |
| IF-302 `arrangements` (VIEW) | real | the arrangement save |
| live store and its copy (TRANSFER, `move_graph`) | real | FR-95; the move of the owner's live store to the database stays a later owner gate (D-460 (1)) |
| vis-network 10.1.2 (vendored), Playwright for Python with Firefox | real | as in VIEW and EDIT; no new dependency planned |
| model server | not used | no model step |

## Open points
- The trigger of TD-91 to TD-94 in `specs/mia/deferred.md` (protected) names "the Plan of G-V4.EDIT"; it was met there (D-600 (2)). The records close at EDITPLUS's merge; their text is changed only by an approved amendment, if at all.

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| EDITPLUS as one goal (7 items, 4 outcome criteria) | proposed by the agent: keep together | small; the four viewer defects as one early task | |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | empty | EDIT's top-level spec covers these items (approved 2026-11-20); split from EDIT (D-608) |
| Plan | open | starts after G-V4.EDIT is merged into `goal/v4` |
| Implement | open | |
| Verify | open | |
| Commit | open | |
| Deploy | open | |
| Validate | open | the first test run, G-V5 (parked, D-386) |

## Notes for Plan
- IF-104 v3 golden 11 and 12 (installed with A-210) copy "step `a` of `cp2.multi`", which has no step `a` (its steps are `var.in`, `step.write`, `var.out`). EDITPLUS's plan corrects both to an existing step by joint amendment when it writes their contract cases (D-673, found in EDIT's step 4).
