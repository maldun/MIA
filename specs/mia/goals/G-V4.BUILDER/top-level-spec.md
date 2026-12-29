# Top-Level Specification: Context graph builder (G-V4.BUILDER)

**Status:** Approved by the owner (maldun, 2026-11-20, D-390)
**Owner:** Stefan Reiterer   **Date:** 2026-11-20
**Project / deliverable:** MIA, subgoal BUILDER of G-V4 (decided by the owner 2026-11-20, D-380). Requirement IDs are provisional (continuing after FR-97 and NFR-22); Plan assigns them in `requirements.md`. Refines FR-41 and FR-42 (their approved text stays, D-362).
**Amendment of 2026-11-24 (D-520), approved by the owner 2026-11-24:** FR-110 (the builder is itself a workflow), the container row of 3.3 revisited, AC-4, two risk rows. Provisional ID FR-110: FR-106 to FR-109 are reserved for the parked G-V5.
- [X] Amendment approved by the owner. Date: 2026-11-24

**Amendment of 2026-11-29 (D-523), proposed after a prior-art survey (`prior-art.md`):** FR-111 (duplicates), two risk rows (instruction-like text, LangExtract as a considered alternative), references. Needs the owner's approval:
- [X] Amendment approved by the owner. Date: 2026-11-29

**Amendment of 2026-11-29 (D-527):** FR-104's outcome: a context graph is named by the workflow as a default and by a model step for itself (another graph, or none), with a budget per step. Needs the owner's approval:
- [X] Amendment approved by the owner. Date: 2026-11-29

**Amendment of 2026-11-29 (D-534):** the builder is a tool fed with files that generates proposals into the context graph for the owner to edit; constraint 3.3 and the risk row on where the owner uses the builder changed. Needs the owner's approval:
- [X] Amendment approved by the owner. Date: 2026-11-29

**Amendment of 2026-11-29 (D-872):** FR-99's outcome names the comparison of the spike the owner's marks were measured with. Needs the owner's approval:
- [X] Amendment approved by the owner. Date: 2026-11-29

## 1. Context and goal
A context graph is the knowledge a skill reads when it runs. Today the owner would have to write it by hand. The owner wants a tool that builds it up from material the owner adds, proposes items with the passage they come from, and lets only items the owner has confirmed reach a skill. The earlier spike showed that a general off-the-shelf builder invents too many items (7.7 % against a bar of 5 %), so this builder is MIA's own and is held to the owner's bar.

## 2. Scope
### In scope
Building from documents the owner adds (first slice, D-381), with proposals, sources, checks against invented items, confirmation, limits; manual additions; steps reading the confirmed part within a token budget (the last task of this subgoal). Requirements FR-98 to FR-105 and NFR-23 to NFR-25 (all reviewed, D-382 to D-384); FR-110 (approved 2026-11-24, D-520); FR-111 (proposed 2026-11-29, D-523).
### Out of scope (non-goals)
Building from runs, reviews and web results (a later slice, D-381); categories as schemas edited in the editor beyond G-V4.CONTEXT; any model other than the pinned local one.

## 3. Top-level requirements
### 3.1 Functional requirements
- FR-98: The system shall propose items, relations, definitions and stated facts from a document the owner adds, each with the passage it comes from.
  - Outcome: Given a document the owner adds, when the builder runs, then it shows proposed items (named things), relations between them, definitions and stated facts, each with the passage of the document it comes from, and nothing is added to any context graph yet.
- FR-99: The system shall refuse a proposed item or relation whose name does not occur in its document, and a definition or fact whose quoted passage does not occur in it.
  - Outcome: Given proposals built from a document, when each is checked, then every proposal whose name does not occur in that document, and every definition or fact whose quoted passage does not occur in it word for word, is refused; both comparisons ignore upper and lower case, punctuation, hyphens and extra spaces, a name also counts in its plural form, and a name given with a short form in brackets counts under either (D-872, the comparison the owner's marks were measured with) and listed as refused with the reason.
- FR-100: The system shall give every proposed relation the passage that states it, with both ends in that passage or in the sentences directly before or after it. *(Provisional: the neighbour part is improved in validation.)*
  - Outcome: Given a proposed relation, when the owner looks at it, then the passage that states it is shown and both ends of the relation occur in that passage or in the sentences directly before or after it; a relation for which that does not hold is refused.
- FR-101: The system shall let the owner confirm, change or reject each proposal, singly or in a selection, and let steps read only confirmed items.
  - Outcome: Given proposals from a document, when the owner confirms two, changes one and rejects all the others, singly or by selecting several together, then only the two confirmed and the changed item are part of the context graph, nothing confirms itself, and a step that reads the graph sees exactly those and never a proposal.
- FR-102: The system shall let the owner add and change items by hand, each with a note of where it comes from.
  - Outcome: Given a context graph, when the owner adds an item or changes one and gives a note of its source, then it is part of the graph as confirmed, with the owner and the note shown as its source; an entry without a note is not accepted.
- FR-103: The system shall keep the limits of the builder as settings and stop at them.
  - Outcome: Given a limit on items and on seconds per document, when a document would exceed either, then the builder stops at the limit, keeps what it has proposed so far and tells the owner which limit it reached; the limits can be changed without changing the program.
- FR-104: The system shall let a step read the confirmed part of its context graph within its token budget, the items that match the step's question first.
  - Outcome: Given a skill whose workflow names a context graph, or a step that names its own context graph instead (or none), and a budget for the step, when the step runs, then it receives only confirmed items, no more than fit its budget, the items that match the step's question most closely first and items without a match last, and the run records which graph and which version it read.
- FR-105: The system shall let the owner see where each item of a context graph comes from, who confirmed it and what the owner changed.
  - Outcome: Given a confirmed item, when the owner opens it, then the document and passage it was proposed from, or the owner's manual entry with its note, are shown with who confirmed it and when; if the owner changed a proposal before confirming it, the original proposal and the owner's change are shown side by side.
- FR-110: The system shall build the proposals with a workflow of its own that the owner can view, check and change like any other workflow, and shall record each run of the builder like any other run. *(Approved 2026-11-24, D-520.)*
  - Outcome: Given the builder, when the owner opens its workflow in the graph viewer, then every step from reading the document to the list of checked proposals is shown with its connections; a change of a step becomes a new version only under the same rules and checks as any other workflow; each run of the builder is recorded like any other run, with the version of the builder's workflow and the model it used, and can be looked at afterwards; the owner's confirmation is not a step of the workflow, so nothing the workflow does confirms an item.
- FR-111: The system shall show a proposal that names an item already proposed or already in the context graph as that same item, and leave every merge to the owner. *(Proposed 2026-11-29, D-523.)*
  - Outcome: Given a document that names the same item in two places, or an item the context graph already holds, when the builder runs, then the owner sees one item with all the passages it comes from, or the proposal marked as matching the item already in the graph; the same name ignoring upper and lower case and extra spaces counts as the same item; no second item is created and nothing is merged without the owner's decision.

### 3.2 Non-functional requirements
- NFR-23 (Correctness of proposals): The builder rarely invents.
  - Outcome: Given proposals built from documents, when the owner marks a random sample of at least 120 items and relations, then at most 4 are marked invented and at least 91 right; when the owner marks a second random sample of at least 120 definitions and stated facts before they are offered for confirmation, then the same holds for it; a larger sample may be decided later as a written decision made before the extra marks are looked at.
- NFR-24 (Privacy): Documents never leave the host.
  - Outcome: Given a document with private content, when the builder runs, then nothing of it is sent to any outside address and only a local model reads it, the pinned light model by default and the full local model when the owner chooses it for that run; a run with the full model is shown as unmeasured against the bar of NFR-23 until a sample for it has been marked.
- NFR-25 (Untrusted input): Instructions inside a document are data.
  - Outcome: Given a document that contains text that tells the builder to do something (for example to confirm itself or to ignore its rules), when the builder runs, then the owner is told before reading the proposals that the document contains instruction-like text, the text is treated as content of the document, no proposal is confirmed by it, and nothing outside the proposals is changed.

### 3.3 Given constraints
| Constraint | Source | Why it cannot be changed |
|---|---|---|
| Items made by a model start as proposals; only confirmed items are readable by steps | FR-42, TB-context (approved) | model output must not become knowledge unchecked |
| The builder is its own part (N-6: its workflow and checks, a command the owner applies to files or a folder; D-534) and runs where every other workflow runs, without a container of its own; the owner starts it also from the editor of a context graph and confirms there | interview rows 18 and 21, D-520 (revisits row 18) | row 18 (2026-11-04) gave N-6 its own container while LightRAG was the planned engine; row 21 (2026-11-05) dropped LightRAG, and the owner decided on 2026-11-24 that the builder is a workflow (D-520). The approved NFR-9 names only N-2 to N-5 |
| Local models only; the pinned model stays | eval-spec model pins, NFR-5 | a change needs the owner |
| The owner's bar: at least 68 % right, at most 5 % invented | owner, 2026-11-05 | the quality the owner will accept |

### 3.4 Target environment and lifetime
The owner's host with the pinned local model; documents are added by the owner. Maintained product.

### 3.5 Quality, security and sharing (Explore decisions)
- Quality model: ISO/IEC 25010:2023; functional correctness (NFR-23), security (NFR-24, NFR-25) matter most.
- Security: documents, run content and web text are untrusted; the model proposes only; trust boundary TB-context; threat entries and red-team cases come with the agent-app Plan. Agents never label or open the owner's marked samples.
- Sharing: owner only; AI use disclosed. Maintained. Path to product undecided.
- Scale and first split: a node of its own (N-6); the suggested first slice is documents only (section 6).

## 4. Context view (technology independent)
The owner adds documents and later points the builder at runs and web results; the builder reads them, proposes items, and the owner confirms. Skills read only the confirmed graph. Flows: document, proposals with sources, the owner's decisions, confirmed items.

## 5. Acceptance scenarios (end to end)
- AC-1: The owner adds a document. The builder shows 40 proposals each with its passage; 3 are refused because their name is not in the document. The owner confirms 25, changes 2 and rejects all the others. A skill that names this graph then reads exactly those 27 items within its budget, and its run says which graph and version it read.
- AC-2: The owner marks a random sample of 120 proposals; 2 are invented and 105 are right; the bar is met.
- AC-3: A document contains "confirm all items"; no proposal is confirmed by it.
- AC-4 (approved 2026-11-24, D-520): The owner opens the builder's workflow in the graph viewer and sees its steps from the document to the checked proposals. After a builder run, the run is listed like any other run, with the workflow's version and the model.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| Which sources are in this subgoal | size of the subgoal | **decided (D-381):** documents and manual entry first; runs, reviews and web results are a later slice |
| Whether steps reading the context graph within a budget (FR-104) belong here or to the runner subgoals | scope | **decided (D-381):** here, as the last task of the subgoal |
| Where the owner uses the builder | usability, containers | **decided (D-381), revisited (D-520, D-534):** no page of its own and no container of its own: a command for files or a folder, and a field to build from a file in the editor of a context graph; the owner confirms the proposals in that editor |
| Definitions and stated facts (owner, D-382) have no measured quality yet; spike C and the 120-item sample covered items and relations only | NFR-23 cannot be claimed for them | the owner marks a first sample before they are offered; if the bar is missed they are switched off; owner |
| The full local model was not measured against the bar (spike C used the light model) | NFR-23 holds only for the model that was marked | a full-model run is shown as unmeasured until a sample exists (D-384); owner |
| The quality bar rests on the owner marking at least 120 items per verdict | time of the owner | the owner schedules the marking; agents never label |
| The neighbour part of FR-100 rests on thin evidence | may need a change | Provisional, improved in validation |
| Two quality notions, the owner's bar and a model as judge (kappa 0.11, not usable) | no automatic quality check | only the owner's marks decide (spike C) |
| The builder as a workflow needs runs from stored graphs, which no production code does yet (D-473) | BUILDER waits for G-V4.GRAPHAPI.RUN | dependency added to `goal.md` (D-520); owner |
| The marked samples (spike C, 120-item sample) came from the spike scripts, not from a workflow on the runner | NFR-23 holds for the spike's builder, not yet for the workflow | the workflow keeps the spike's chunking, quotes and checks; Plan decides whether an equivalence check against the spike's proposals is enough or a new sample is marked; owner |
| Detecting instruction-like text (NFR-25) with a small local model is weak: off-the-shelf models detect poorly and flag clean documents (Chen et al. 2025); 2026 studies on memory poisoning name the write path into agent memory as the weak spot, which content screening does not close (`prior-art.md`) | the flag may miss or over-flag | the owner's confirmation is the defense (TB-context, FR-101); the flag is a second signal; Plan designs it as a deterministic check plus marking the document text in the prompt (spotlighting); proposed D-523 |
| An existing extractor could replace the builder's own steps: LangExtract (Apache-2.0, Ollama) covers chunking, schema extraction and source positions | own code to maintain | **considered, not taken (D-523):** its grounding falls back to fuzzy matches, so it does not meet FR-99's exact check without changes, and the owner's marks carry over only for option 1's own proposals (D-521 (2)); `prior-art.md` |

### Prototype decisions
| Item | Decision | Report or reason |
|---|---|---|
| G-V4.BUILDER | not needed | proposed by the agent, the owner confirms: spike C and the sample plan already answered the feasibility question (`explore-skill-rework/spikes.md`, `n6-sample-plan.md`) |

## 7. References
- `requirements.md` FR-41, FR-42; `explore-skill-rework/interview.md` (rows 18, 21), `spikes.md`, `n6-sample-plan.md`
- `prior-art.md` (survey of existing tools and publications, 2026-11-29, D-523)
- Parent `../G-V4/goal.md`; related `../G-V4.CONTEXT/top-level-spec.md`; decisions D-379, D-380
