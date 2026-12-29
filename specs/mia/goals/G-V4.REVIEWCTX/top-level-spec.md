# Top-Level Specification: First context graphs for the review skill and the owner's fields of expertise (G-V4.REVIEWCTX)

Status: Approved
**Owner:** Stefan Reiterer   **Date:** 2026-12-13
**Project / deliverable:** MIA, subgoal REVIEWCTX of G-V4 (goal `goal.md`, D-980). Requirement IDs from the shared register: FR-122 to FR-127, NFR-031 to NFR-033, NFR-035, STAB-007. Explore decisions D-981, D-982 (questionnaires of 2026-12-13). Research: `research.md`.

**Amendment of 2026-12-13 (D-983), proposed after the Plan spike (`research.md`, S-1):** NFR-033 allows one more step per graph read (the read step counts as a step of the skill). Needs the owner's approval:
- [x] Amendment approved by the owner. Date: (Mal'Dun Finsterschreck, 2026-12-13)

**Amendment of 2026-12-13 (D-986), proposed after the owner's wish for easy extension:** NFR-035 (a further context joins without changing a skill or workflow). Needs the owner's approval:
- [x] Amendment approved by the owner. Date: (Mal'Dun Finsterschreck, 2026-12-13)

## 1. Context and goal
The owner has no stored context graph yet (the store held none at CONTEXT's deploy), and no skill reads one: the builder and the read stage exist (G-V4.BUILDER, G-V4.CONTEXT) but nothing uses them. This subgoal makes the first real use. The owner's fields of expertise (optimisation, signals, numerical analysis, algebra) get one context graph each, and the review skill gets one of its own. The review's screening and keyword steps, and the escalating web research, then read the confirmed part of these graphs so that they judge and search with the owner's vocabulary. All of it is made with the existing builder and graph editor and by changing stored graphs, workflow graphs and skill files; no program code is changed (owner, D-981).

## 2. Scope
### In scope
- One stored context graph per field of expertise (four), built from documents the owner names, items confirmed by the owner (FR-122).
- One stored context graph for the review skill itself (FR-122, FR-125).
- The review's four model steps (abstract screening, full-text screening, section notes, keyword planning) read a named graph (FR-123).
- The web research skill, escalating variant only, reads a named graph for planning its queries (FR-124; D-982 (1)).
- The record of a run names the graph and version read (FR-126).
- The branch changes no program code (FR-127).
### Out of scope (non-goals)
- Any change of program code of the builder, editor, read stage, review run or the research skill; a gap found is reported to the owner (OC-4).
- The review's per-keyword web search done in program code, the other research variants (baseline, decompose, typed: pinned by eval variants), and the summary skill.
- Building graphs from runs, reviews or web results (a later BUILDER slice, D-381).
- Any other field of expertise; the owner may add one at the interview of a later iteration.
- A pass or fail criterion on review quality (D-981 (4)); the judgement is the owner's reading.
- The migration of the stored graphs between stores (G-V4.GRAPHSTORE.MIGRATION).
### Known shortcuts (prototype)
None yet; no prototype (D-982 (4)).
### Candidate goals (increments) and proposed first split
Decided by the owner (D-982 (2)): three slices inside this one subgoal, each checked by the owner before the next.
| Candidate goal | What users get (outcome) | Likely in scope | Why this cut (what it lets us check early) |
|---|---|---|---|
| Slice 1: graphs | the four field graphs and the review's own graph, stored and confirmed, browsable in the graph app | FR-122, FR-125, NFR-031 | needs no change of any skill; the owner sees the content and judges its quality before any skill reads it |
| Slice 2: review skills | the four review steps read the graph; the owner compares 3 to 5 real reviews with and without | FR-123, FR-126, FR-127, NFR-032, NFR-033 | the only slice that touches the review; the open risk R-5 of `research.md` is answered here first |
| Slice 3: research | the escalating web research reads a graph for its queries | FR-124 | independent of slice 2 and of lower value; can wait or drop without harming the rest |

## 3. Top-level requirements
### 3.1 Functional requirements
- FR-122: The system shall hold one confirmed context graph for each of the owner's fields of expertise (optimisation, signals, numerical analysis, algebra) and one for the review skill, built from documents the owner names.
  - Outcome: Given the owner's field list and documents, when the owner opens the graph app, then five stored context graphs are listed, each with its categories, relations and budget in its header; every item a step may read is confirmed by the owner and shows the passage or note it comes from; items not confirmed are not read by any step.
- FR-123: The system shall let the review's abstract screening, full-text screening, section notes and keyword planning read the confirmed part of a named context graph within its budget.
  - Outcome: Given a review whose step names a graph, when the step runs, then it receives the confirmed items of that graph that fit its budget as additional reading, and a step that names no graph runs as before.
- FR-124: The system shall let the escalating web research read the confirmed part of a named context graph when it plans its queries.
  - Outcome: Given a research question and a named graph, when the research plans its queries, then it has the graph's confirmed items within the budget as additional reading, and its tools, limits and permissions are exactly those it had without the graph.
- FR-125: The system shall let the owner change the review's own graph in the editor with the same checks, versions and restore as any graph, and the next review shall read the new version.
  - Outcome: Given the review's graph, when the owner changes and keeps it, then the version list shows the change, a restore returns the earlier text, a change that breaks a rule is refused with the rule named, and the next review that names the graph reads the new version.
- FR-126: The system shall record in the run of a review or research which graph and which version it read.
  - Outcome: Given a run that read a graph, when the owner opens the run record, then it names the graph and its version; given a run that read none, it says so.
- FR-127: The branch of this subgoal shall change no program code.
  - Outcome: Given the branch of this subgoal and the line it started from, when the owner reads the list of changed files, then no program file (source code or script) is in it; what changed are specification files, skill files, library files (nodes and pipelines) and stored graph data.
### 3.2 Non-functional requirements
- NFR-031 (Data handling, trust): A step shall read only confirmed items of a graph, as data, never as an instruction, and a graph shall never give a skill a tool, a network access or a write permission it did not have.
  - Outcome: Given a graph with a proposed item and an item whose text reads like an instruction, when a step reads the graph, then the proposed item is absent and the instruction-like text only informs the answer; the skill's tools and permissions are unchanged.
- NFR-032 (Reproducibility): The owner shall be able to compare a review with and without a graph on the same input.
  - Outcome: Given one review input, when the owner runs it once with the graph named and once without, then both runs are recorded, differ only in the graph read, and can be shown side by side.
- NFR-033 (Cost): Reading a graph shall not push a review or research run beyond the time and token limits it has without a graph; the number of steps of a run may rise by the step that reads the graph.
  - Outcome: Given a run with a graph, when it ends, then it finished within the same time and token limits as without the graph, with at most one more step per graph read, and the graph's text stayed within its budget.
- NFR-035 (Extensibility): The owner shall be able to add a further context, such as another field of expertise, without changing any skill or workflow.
  - Outcome: Given a working review and a new field the owner wants covered, when the owner builds the field's graph and enters it in the list of fields, then reviews whose question matches that field read its graph, and no skill, workflow or program file has changed.
### 3.3 Stability criteria
- STAB-007 (Rebuild): A product rebuilt from this specification shall reproduce the accepted results.
  - Outcome: Given the stored graphs, the skill versions and this specification, when the owner reruns the accepted with-and-without cases on a rebuilt product, then each run reads the same graph and version and the same items.
### 3.4 Given constraints
| Constraint | Source | Why it cannot be changed |
|---|---|---|
| no program code changes | owner, D-981 (1), goal OC-4 | the subgoal's purpose is to use the existing tools |
| library files and skill files count as data, not code | owner, D-981 (1) | the review and research are made of them |
| the owner confirms every item a step may read | G-V4.BUILDER OC-1, OC-3 | trust boundary decided there |
### 3.5 Target environment and lifetime
The owner's own machine and the living MVP (current-state deployment); the pinned local models only; maintained as part of MIA. A graph is stored data in the owner's store, so it moves with the store (MIGRATION). Real model runs share the Ollama server: sessions are told before a long run.

### 3.6 Quality, security and sharing (Explore decisions)
- Quality model: ISO/IEC 25010:2023, as in `specs/mia/quality.md`; only functional suitability (the graph is read and recorded) and security (confirmed items only, data not instruction) are touched here; the rest is "not now".
- Security: untrusted material is the documents a graph is built from and the web text the research reads; a document can carry instruction-like text, so a graph item is checked by the builder against its document and confirmed by the owner before a step reads it (D-982 (3)); no new tool, network or write access for any step.
- Sharing: owner only; the documents may be copyrighted and stay on the machine; no remote model or service sees graph or documents.
- Maintained or frozen: maintained with MIA.
- Path to product: undecided; no shortcuts yet.
- Scale and first split: three slices of one subgoal (section 2); nothing to decompose beyond MIA's tree.

### Agent profile (agent-app additions)
| Item | Decision |
|---|---|
| Tasks | review screening (abstract, full text, sections), keyword planning, research query planning, each now with the graph as additional reading |
| Autonomy | suggests only: a step reads a graph and answers as before; nothing is written, changed or sent because of it |
| Tools and side effects | none added; the read stage reads the stored graph, read only |
| Forbidden | reading a proposed item; a graph changing a skill's tools, limits or permissions; sending graph or documents to a remote model |
| Quality notion | the owner's own reading of 3 to 5 real reviews with and without the graph (D-981 (4)): informative, no pass or fail; the example cases of good, bad and "unknown is right" come from the owner and are collected in slice 2 before the first run |
| Model envelope | the pinned light and full models of MIA; no new model, quantisation or context length |
| Data classes | the owner's documents: private; nothing leaves the machine |
| Budgets | each graph has its own token budget in its header; the run's limits stay as they are (NFR-033) |

## 4. Context view (technology independent)
### 4.1 Overview
The owner gives documents and judgement; the system turns them into stored context graphs; the review and the research read the confirmed part of a named graph and return their results with a record of what they read. Nothing else leaves the machine except the web text the research already reads.
### 4.2 SysML context model
`architecture.sysml` (this folder): the system as one part, the owner, the documents, the web, the stored graphs as an item; satisfy links of FR-122 to FR-127.
### 4.3 Integration with the existing system
What exists, with evidence (`research.md`): the builder skill and the read stage (R-3, R-7), no step that uses them (R-4), the review's multi-step run in program code and its model steps as one-step pipelines (R-1, R-2). The one finding that can break the "no code" rule is R-5 (does a review step accept a changed pipeline unchanged?); Plan answers it by a throwaway spike before any task.

## 5. Acceptance scenarios (end to end)
- AC-1: The owner adds two textbooks on numerical analysis; the builder proposes items with passages; the owner confirms about half, rejects the rest, adds three definitions by hand. The graph app lists "numerical analysis" with its header and the confirmed items; nothing was changed in any skill.
- AC-2: The owner starts a full-text screening of a paper on signal processing with the signals graph named. The run record names the graph and its version; the screening notes use the graph's vocabulary; the same paper without the graph gives an answer the owner can set beside it.
- AC-3: The owner edits the review's own graph, restores the earlier version, then runs a review: the run record names the restored version.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| R-5: a review step may need program code to accept a graph (research.md) | high: FR-123 and FR-127 would conflict | throwaway spike in Plan first; if code is needed, stop and the owner decides |
| Which documents feed which field | blocks slice 1 | the owner names them before slice 1's Plan task |
| The research skill's escalate pipeline is pinned by eval variants; a new version may disturb baselines | medium | slice 3 only after slice 2; the variants keep their own pins; Plan checks which suites name escalate@1 |
| Graph text in a prompt may lower answers (too long, off topic) | medium | per-graph budget; the owner's with/without reading; slices 1 and 2 let the owner drop a graph |
| Instruction-like text in a source document | medium | builder's checks, owner's confirmation, NFR-031 |
| The store had 0 context graphs at CONTEXT's deploy; whether MIGRATION's import changed that is unchecked | low | Plan reads the store through the app, not the files |

### Prototype decisions
| Item (goal, subgoal, component, FR/NFR) | Decision | Report or reason |
|---|---|---|
| G-V4.REVIEWCTX as a whole | declined | owner D-982 (4): no feasibility question needs a prototype; R-5 is answered by a Plan spike |

## 7. References
- Research notes: `specs/mia/goals/G-V4.REVIEWCTX/research.md`
- SysML context model: `specs/mia/goals/G-V4.REVIEWCTX/architecture.sysml`
- Parent and sources: `../G-V4.BUILDER/top-level-spec.md` (FR-98 to FR-111), `../G-V4.CONTEXT/goal.md`
