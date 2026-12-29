# Goal G-V4.BUILDER – Tool to build context graphs

Proposed 2026-11-20 by the owner (maldun), D-380: a subgoal for the context-graph builder (goal C of iteration 2: FR-41, FR-42, node N-6), which G-V4.CONTEXT deliberately left out (D-379). Draft for Explore and Plan; no requirements or tests exist yet.

- Kind: subgoal
- Parent: G-V4
- Statement: The owner can build up a context graph from documents and manual entry (runs, reviews and web results follow in a later slice, D-381) with a tool that proposes items with their source, lets the owner confirm them, and lets only confirmed items be read by steps.
- Exit criterion: OC-1 to OC-5 (tests still to be written in Plan; OC-5 approved 2026-11-24, D-520)
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.builder
- Subgoals: –
- Depends on: G-V4.GRAPHSTORE (context graphs in the stored form), G-V4.CONTEXT (its first slice, D-429 (2), D-635: the context profile with per-graph categories, relations and budget in the header, the rule set, manual entry with source notes), G-V4.VIEW, G-V4.GRAPHAPI.RUN (runs from stored graphs; the builder is a workflow, D-520)
- Status: Agreed

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a document the owner adds, when the builder runs, then it proposes items, relations, definitions and stated facts, each with the passage it comes from, and no step reads a proposal before the owner has confirmed it | FR-42 |
| OC-2 | Given the proposals built from documents, when the owner marks random samples of the proposals, then the proposals meet the owner's quality bar for right and invented items, separately for items and relations and for definitions and facts (the sample sizes and limits are those of NFR-23 in the top-level spec) | FR-42 (owner's bar of 2026-11-05, sample plan of 2026-11-07) |
| OC-3 | Given a confirmed context graph, when a skill whose workflow or step names it runs (a step may name its own graph or none, D-527), then the step reads the confirmed part within its token budget (a tested or trusted skill the version it pinned, a draft the latest) and the run records which graph and version it read (reworded with the pin, D-522) | FR-41 |
| OC-4 | Given the builder with its limits, when a document is too large or too slow, then the builder stops at the limit and says so | FR-42 |
| OC-5 | Given the builder, when the owner opens it, then its steps are a workflow shown, checked and versioned like any other, and every builder run is recorded like any other run (approved 2026-11-24, D-520) | FR-42 (the builder's own TLS, provisional id 110) |

## Source
`specs/mia/requirements.md` FR-41, FR-42; `specs/mia/explore-skill-rework/` (interview rows 18 and 21, `spikes.md` spike C, `n6-sample-plan.md` with the candidate FR-42 text, evidence 113 right and 0 invented of 120 on branch `explore-n6-sample`). Spike C decided: LightRAG is not the builder (7.7 % invented, bar 5 %); the base is an own builder. Node N-6 is standalone with its own container (NFR-9).

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`). Items are the existing top-level items and requirements; the new items of this subgoal's top-level spec (FR-48 and later) are listed here when Plan step 1b writes them into `requirements.md`.

| Item | In/Out | Reason |
|---|---|---|
| FR-41 | in | context graphs with categories as schemas, reading the confirmed part within a budget (FR-104) and the pin of a version by a tested or trusted skill; the stale mark of testbenches goes with FR-44 (out of G-V4, D-522) |
| FR-42 | in | the builder: proposals with source, confirmation, limits, the builder as a workflow, duplicates shown as one item (FR-98 to FR-103, FR-105, FR-110, FR-111 proposed D-523, NFR-23 to NFR-25) |
| FR-30 | out | the stored form is G-V4.GRAPHSTORE, editing G-V4.CONTEXT |
| NFR-3 | out | untrusted input for the builder is handled by NFR-25 of its spec; the graph-side rule is G-V4.GRAPHAPI |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-6 Context-graph builder (new; its workflow, checks and command; no container of its own, D-520, D-534) | real | the builder's workflow, its checks, the build route's result and the command for files and folders |
| local model server with the pinned models (Ollama) | real | the pinned light model; scripted replies for unit tests |
| N-3.2 Workflows and context graphs (graph tables, rules) | real | context tables for the confirmed graph |
| N-2.4.1 Pipeline runner (graph run, converter) | real | runs the builder's workflow (D-520); a step reads the confirmed part within its budget |
| N-5 Graph app (page, vendored vis-network) | real | small changes in the editor (D-534): proposed items drawn differently, 'confirm selected', 'Build from file', the original proposal beside the item |
| documents | stand-in | the owner's sample documents and the marked samples |

## Open points
- **Pinned context graph and stale testbenches (FR-41, last part; FR-44).** FR-41 says a tested or trusted skill pins the version of its context graph, a draft follows the latest, and a new version of a context graph marks the testbenches of the skills that name it as stale. No requirement covers this yet. Today a skill names its context graph by ID only (REQ-WFM-040), a workflow graph names a testbench ID that nothing reads (REQ-WFM-044, REQ-GTB-017), and the six eval suites are linked to their skills in code (`SUITE_OF`). From G-V4.CONTEXT on, the owner can keep new versions of a context graph, so this matters as soon as a skill reads its context graph (FR-104, in this goal). Noted by the owner's request in G-V4.CONTEXT's Plan, 2026-11-28. **Decided (D-522):** the pin here with FR-104, the stale mark with FR-44.

- **Claude as a model for the builder (idea, D-873).** The owner asked whether Claude (through Claude Code or the API) could be a model of the builder. Not in this goal: NFR-24 keeps documents on the host and CLAUDE.md sends no confidential data to a remote model. Candidate for a later goal: a remote model chosen per run for documents the owner marks as shareable, with its own pin, its own samples of at least 120 per kind against NFR-23, and its costs. The builder's model steps stay behind IF-103, so it can be added without rework.

## Split check
9 top-level items in scope (FR-41, FR-42 refined by FR-98 to FR-105 and FR-110; NFR-23 to NFR-25), one over the signal of about 8. Proposed cut: FR-104 with the pin as a sibling (reading touches the runner, not N-6). Decided **keep together** (D-522): one user task, one node, supervised; FR-104 is the goal's last task.

## Numbers
Decisions D-522 to D-539, amendments A-290 to A-300 (A-300: D-888), deferrals TD-150 to TD-159 (D-522).

## Agreement
| Subgoal | Agreed by | Date |
|---|---|---|
| G-V4.BUILDER | [x] Stefan Reiterer (owner) | 2026-11-20 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | `top-level-spec.md` approved 2026-11-20 (D-389 to D-391) |
| Plan | done | plan gate ticked by the owner 2026-11-29 (`plan.md`, D-880); condition: A-294 (editor checks TC-GA-200 to 208, TC-CGB-050) after CONTEXT's merge; tag `plan-baseline-builder` |
| Implement | done | T-01 to T-09, `implementation-log.md` (2026-12-01); TC-CGB-051 green on the real model (D-944); open: SMOKE-BUILDER-001 after the merge (D-944), feedback slices 1 and 2 with the owner (`deployment/feedback/builder-slices-protocol.md`) |
| Verify | done | `verification-report.md`: rounds one and two and two re-Verifies; the owner ticked "Verified with accepted deviations" 2026-12-05 (`6eb5b5f3`) |
| Commit | done | merged into `goal/v4` by the owner on 2026-12-05: `e195f436`; merge request `merge-request.md`; checks on `goal/v4`: unit 2828 OK, acceptance 108 of 112 modules green (4 known reds: V-9 two, V-13 two), node 427 tests 0 fail |
| Deploy | done | 2026-12-29, living MVP `mia-live` (dev+bd086898): preflight green (pins, V-6 settled), SMOKE-BUILDER-001 green, TC-CGB-051 green on the deployed image; smoke findings 1 to 3 fixed by A-318 (`fb7faf14`); feedback slices 1 and 2 done (`deployment/feedback/builder-slices-2026-12-29.md`, FB-024 to FB-031 to G-V4.CTXQUALITY); `deployment-record.md` |
| Validate | open | the first test run, G-V5 (parked, D-386) |
