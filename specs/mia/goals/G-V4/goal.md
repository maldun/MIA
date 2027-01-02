# Goal G-V4 – Graph rework, graph app and context-graph builder (DRAFT)

Opened 2026-11-20 on the owner's request ("G-V4 starts a bigger rework"). Scope as the owner set it on 2026-11-20 (D-360 to D-385): the graph rework (storage, runner), the graph app in three stages, context graphs and their builder. The leftovers of G-V2 and G-V3 and the validation moved to a new goal **G-V5, the first test run**, whose definition is parked until G-V4 closes (D-385, D-386; drafts in `../../parked/G-V5/`). **State:** Explore artifacts and reviewed top-level specs exist per subgoal; the owner's Explore gate and the agreements below are open; scope rows, Parts and frozen requirements are Plan step 0.

- Kind: iteration
- Parent: –
- Statement: Every workflow and context graph has one stored truth in the live store or in a copy, runs as the graph the owner sees and edits, can be viewed, edited and replayed in the web app, and context graphs can be built from documents with items the owner confirms.
- Exit criterion: OC-6 to OC-12 below (to confirm in Plan), checked by the exit criteria of the subgoals; the leftovers and the validation moved to G-V5 (D-385)
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4
- Subgoals: G-V4.GRAPHSTORE, then G-V4.GRAPHAPI, then G-V4.VIEW, G-V4.EDIT (the editor core, D-608), G-V4.REPLAY, G-V4.CONTEXT (planned before EDIT, D-606), G-V4.EDITPLUS (after EDIT, D-608), G-V4.BUILDER (after CONTEXT); G-V4.TINY (`/tiny!`, FB-10, D-810, on its own); G-V4.KOKORO (the core apart from the web interface, after all other subgoals except CHATPIPE and its children, D-756); G-V4.CHATPIPE (the chat answers through the pipeline runner and skill files, proposed 2026-12-05, after KOKORO's two stages; children EMOTION, RECORD, LEARN; order from 2026-12-28, D-757: BUILDER closed, then GRAPHAPI.CODE, then GRAPHAPI.SWITCH without the chat, then CHATPIPE, which moves the chat and removes the old runner last); G-V4.REVIEWCTX (the first context graphs for the review skills and research, data only, no program code, D-980; independent, after CONTEXT and BUILDER); G-V4.CTXQUALITY (better context graphs and the review comparison, takes over REVIEWCTX slice 1, D-1003; proposed 2026-12-19, after REVIEWCTX); G-V4.DEPS (the dependency goal, opened by the owner 2026-12-23)
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-29

## Owner's scope of 2026-11-20 (D-360)
1. Review how graphs are stored: files and database interchangeable, graphs transferable (files fit tests). Subgoal **G-V4.GRAPHSTORE** (taken from the earlier proposal of 2026-11-19 on `plan/graph-rework`; the file and PostgreSQL backends and `storage_copy.py` already exist).
2. Review how the runner works on graphs, favouring networkx. Subgoal **G-V4.GRAPHAPI** (same source; closes FB-02 on the Python side). Decision: a graph is a networkx graph, and **code may be stored in the graph**: a code snippet is a data node attached to a transform node, and the toolbox reference (for example a `python-exec` tool) does the calling. The runner never executes code by itself.
3. Graph viewer (N-5) done properly, each stage its own subgoal: **G-V4.VIEW** (pull from the data source, minimal prototype drawing it in the web app), **G-V4.EDIT** (editing in the web app), **G-V4.REPLAY** (store the edits as an edit log and replay it on a graph).
4. Validation runs and the editor-driven improvement of graphs: moved to **G-V5** (D-385), where the owner judges what G-V2 to G-V4 built.
5. The leftovers of G-V2 and G-V3 (the old OC-1 to OC-4): moved to **G-V5.LEFTOVER** (D-385).


## Outcome criteria (Explore state 2026-11-20, to confirm in Plan)
OC-1 to OC-5 of the earlier draft (live settings, holdout decisions, harmful imports, consistent records, validation of G-V2 and G-V3) moved to G-V5 (D-385); the numbers are not reused.

| ID | Expected outcome | Derived from |
|---|---|---|
| OC-6 | Given a graph kept in the live store or in a portable set of files, when the owner moves it between the live store and a portable set of files (used for tests and transfer), then it is there with all its versions and reads back exactly as before | FR-40, owner 2026-11-20 (item 1), FR-30, NFR-8 |
| OC-7 | Given a skill with a stored graph, when the owner runs it, then the run follows exactly that graph, the same one the owner sees and edits, and a piece of code inside the graph runs only with the trust the owner has given it | FR-6, FR-7, FR-40, NFR-3 (FB-02, owner 2026-11-20, item 2), FR-36, FR-37, FR-38, FR-45 |
| OC-8 | Given a stored graph, when the owner opens it in the web app, then it is drawn as it is stored, the owner can change it, a change that breaks a graph rule is refused with the rule named, and every change can be played back on the graph | FR-22, owner 2026-11-20 (item 3), FR-16, FR-21, NFR-6, NFR-9 |
| OC-9 | Given a workflow graph that the owner has changed in the web app, when the owner looks at it later, then the changes, their reasons, who made them and when are shown, so the owner can follow how a graph was improved | FR-6, FR-22 (owner 2026-11-20, item 4; the improvement during the validation runs is in G-V5) |
| OC-10 | Given a snapshot of the skill set taken before the rework and one after, when the owner restores either, then every graph is as it was at that snapshot, and the state before a restore is kept | FR-47 |
| OC-11 | Given a document the owner adds, when the owner builds a context graph from it, then items are proposed with their source, only confirmed items are read by skills, and the proposals meet the owner's quality bar | FR-41, FR-42 (owner 2026-11-20, D-380) |
| OC-12 | Given MIA on her normal model, when the owner switches to a small model with one command and confirms, then the chat and the light tasks use it, every skill keeps its pinned model, and one command brings her back (G-V4.TINY, D-810) | FR-8 |

## Measure ideas for Plan step 1a (technology dependent second layer, not outcomes)
Written here so they are not lost; Plan turns them into `Kind: measure` items (Method, Metric, Reference, Detail in).
| Outcome | Measure idea |
|---|---|
| OC-6 | round trip of the 15 converted skill graphs, both directions, files and PostgreSQL 16: identical content and version lists (the spike of GRAPHSTORE is the first run) |
| OC-7 | the run record names the stored graph and its version; a run of each converted skill on the stored graph gives the same results as the converted-in-memory run on its suite (decided by `eval_decide.py`, pins of `eval-spec.md`); a code step without trust is refused in a red-team case |
| OC-8 | demonstration TC-GA-016 plus contract suite of the graph interface; replay of the edit log on the first version gives the stored last version for every edit sequence of a seeded generator |
| OC-9 | a graph is changed in the editor, then its history shows the entries with their reasons and the playback gives the saved version |
| OC-10 | take a snapshot, run the migration, take a second snapshot, restore each and compare every graph version (the snapshot tests of G-V2.SNAPSHOT on the new stored form) |

## Dependencies and bounds
| Item (DEP-n / HR-nnn) | Real or stand-in | Note |
|---|---|---|
| model server and pins of `eval-spec.md` (MP-light `gemma4:12b-it-qat`) | real | a changed pin or quantization needs the owner |
| holdout suites for research, plans, verdicts, computable, extraction | to be written and labelled by the owner | TD-88; agents never label or run holdout |
| release v0.2.1 and the old-runner baselines of D-355 | real | the starting point |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| validation of G-V2 and G-V3 as its own subgoal | moved out of G-V4 to G-V5.VALIDATE | owner 2026-11-20 (D-385) | 2026-11-20 |
| improving the skills (TD-86 to TD-89 name it as the trigger) | open | scope not set; decide in Explore | |
| the four leftovers (old OC-1 to OC-4) | moved out of G-V4 to G-V5.LEFTOVER | owner 2026-11-20 (D-385) | 2026-11-20 |
| graph storage, runner on networkx | split: G-V4.GRAPHSTORE, G-V4.GRAPHAPI | owner 2026-11-19 and 2026-11-20 (D-360) | 2026-11-20 |
| viewer stages | split: G-V4.VIEW, G-V4.EDIT, G-V4.REPLAY, each with all seven phases | owner 2026-11-20 (D-360) | 2026-11-20 |
| size of GRAPHSTORE and GRAPHAPI by descendants (about 90 and 96 requirements, most of them verified in G-V1 and G-V2) | split by the owner on 2026-11-20 (D-392) into three parts each: GRAPHSTORE.CORE, .TRANSFER, .MIGRATION and GRAPHAPI.RULES, .RUN, .CODE (26 to 42 requirements each by descendants; the cut into tasks follows in step 5) | the number comes from the descendants of 5 and 6 top-level items, not from new work | 2026-11-20 |
| editing context graphs | split: G-V4.CONTEXT | owner 2026-11-20 (D-369) | 2026-11-20 |
| EDIT's tasks after the core (arrangement save, copy of a step, live store, TD-91 to TD-94) | split: G-V4.EDITPLUS beside G-V4.EDIT, so EDIT's core reaches `goal/v4` alone and CONTEXT's Implement can start | owner 2026-11-28 (D-608) | 2026-11-28 |
| the context-graph builder (goal C) | split: G-V4.BUILDER, the largest and last graph subgoal; first slice documents only (proposed) | owner 2026-11-20 (D-380) | 2026-11-20 |

## Scope
Marked in Explore by the owner's direction of 2026-11-20 (D-360 to D-362) for the top-level items of `requirements.md`. "partly" counts as in; the subgoals take the parts (their own scope tables come in Plan).

| Item | In/Out | Reason |
|---|---|---|
| FR-6 | partly | skills run from their stored graph (G-V4.GRAPHSTORE, G-V4.GRAPHAPI); the live trust, lifecycle, budgets and stop (TD-86, TD-87) are in G-V5.LEFTOVER |
| FR-7 | in | the graph rules become one set and apply to the stored graph (G-V4.GRAPHAPI) |
| FR-8 | partly | a third, small model for chat and light tasks, `/tiny!` (G-V4.TINY, FB-10, D-810); the rest of model management as built |
| FR-22 | in | the graph app: view, edit, edit log (G-V4.VIEW, G-V4.EDIT, G-V4.REPLAY); the old text of the requirement stays as legacy (D-362) |
| FR-30 | partly | context graphs follow the same stored form (G-V4.GRAPHSTORE) and are edited in G-V4.CONTEXT; their content and the context-graph builder stay as they are |
| FR-34, FR-35, FR-46 | out | the open items of G-V3 moved to G-V5.LEFTOVER (D-385) |
| FR-36 | partly | the skill record points at its stored graph (G-V4.GRAPHSTORE); the skill definition itself is unchanged |
| FR-37 | in | the graph model: one rule set and one stored truth (G-V4.GRAPHSTORE, G-V4.GRAPHAPI) |
| FR-38 | partly | code in a graph is called only through the toolbox with its trust (D-360, THR-013); exchange of transforms is unchanged |
| FR-40 | in | files and database interchangeable, one stored truth, migration of the existing record (G-V4.GRAPHSTORE); legacy text stays (D-362) |
| FR-45 | partly | the converted pipelines become an import path into stored graphs (G-V4.GRAPHSTORE); no new skill is converted |
| FR-47 | in | snapshots read and restore stored graph versions (OC-3 of G-V4.GRAPHSTORE) |
| FR-16 | partly | the run record names the stored graph and its version, the edit log shows who changed what (G-V4.GRAPHAPI, G-V4.REPLAY); the event schema is otherwise unchanged |
| FR-21 | partly | the graph app needs login and attributes every edit to the account (G-V4.EDIT); no change to accounts |
| NFR-3 | in | stored code and imported steps stay data until the toolbox runs them (G-V4.GRAPHAPI, THR-013); the refusal of harmful imports with a recorded case is in G-V5.LEFTOVER |
| REQ-GA-010 | in | the viewer works inside the home network and loads nothing from outside (NFR-13 of G-V4.VIEW); the rest of NFR-5 is not changed |
| REQ-GA-021, REQ-GA-027, REQ-GA-037, REQ-GA-045 | in | the Targets of TD-91 to TD-94, deferred from G-V4.VIEW to the Plan of G-V4.EDIT (D-502, D-600 (2)), carried by G-V4.EDITPLUS since the split (D-608) |
| NFR-6 | partly | the graph app is reached only through the same authenticated access (G-V4.VIEW); no change to the access rules |
| NFR-8 | in | files and database behave the same behind the storage interface (G-V4.GRAPHSTORE) |
| NFR-9 | partly | the graph app runs as its own container (G-V4.VIEW); the other containers are unchanged |
| FR-17 | out | the evaluation harness is used to decide OC-7 and OC-2, not changed |
| FR-1, FR-5 | partly | the chat answers through a stored graph (G-V4.CHATPIPE, D-757) and the persona becomes a context graph with lookup and live sensor readings (D-758) |
| FR-2, FR-3, FR-4, FR-23, FR-24, FR-25, FR-31, FR-32 | out | character, voice, transparency, mood and the rest are not touched by the graph rework |
| FR-14, FR-15, FR-18, FR-19, FR-27, FR-28, FR-29, FR-33 | out | memory, rules, learning, operation, feedback, tasks and schedule are not touched |
| FR-9, FR-10, FR-11, FR-12, FR-13 | out | the verification, lookup, literature, source and method skills only run on the new path; their behaviour is checked as equivalence under OC-7, not changed |
| FR-20, FR-26 | out | the path to promotion and the specification and benchmark of a workflow stay as they are; improving graphs in the editor (OC-9) does not change them |
| FR-41, FR-42 | in | the context-graph builder and the reading of the confirmed part (G-V4.BUILDER, D-380); was out as goal C |
| FR-43 | out | the skills window is goal B; the graph app is the editor of this goal |
| FR-39, FR-44 | out | goal D (debates, benchmarks, review of exchanged transforms) |
| NFR-1, NFR-2, NFR-4, NFR-5, NFR-7 | out | device range, small-model strategies, honest confidence, privacy and efficiency are not changed by the rework (the loader is measured inside OC-7) |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-2.1 API and accounts | real |  |
| N-2.3 Workflow management (library, graph model, snapshots, toolbox) | real | library, snapshots, toolbox |
| N-2.4.1 Pipeline runner (graph run, converter) | real | the runner and the converter |
| N-2.4.2 Tools and sandbox | real | contained space for code steps |
| N-2.4.3 Run log | real | run record, a run's context graph |
| N-3.1 Storage layer (files and PostgreSQL backends, copy) | real | both backends |
| N-3.2 Workflows and context graphs (graph tables, rules) | real |  |
| N-3.3 Memories, history, feedback (record tables) | real | new tables for the edit log and the arrangement |
| N-4.1 Evaluation (suites, harness) | real | the equivalence suites |
| N-5 Graph app (page, vendored vis-network) | real |  |
| N-6 Context-graph builder (new; a workflow on the runner, no container of its own, D-520) | real | new part |
| local model server with the pinned models (Ollama) | real | the pinned models; scripted replies in the unit tests |
| compose stack and web routing (Caddy) | real | one origin for page and backend |

## Frozen requirements
| Requirement | Shared by | Reason |
|---|---|---|
| IF-102 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the storage layer interface, read by both groups; changes only by a joint amendment (TRANSFER, merged at `f6ccde75`, needed no IF-102 change, D-460, D-553) |
| IF-104 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the graph interface for the app; IF-104 v2 is written at G-V4 level (D-368) and shared with VIEW, EDIT, REPLAY and CONTEXT |
| IF-203 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the workflow library interface, used by storage and by the run |
| IF-301 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the graph tables; scoped record IDs and the rules refusal live here (D-368) |
| REQ-API-014 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the workflow and graph routes of the backend |
| REQ-API-016 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | graph routes under the session, author of a version |
| REQ-BE-076 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the backend reads graphs through the library |
| REQ-SLY-012 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the storage notices after a write |
| REQ-WFM-026 | G-V4.GRAPHSTORE, G-V4.GRAPHAPI | the library keeps the versions of workflows and context graphs |

The new shared items are frozen when Plan step 1b writes them: IF-104 v2, the scoped record IDs and their refusal (IF-301), the one rule set of eight rules, and the arrangement record. Until then they are named in `consistency-review.md` section 4.

## Joint amendments
| Amendment          | Interface                                                                                                                                                                                                                                                                     | Author          | Agreed by                                                                                                                                                | State                                                                                                                                                                                                                        |
|--------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| A-210 (with A-226) | IF-104 v3                                                                                                                                                                                                                                                                     | G-V4.EDIT       | G-V4.VIEW, G-V4.REPLAY, G-V4.CONTEXT, G-V4.EDITPLUS (D-612)                                                                                              | agreed 2026-11-28; applied by the parent (owner-run) before EDIT's red tests; applied on `goal/v4.edit`, reaches `goal/v4` with EDIT's merge (Commit 2026-11-29)                                                                 |
| A-211              | VIEW's protected check TC-GA-039 (REQ-GA-043 changed)                                                                                                                                                                                                                         | G-V4.EDIT       | the owner for VIEW (D-670)                                                                                                                               | approved 2026-11-28, installed `8a3c63b7`; applied on `goal/v4.edit`, reaches `goal/v4` with EDIT's merge (Commit 2026-11-29)                                                                                                      |
| A-213              | IF-104 v3 (`change_header` played back, the first header field named; golden 15 extended, both v3 mocks)                                                                                                                                                                        | G-V4.EDIT       | the owner (D-680 to D-682); CONTEXT's T-04 builds on it                                                                                                  | approved 2026-11-29 (`6cab4776`), installed `20974169`; applied on `goal/v4.edit`, reaches `goal/v4` with EDIT's merge (Commit 2026-11-29)                                                                                           |
| A-225 (with A-228) | IF-301 v6 (the header of a context graph, the field language, the eight rules of the context kind, `toolbox_id` not empty; golden 37 to 42; A-228: contradictory field lists not in the field language)                                                                         | G-V4.CONTEXT    | G-V4.VIEW (D-642), G-V4.EDIT (D-643), G-V4.GRAPHAPI.RUN (D-644); A-228 the owner (D-652)                                                                 | agreed 2026-11-28; applied by the parent (owner-run) after RUN's merge: test material `d73f714f`, contract text `1dba330d`, A-228 `59cb3dea`; applied on `goal/v4.context`, reaches `goal/v4` with CONTEXT's merge (Commit 2026-11-30) |
| A-230              | IF-104 v3 (the context entry of `kinds` editable, golden 16 for golden 13, golden 17: route 8 names the record check's refusal, TD-120's target; both v3 mocks and suites) and EDIT's and VIEW's checks that follow from it                                                     | G-V4.CONTEXT    | the owner for EDIT and VIEW (D-655 to D-659)                                                                                                             | approved 2026-11-29, installed `b4067cf0`; applied on `goal/v4.context`, reaches `goal/v4` with CONTEXT's merge (Commit 2026-11-30)                                                                                                |
| A-270              | IF-104 v3 (golden 11 and 12 copy `step.write`, the suites' `plan.b` with the one step `var.b`, the answer key `copy` of routes 9, 10, 11, 14 while a copy is set, route 14's refusal order in both v3 mocks); EDIT's TC-GA-057, 072, 075; TRANSFER's TC-API-066 (REQ-API-066 changed) | G-V4.EDITPLUS   | G-V4.VIEW [X], G-V4.EDIT [X], G-V4.CONTEXT [X], G-V4.REPLAY [X], G-V4.GRAPHSTORE.TRANSFER [X] (the owner ticks each, `specs/mia/amendments/A-270-note.md`) | proposed 2026-11-29 (Plan step 4 of EDITPLUS), staged under `specs/mia/amendments/A-270/`; **applied** on `goal/v4.editplus` and merged into `goal/v4` as `7387efc4` (2026-12-13); the consumer boxes are the owner's to tick            |
| A-272              | CONTEXT's TC-GA-051 and BUILDER's TC-GA-201 expect the arrangement save after Keep (REQ-GA-143)                                                                                                                                                                               | G-V4.EDITPLUS   | the owner for CONTEXT and BUILDER                                                                                                                        | approved 2026-12-12; applied on `goal/v4.editplus`                                                                                                                                                                             |
| A-400              | IF-104 v4 (route 15 create, limits.label_chars in route 1, golden 18 to 20, v4 mocks and suites)                                                                                                                                                                              | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-29 on `goal/v4.ctxquality`; agreement of VIEW, EDIT, EDITPLUS, REPLAY and CONTEXT waits for the owner                                                                                                        |
| A-401              | EDIT's Shift-drag checks (REQ-GA-059 superseded by REQ-GA-219 and REQ-GA-220; TC-GA-054)                                                                                                                                                                                      | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-29 on `goal/v4.ctxquality`; agreement of EDIT waits for the owner                                                                                                                                            |
| A-402              | VIEW's and REPLAY's later-line checks (REQ-GA-013 and REQ-GA-123 superseded by REQ-GA-222; TC-GA-033, TC-GA-097)                                                                                                                                                              | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-29 on `goal/v4.ctxquality`; agreement of VIEW and REPLAY waits for the owner                                                                                                                                 |
| A-403              | CONTEXT's label check (TC-GA-048; REQ-GA-052 refined by REQ-GA-215)                                                                                                                                                                                                           | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-29 on `goal/v4.ctxquality`; agreement of CONTEXT waits for the owner                                                                                                                                         |
| A-408              | IF-104 v4, the ID rule of route 15 is a safe character set (`A-Z a-z 0-9 . - _ :`, golden 19, the v4 mocks and suites; REQ-API-107 revised)                                                                                                                                     | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-29 on `goal/v4.ctxquality`; agreement of VIEW, EDIT, EDITPLUS, REPLAY and CONTEXT waits for the owner                                                                                                        |
| A-409              | Route 1 of IF-104 v4 answers with `limits`: the whole-body checks of route 1 on the real backend tolerate it (TC-IF-104-26, TC-IF-104-27, TC-API-020; the characterization digests)                                                                                             | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-30 on `goal/v4.ctxquality`; agreement of VIEW waits for the owner                                                                                                                                            |
| A-348              | CONTEXT's label check (TC-GA-048): a step without a name shows its title (REQ-GA-215 revised, D-1087)                                                                                                                                                                         | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck                                                                                                                               | installed 2026-12-30 on `goal/v4.ctxquality` (`88ef6f4c`); agreed by the owner 2026-12-30                                                                                                                                        |
| A-412              | The findings of Verify S1b: IF-102 v11 refuses a lone surrogate (TC-IF-102-013, its mock), the wait of EDITPLUS's TC-GA-163, and S1b's own texts and checks (D-1090)                                                                                                          | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck | installed 2026-12-31 on `goal/v4.ctxquality` (`be4c2e97`, by the owner)                                                                                                                                                          |
| A-413              | The findings of the re-verification of S1b: IF-102 v12 refuses an ID too long for a file name (TC-IF-102-014, its mock), and S1b's own texts and checks (D-1092)                                                                                                              | G-V4.CTXQUALITY | [x] Mal'Dun Finsterschreck | installed 2026-12-31 on `goal/v4.ctxquality` (`176d6848`, by the owner)                                                                                                                                                          |
| A-260              | IF-104 v4 (routes 15 and 16, `steps[].step_trust`, the real `changed_since_trusted`, `reason` as stored, golden 18 to 20; new v4 mocks and suites beside v2 and v3; TC-IF-104-19 of v2 stays)                                                                                        | G-V4.GRAPHAPI.CODE | G-V4.VIEW [X], G-V4.EDIT [X], G-V4.CONTEXT [X], G-V4.REPLAY [X], G-V4.EDITPLUS [X] (the owner ticks each, `specs/mia/goals/G-V4.GRAPHAPI.CODE/amendments/A-260-note.md`) | proposed and installed 2026-12-29 (owner-run, `goal/v4.graphapi.code`); reaches `goal/v4` with CODE's merge                                                                                                                      |
| A-262 (with A-265) | IF-203 v6 (step trust: library `put_step_trust`, `step_trust_history`; Toolbox `fingerprint`, `trust_step`, `untrust_step`, `step_trust`, `changed_since_trusted`, `run_check`; golden 18 and 19; A-265: the settings of a step in the fingerprint; new v6 mock and suite, v1 to v5 untouched) | G-V4.GRAPHAPI.CODE | G-V4.EDIT [X], G-V4.REPLAY [X], G-V4.CONTEXT [X] (the owner ticks each, `specs/mia/goals/G-V4.GRAPHAPI.CODE/amendments/A-262-A-263-note.md`)                             | proposed and installed 2026-12-29 (owner-run, `goal/v4.graphapi.code`); reaches `goal/v4` with CODE's merge                                                                                                                      |
| A-263              | IF-302 v17 (the record table `step_trust`, golden 7; mock and suite changed in place as A-241 did for v16)                                                                                                                                                                       | G-V4.GRAPHAPI.CODE | G-V4.GRAPHSTORE.TRANSFER [X], G-V4.CONTEXT [X] (the owner ticks each; the owner may name other consumers)                                                              | proposed and installed 2026-12-29 (owner-run, `goal/v4.graphapi.code`); reaches `goal/v4` with CODE's merge                                                                                                                      |
| A-269              | IF-104 v5 (the content of A-260 with the routes 16 and 17 and golden 21 to 23; v4 is CTXQUALITY's create route, A-400) and IF-203 v6 (`run_check` with `sandbox_available` and the reason `no_sandbox`, TC-IF-203-025)                                                               | G-V4.GRAPHAPI.CODE | G-V4.VIEW [X], G-V4.EDIT [X], G-V4.CONTEXT [X], G-V4.REPLAY [X], G-V4.EDITPLUS [X], G-V4.CTXQUALITY [X] (the owner ticks each)                                         | proposed and installed 2026-12-30 (owner-run, `goal/v4.graphapi.code`, D-744); reaches `goal/v4` with CODE's merge                                                                                                               |
| A-422              | IF-104 v5: routes 18 and 19, the owner trusts the code tool (`code.python` only), golden 24 (TC-IF-104-042); nothing of v2 to v4 changes                                                                                                                                         | G-V4.GRAPHAPI.CODE | G-V4.VIEW [X], G-V4.EDIT [X], G-V4.CONTEXT [X], G-V4.REPLAY [X], G-V4.EDITPLUS [X], G-V4.CTXQUALITY [X] (the owner ticks each)                                      | proposed 2027-01-01 (D-747); reaches `goal/v4` with CODE's merge                                                                                                                                                               |
| A-423              | IF-104 v5: the trust routes answer `copy` while the routes read a copy; `sync_store` carries step trust (TC-CODE-019, 024)                                                                                                                                                         | G-V4.GRAPHAPI.CODE | G-V4.VIEW [X], G-V4.EDIT [X], G-V4.CONTEXT [X], G-V4.REPLAY [X], G-V4.EDITPLUS [X], G-V4.CTXQUALITY [X] (the owner ticks each)                                        | proposed 2027-01-01 (D-748); reaches `goal/v4` with CODE's merge                                                                                                                                                               |

## Agreement
| Subgoal                                     | Agreed by                   |       Date |
|---------------------------------------------|-----------------------------|------------|
| G-V4.GRAPHSTORE                             | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.GRAPHAPI                               | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.VIEW                                   | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.EDIT                                   | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.REPLAY                                 | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.CONTEXT                                | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.BUILDER                                | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.EDITPLUS (split from G-V4.EDIT, D-608) | [X] Stefan Reiterer (owner) | 2026-11-28 |
| G-V4.TINY                                   | [X] Stefan Reiterer (owner) | 2026-11-29 |
| G-V4.KOKORO (D-756, after all others)       | [X] Stefan Reiterer (owner) | 2026-12-01 |
| G-V4.REVIEWCTX (D-980, independent)         | [X] Stefan Reiterer (owner) | 2026-12-13 |
| G-V4.CTXQUALITY (D-1003, after REVIEWCTX)   | [X] Stefan Reiterer (owner) | 2026-12-19           |
| G-V4.DEPS                                   | [x] Mal'Dun Finsterschreck | 2026-12-23 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | gate passed 2026-11-20: the seven top-level specs approved (D-389 to D-391), the agreements to the split ticked, `consistency-review.md`, the carry-over of the prototype graphview decided (D-387, D-388) |
| Plan | open | |
| Implement | open | |
| Verify | open | |
| Commit | open | |
| Deploy | open | |
| Validate | open | the first test run, G-V5, to be defined when G-V4 closes (D-386) |
