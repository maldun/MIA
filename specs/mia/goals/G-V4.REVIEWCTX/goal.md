# Goal G-V4.REVIEWCTX – First context graphs for the review skill and the owner's fields of expertise

Proposed 2026-12-13 by the owner (maldun), D-980 (questionnaire of the same day). Draft for Explore and Plan; no requirements or tests exist yet.

- Kind: subgoal
- Parent: G-V4
- Statement: The review skill reads its first stored context graph, and the owner's fields of expertise each have a context graph of their own, all made with the existing builder and graph editor and without new code.
- Exit criterion: OC-1 to OC-5 (tests still to be written in Plan)
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.reviewctx
- Worktree: `.claude/worktrees/goal-v4-reviewctx`, from `goal/v4` at `81f49212`
- Subgoals: –
- Depends on: G-V4.CONTEXT and G-V4.BUILDER (both merged into `goal/v4`: the context profile, the builder workflow, steps reading the confirmed part of a named graph), G-V4.GRAPHSTORE.MIGRATION (the stored form in the owner's store); for OC-1 since 2026-12-19: G-V4.CTXQUALITY, slice S3 (FR-139 there: the five graphs built with the improved builder and confirmed by the owner; D-1003 (2))
- Independent of: every other open line of G-V4 (EDITPLUS, GRAPHAPI.CODE, KOKORO, CHATPIPE); it only uses what is merged
- ID blocks (owner's choice of 2026-12-13, shifted to the next free ranges because KOKORO and BUILDER hold the offered ones): D-980 to D-999, A-330 to A-339, TD-170 to TD-179
- Status: Agreed
- History: Agreed confirmed in Emacs on 2026-12-13; 2026-12-19 slice 1 (the five graphs, OC-1) moved to G-V4.CTXQUALITY at the owner's decision (D-1003 (2)), recorded by the agent at the owner's request

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given the owner's field list, when the owner opens the graph app, then each field of expertise has its own stored context graph, with its categories, relations and budget in the header, and every item the review skill may read is confirmed by the owner and carries its source | FR-41, FR-42 of G-V4.BUILDER |
| OC-2 | Given a review run, when its workflow step names a field's context graph, then the step reads the confirmed part within its token budget and the run records which graph and version it read | OC-3 of G-V4.BUILDER |
| OC-3 | Given the review skill's own context graph, when the owner changes it in the editor, then the same checks, versions and restore apply as for any graph and the next review reads the new version | OC-1 of G-V4.CONTEXT |
| OC-4 | Given the branch of this subgoal, when its diff against `goal/v4` is read, then it holds specification and stored graph data only: no Python, JavaScript or skill-runner code changed; where a step needs a setting, it is a change of a workflow graph or skill file made through the existing tools | owner 2026-12-13 |
| OC-5 | Given a working review and a new field the owner wants covered, when the owner builds its graph and enters it in the list of fields, then reviews on that field read it and no skill, workflow or program file has changed | NFR-035 (amendment D-986, waits for the owner's re-agreement) |

## Source
The owner's request of 2026-12-13 (D-980): the first context graph for the review skill, plus context graphs for the owner's fields of expertise, built only by manipulating graphs. Fields of expertise (decided in the questionnaire): optimisation, signals, numerical analysis and algebra (the applied-mathematics list of RV52, `ui/REQUIREMENTS_RESEARCH.md`), plus the review skill's own graph (what a review needs to know). Explore may add or remove fields at the interview. Review skill: `skills/review_*.md`, pipelines `library/pipelines/review.*`.

## Dependencies and bounds
| Item | What | Source |
|---|---|---|
| Read stage | `code.read_context` and the descriptor `descriptor.context` {graph, version, budget} (D-529) | `../G-V4.BUILDER/requirements.md` |
| Builder | skill `context_build`, pipeline `context.build@1` | G-V4.BUILDER |
| Models | the pinned light and full models of `eval-spec.md`; no new pin | `eval-spec.md` model pins |
| Hard bounds | none new: a run keeps the limits it had (NFR-033) | `top-level-spec.md` |

## Split check
| Signal | Finding | Decision | Date |
|---|---|---|---|
| size | 6 FR, 3 NFR, 1 STAB; about 10 requirements and 8 tasks expected: under the size signals | keep as one subgoal | 2026-12-13 (agent's suggestion) |
| outcome nobody can try before the end | the field graphs (OC-1) can be used and judged before any skill changes | three slices inside the subgoal: graphs, review skills, research (D-982 (2)) | 2026-12-13 (owner) |
| quality of the graphs | slice 1 showed the builder's proposals are often not worth confirming (literature log as source, titles and off-topic works as items; A-334) | slice 1 moves to G-V4.CTXQUALITY (its FR-139, slice S3); slices 2 and 3 stay here | 2026-12-19 (owner, D-1003 (2)) |

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`). Items come from the top-level items FR-41 and FR-42 (G-V4.BUILDER); this subgoal adds no new top-level item unless Explore finds one.

| Item | In/Out | Reason |
|---|---|---|
| Context graphs per field of expertise (4) and for the review skill (1) | moved | to G-V4.CTXQUALITY (FR-139, slice S3, D-1003 (2)): built there with the improved builder and confirmed by the owner; this subgoal reads them |
| Naming the graph in the review workflow's step | in | a change of a workflow graph through the editor; Explore checks that the review pipeline can name a graph without a code change (OC-4) |
| Builder runs on the owner's documents | in | first slice of BUILDER (documents and manual entry) |
| Any code change (builder, editor, runner, review skill code) | out | OC-4; a gap found in Explore is reported to the owner as a finding, not fixed here |
| Runs, reviews and web results as sources of graph content | out | a later BUILDER slice (D-381) |
| Quality bar for proposals (NFR-23 samples) | partly | applies where the builder proposes items; manual entries carry their source note |
| Eval criteria for review quality with a graph | out | not decided here; an informative before/after run on the dev split may be added in Plan |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-5 Graph app (editor, context profile) | real | used as it is |
| N-6 Context-graph builder (BUILDER workflow) | real | used as it is, with the owner's documents |
| N-3.2 Graph tables / stored graphs | real | the owner's store; no schema change |
| Review skill and its pipelines | real | only the context-graph reference of a step may change |
| Ollama with the pinned models | real | builder and review runs; sessions are told before a long real run |

## Open questions for Explore
1. Which documents feed each field's graph (the owner names them; nothing is assumed).
2. Whether the review pipeline's steps can name a context graph today (D-527: a step may name its own graph or none), or whether it needs a skill-version bump only.
3. Whether the field graphs are separate graphs or one graph with categories (D-632: categories, relations and budget are per graph, so separate graphs are the default).
4. Where the stored graphs live for the release: the owner's store after MIGRATION's import (SMOKE-CONTEXT-001 is to be run again then, D-863).

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.REVIEWCTX | [X] Stefan Reiterer (owner) |2026-12-13 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | 2026-12-13: `research.md`, two questionnaires (D-981, D-982), `top-level-spec.md` (FR-122 to FR-127, NFR-031 to NFR-033, STAB-007) signed by the owner with `requirement-sign` the same day, `architecture.sysml` checked; no prototype (D-982 (4)) |
| Plan | done | 2026-12-13: spike R-5, high-level spec (approved), requirements REQ-RCX-001 to 034 (approved), the model (step 2), test spec (step 3), test requirements A-330 (installed), red tests A-331, spikes S-1 to S-5, `plan.md` (step 5); plan gate signed by the owner (`613b84cb`); goal agreement signed (`ec325b14`) |
| Implement | done | 2026-12-13: T-01 to T-06, `implementation-log.md`, handover `handover-2026-12-13-implement-done.md` (`1bd334c8`); A-333 installed (`f98913ba`); the graphs of slice 1 are no task (owner's work, moved to G-V4.CTXQUALITY on 2026-12-19) |
| Verify | done | 2026-12-13: `verification-report.md`, verified with open items (F-1 to F-6), approved by the owner (`07b5a126`) |
| Commit | done | 2026-12-14: `goal/v4` merged into the branch (`ed39aecb`), `merge-request.md` (`9cbc05e0`), merged into `goal/v4` by the owner (`cfa9e15b`, 2026-12-14); later record updates merged on 2026-12-19 (`3f287b58`, at the owner's request, executed by the agent); the post-merge hook refreshed the living MVP to `dev+3f287b58` (`13a30910`) |
| Deploy | open | waits for G-V4.CTXQUALITY slice S3 (the five graphs, D-1003 (2)); the slice 1 run of 2026-12-19 is superseded there |
| Validate | open | waits for Deploy (VAL-017 to 019 and INFO-RCX-001 need confirmed graphs) |
