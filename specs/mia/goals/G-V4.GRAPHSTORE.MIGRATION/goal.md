# Goal G-V4.GRAPHSTORE.MIGRATION – Migration of existing graphs and skills from stored graphs

Proposed 2026-11-20 by the owner (maldun), D-392: G-V4.GRAPHSTORE is cut into three smaller subgoals. The top-level requirements are those of the group's spec (`../G-V4.GRAPHSTORE/top-level-spec.md`), allocated below.

- Kind: subgoal
- Parent: G-V4.GRAPHSTORE
- Statement: The graphs that exist today are moved to the new stored form with a comparison report, the skills' pipelines are imported once into stored graphs, skills run from their stored graph and their runs say which graph they used, and snapshots restore stored graphs as they were.
- Exit criterion: OC-1 to OC-3 (tests still to be written in Plan)
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.graphstore.migration
- Subgoals: –
- Depends on: G-V4.GRAPHSTORE.CORE (save path, scoped IDs); G-V4.GRAPHSTORE.TRANSFER (the trial on a copy, the format marker of older sets); G-V4.GRAPHAPI.RUN (a skill with a stored graph runs from it, the run record's `graph` and `graph_version`)
- Status: Agreed
- History: agreed 2026-11-20; Plan and Implement by delegation (D-560), worktree `.claude/worktrees/goal-v4-migration` cut from `goal/v4` at `d3d449bb`; updated 2026-11-28 in Plan step 0 by delegation (D-560): OC-3's note corrected (SWITCH removes the old runner, D-474), scope refined (D-561, D-562); the update is to be agreed by the owner (Agreement)

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the graphs stored today, when they are moved to the new form, then each reads back as before and the owner can compare old and new before anything old is removed | OC-2 of G-V4.GRAPHSTORE |
| OC-2 | Given a snapshot taken before and one after the change, when the owner restores either, then the graphs are as they were at that snapshot | OC-3 of G-V4.GRAPHSTORE |
| OC-3 | Given a skill with a stored graph, when the owner runs it, then the run follows that graph and says which graph and version it used; a skill without one runs as before until it is imported, and its run says so (reworded by the owner, D-473: the path from a stored graph to a run is G-V4.GRAPHAPI.RUN's; corrected 2026-11-28 by delegation, D-562 (1): G-V4.GRAPHAPI.SWITCH removes the old runner, D-474, and a skill without a stored graph runs on its converted graph or on the old runner as today) | OC-6 of G-V4.GRAPHSTORE |

## Scope
Inside the scope of G-V4.GRAPHSTORE (`../G-V4.GRAPHSTORE/goal.md`). The new requirements of the group's top-level spec that this part takes are named in "Source"; they are listed here when Plan step 1b writes them into `requirements.md`.

| Item | In/Out | Reason |
|---|---|---|
| FR-47 | in | snapshots capture stored graphs and restore one as a new version (OC-10 of G-V4; D-561 (1), (2)) |
| FR-36 | out | a skill record carries a chat command; no skill defines one, and a written command would register a new chat command; `Core` finds a skill's graph by `<pipeline>@<version>` (REQ-RUN-042); withdrawn by delegation, D-571 |
| FR-45 | partly | the converted pipelines become an import path (FR-61, FR-62); the import is used for the six skills with equivalence suites; the nine user-interface skills are imported by G-V4.GRAPHAPI.SWITCH (D-562 (2)) |
| FR-40, FR-30, NFR-8, REQ-GA-008 | out | the stored truth and the transfer are the other two parts |

Also out (D-562): retiring the IF-104 v1 routes and the reading code of the document form (their own amendment after the owner confirms the migration, D-368 (2)); the removal of the old runner (SWITCH, D-474); the contents and editing of context graphs (CONTEXT; none are stored today, D-429, D-639 F4).

Deferrals settled here (owner, D-561 (4); the owner signs the changed records at the plan gate): TD-96, TD-97, TD-99, all triggered at SWITCH's Plan before.

## Source
Group spec FR-61, FR-62; decisions D-361, D-373, D-374, D-473, D-474, D-560 to D-562; the read-only survey of 2026-11-28 (in D-562).

## Dependencies and bounds
| Item | Real or stand-in | Note |
|---|---|---|
| the owner's live data (files `data/db` on the host, or the volume `mia-data` of the container) | real, owner only | the trial runs on a copy; the real move and the removal of the old rows are the owner's (D-560) |
| IF-203 v4 (snapshots of stored graphs, D-561 (1)), IF-302 (a `migrate` entry in `graph_changes`, D-561 (2)) | real | amendments A-240 (joint, IF-203 is frozen at G-V4) and A-241, installed by the owner's script |
| the six converted skill graphs (`tests/fixtures/graphs`) and RUN's stored-graph baselines (D-495) | real | the import's checks; no model run is needed for the migration |
| hard bounds | – | none expected; settled in the high-level spec |

## Split check
| Suggestion | Decision (split / keep together) | Reason | Date |
|---|---|---|---|
| cut snapshots (FR-47, OC-2) from the move and the import | keep together (by delegation, D-562 (8)) | OC-2 is the snapshot before and after the move; both use the same record of where each new graph version came from (D-561 (2)); the expected cut is about seven tasks, inside one plan | 2026-11-28 |
| cut retiring the document form (IF-104 v1, `graph_rules.py`, the library kinds `workflows`, `context_graphs`) | split off, out of scope (by delegation, D-562 (6)) | D-368 (2) already gives it its own amendment after the owner confirms; MIGRATION only stops the writers of the document form | 2026-11-28 |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-3.1 Storage layer (files and PostgreSQL backends, copy) | real | the trial on a copy, the removal of the old rows (owner) |
| N-3.2 Workflows and context graphs (graph tables, rules) | real | save path and rules of the moved and imported graphs |
| N-2.3 Workflow management (library, graph model, snapshots, toolbox) | real | the move and its report, the import, snapshots, the skill record |
| N-2.4.1 Pipeline runner (graph run, converter) | real | the converter as the import's source; the run record says which graph was used or why none |
| N-2.4.3 Run log | real | the run record of a run without a stored graph says so (additive, as RUN's two fields) |
| local model server with the pinned models (Ollama) | stand-in | scripted replies; no model is needed for the migration |

## Agreement
| Subgoal                                                        | Agreed by                   |       Date |
|----------------------------------------------------------------|-----------------------------|------------|
| G-V4.GRAPHSTORE.MIGRATION                                      | [x] Stefan Reiterer (owner) | 2026-11-20 |
| G-V4.GRAPHSTORE.MIGRATION, update of 2026-11-28 (D-561, D-562) | [X] Stefan Reiterer (owner) | 2026-11-28 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | the group's research, spikes and top-level spec (approved 2026-11-20, D-389, D-390) |
| Plan | done | plan gate ticked by the owner 2026-11-28/29 (`plan.md`, "Plan gate"); red tests, A-240 and A-241 installed (`6a83c828`), tag `plan-baseline-migration`; TD-96, 97, 99 closing sign-offs ticked. Record: started 2026-11-28 on `goal/v4.graphstore.migration` from `goal/v4` at `d3d449bb`, by delegation (D-560); step 0: owner points D-561, delegated points D-562; step 1a: `high-level-spec.md` reviewed by group by delegation (D-563), the owner's box open; step 1b: `requirements.md` (36) reviewed by group by delegation (D-564), the owner's signatures open; step 2: model parts and notes, A-240 and A-241 drafted (D-565); step 3: `test-spec.md` (29 checks, SMOKE-MIGRATION-001) and `test-requirements.md` (TR-MIGRATION-001 to 012) reviewed by group by delegation (D-566), the owner's signatures open; step 4: red tests staged with `tools/apply_amendment_a240.sh` (D-570), findings D-571 (REQ-WFM-220 withdrawn, FR-36 out); step 5: `plan.md` (six tasks, D-572) | |
| Implement | done | 2026-11-29 by delegation (D-560): T-01 `9eaed472`, T-02 `f0ac320b`, T-05 `f7163166`, T-06 `1736ea32`, T-03 `483754ef`, A-243 code `84e8f6ed`, T-04 `4190e499`; amendments A-242 (fixtures `45260553`) and A-243 installed by the owner (`c7b89a25`); findings F-1 to F-3 (D-574 to D-577); regression set on `4190e499`: unit suite 2702 OK, every acceptance script green but the two known reds (`test_decide_guard.py`, `test_judge_calibration.py`). Log: `implementation-log.md` |
| Verify | done | `verification-report.md`: Verify 2026-11-29, fix rounds (A-244, A-245, R-2), re-verify of the second fix round 2026-12-01 (`f9fbc2f5`, all six checks pass, R-3 low, fixed in Commit); verdict ticked by the owner 2026-12-01 (`5df439db`) |
| Commit | done | merged into `goal/v4` by the owner 2026-12-01: `1165b2a7` (merge request `merge-request.md`; `goal/v4` merged in `efdbb310`; REQ-RUN-060/TC-RUN-060 renumbered to 065, D-582, A-246; requirements moved into N-2.3, N-3.1, N-3.3, N-2.4.1 `63412e64`; TR-MIGRATION-001 to 012 and TD-96, 97, 99 by the owner's script `aa958751`; 41 requirements Verified on the owner's word `8757f74a`); living MVP refreshed to dev+1165b2a7 (`916e393e`); V-13 after the BUILDER merge fixed by A-247 (D-583: an old context graph is refused by design), re-Verify 2026-12-06 pass (`6c1c7c26`), merged into `goal/v4` by the owner 2026-12-06 (`64d04d8a`), migration checks green on `goal/v4` |
| Deploy | open | |
| Validate | open | the first test run, G-V5 (parked, D-386) |
