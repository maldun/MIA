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
- Depends on: G-V4.EDIT merged into `goal/v4` (`25bf33b6`, 2026-11-29: the editor core with A-213's one check at Edit and the edit state, D-685's "Not checked yet."; IF-104 v3 with `copy-step` written by A-210); G-V4.VIEW (the arrangement route, IF-302 `arrangements`); G-V4.GRAPHSTORE.TRANSFER, merged (the live store and its copy, `move_graph`; the arrangement travels with move and sync); G-V4.CONTEXT (not merged yet: its A-230 makes context graphs editable and changes EDIT's checks, D-655; its T-04 adds the record check to route 8, the check route, which EDITPLUS's copy of a step and live-store writes use, D-656, TD-120); G-V4 T-LIVE-01 (the living MVP, the current-state deployment, D-750 to D-755)
- Status: Agreed
- History: proposed 2026-11-28 by the split of D-608; items and outcome criteria moved from G-V4.EDIT unchanged in text (EDIT's OC-3, OC-7, OC-8, OC-10); Plan step 0 drafted 2026-11-29 by the agent on `goal/v4.editplus`, for the owner's gate: OC-3 names the instance whose live store is written (the living MVP, D-750 (2), D-754) and the arrangement, Depends on brought up to date (EDIT merged, TRANSFER merged, CONTEXT, the living MVP), Open points and Notes for Plan from the handover of 2026-11-29, split check unchanged (keep together); the owner's answers D-780 to D-786 (step-0 gate, 2026-11-29) recorded

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a graph in which the owner has placed steps, when the owner opens it again, then the steps are where they were last left, the same for everyone who opens the graph, without this being a new version of the graph | OC-8 of G-V4 (FR-22; D-366); EDIT's outcome 3 before the split |
| OC-2 | Given a step in one graph, when the owner copies it into another graph, then the other graph has an independent copy with its own history | OC-8 of G-V4 (FR-22); EDIT's outcome 7 before the split |
| OC-3 | Given MIA running on a copy of the graphs, when the owner keeps a change or an arrangement, then it is stored in the live store of the MIA the owner works in and reaches that MIA's copy at the next sync; when the live store cannot be reached, then the editor is read-only and says so. A trial MIA that runs on its own copy of the owner's data treats that copy as its live store, so nothing kept there reaches the owner's data | OC-6, OC-8 of G-V4 (FR-22, NFR-8); EDIT's outcome 8 before the split; D-471 (3); the living MVP D-750 (2), D-754 |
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
- The trigger of TD-91 to TD-94 in `specs/mia/deferred.md` (protected) reads "the Plan of G-V4.EDIT, or 2026-12-31, whichever first" (TD-92 also the owner's close look in Deploy); the first part was met at EDIT's Plan (D-600 (2)) and the records moved here with the split (D-608). They close at EDITPLUS's merge. The date 2026-12-31 still stands: if EDITPLUS is not merged by then, `trace_check.py` reports a passed trigger. Proposed: the owner changes the four Trigger lines with EDITPLUS's first amendment (step 4) to "met: the Plan of G-V4.EDIT (D-600 (2)); carried by G-V4.EDITPLUS (D-608), closes at its merge"; decided D-783.
- The living MVP and FR-95 (decided D-781): MIA runs on files without a copy today, in the release and in the living MVP (D-460 (1), D-553 (1)); the path "live store, then the copy" is reached only in tests and on a throw-away database (as TRANSFER's SMOKE-TRANSFER-001 on `mia_smoke`) until the owner's gate that moves the live store to the database. In the living MVP the editor writes to its own copy of the data folder (D-750 (2), D-754), which is its live store.
- G-V4.CONTEXT and EDITPLUS (decided D-785): whichever merges second into `goal/v4` first merges `goal/v4` into its branch and resolves (as D-693 for REPLAY). EDITPLUS's checks do not rely on `ctx.one` being non-editable (A-230 makes it editable; use `demo.one`, a kind without a profile, where a non-editable graph is needed) and name route 8's record check as CONTEXT's.
- REQ-GA-017 (Verified, N-5): its criterion lists where the edit state says `read-only`; EDITPLUS adds the unreachable live store as a further case (step 1b, a change of a Verified requirement with a History line, for the owner).

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| EDITPLUS as one goal (7 items, 4 outcome criteria) | keep together (owner, D-786; rechecked at Plan step 0, 2026-11-29) | small: 3 top-level items and 4 viewer requirements, about 6 tasks, one reviewer; one page and one save path, so a cut would add a branch and a merge without an outcome of its own; the four viewer defects as one early task |2026-11-29 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | empty | EDIT's top-level spec covers these items (approved 2026-11-20); split from EDIT (D-608) |
| Plan | done | started 2026-11-29 on `goal/v4.editplus` from `goal/v4` at `66b5e24a` (EDIT merged `25bf33b6`); step 0 agreed (D-780 to D-786), steps 1a and 1b approved (D-787 to D-802), step 2 the model (`5da2b934`), step 3 the test spec accepted for now (D-900 to D-902), step 4 A-270 installed by the owner (`26a396be`, tag `plan-baseline-editplus`; D-904 to D-907), step 5 `plan.md` drafted (T-01 to T-07), plan gate signed by the owner 2026-11-30 (`17e45bd5`) |
| Implement | in progress | started 2026-11-30; T-01 done (`implementation-log.md`) |
| Verify | open | |
| Commit | done | merged into goal/v4 as `7387efc4` (2026-12-13); node-file moves and owner steps still open, see plan.md "At the merge" |
| Deploy | done | 2026-12-13, living MVP `mia-live` (image `dev-7387efc4`); SMOKE-EDITPLUS-001 and 002 green after A-274 to A-276; results confirmed by the owner; `deployment-record.md` |
| Validate | open | the first test run, G-V5 (parked, D-386) |

## Notes for Plan
- IF-104 v3 golden 11 and 12 (installed with A-210) copy "step `a` of `cp2.multi`", which has no step `a` (its steps are `var.in`, `step.write`, `var.out`). EDITPLUS's plan corrects both to an existing step by joint amendment when it writes their contract cases (D-673, found in EDIT's step 4): `contracts/IF-104-graph-api.md`, both v3 mocks and suites; consumers VIEW, EDIT, CONTEXT, REPLAY agree. Their cases are TC-IF-104-33 (golden 11) and TC-IF-104-34 (golden 12), kept free for EDITPLUS (CONTEXT took TC-IF-104-35). REPLAY's golden store does not use golden 11 (D-710).
- Numbers: page requirements and checks start at REQ-GA-140 and TC-GA-140 (REPLAY holds REQ-GA-091 to 139 and TC-GA-076 to 139, D-706). Blocks D-780 to D-809, A-270 to A-279, TD-130 to TD-139, TR-EDITPLUS-nnn (D-782).
- Reuse (`../G-V4/prototype/reuse-map.md`, not signed): the arrangement module of R6 (keep+tests), the copy form of R8 `copy-panel.js` (adapt), the copy-step route of R5 (adapt), FB-2 (live store unreachable, step not tried) as a scenario of FR-95; the arrangement gap of R2 was closed by TRANSFER (`storage_copy.py`, `graph_store_transfer.py` carry `arrangements`). No prototype round (D-784): prototype rounds 02, 03 and 05 (CP21 to CP23) covered arrangement, copy and the editor.
- The current-state deployment is the living MVP (http://127.0.0.1:8686, https://localhost:8687), refreshed by the post-merge hook after each local merge of a `goal/v4.*` branch (D-750 to D-755); EDITPLUS's work reaches it at its merge into `goal/v4`.
- For the open points of `plan.md` (step 5; D-797): the look of an untrusted and a missing step (REQ-GA-158, D-796) is shown to the owner in the real page in Firefox (`sample.broken`, `sample.code`) at the viewer-fixes task; the owner may change it then, by amendment. REQ-GA-158 is approved meanwhile with the drafted look.
