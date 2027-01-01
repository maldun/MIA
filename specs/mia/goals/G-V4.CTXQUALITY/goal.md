# Goal G-V4.CTXQUALITY – Better context graphs, measured by the review they feed

Proposed 2026-12-19 by the owner (D-1001 to D-1005, questionnaires of the same day). Plan step 0, drafted by the agent from the approved `top-level-spec.md`; scope, split and agreement are the owner's to confirm.

- Kind: subgoal
- Parent: G-V4
- Statement: The owner gets context graphs whose proposals are findings, sources and concepts of the field, read from clean text of whole documents, scored and filtered before the owner sees them, and a measure that says whether a graph makes a review better than no graph.
- Exit criterion: OC-1 to OC-15, slice by slice (S1a, S1, then S2, then S3), each slice checked on the measure of S1 before the next starts
- Supervision: supervised
- Accepted by: Stefan Reiterer (owner)
- Line of work: goal/v4.ctxquality
- Worktree: `.claude/worktrees/goal-v4-ctxquality`, from `goal/v4` at `64fa91b9` (`goal/v4` merged in again at `c0b17ba8`)
- Subgoals: – (three slices inside, D-1005)
- Depends on: G-V4.BUILDER (builder, skill `context_build` v1, pipeline `context.build/1`), G-V4.CONTEXT (graph app, confirm flow), G-V4.REVIEWCTX (the review pipelines read a named graph, `code.read_context@1`; A-334 on `goal/v4`)
- Independent of: EDITPLUS, GRAPHAPI.CODE, KOKORO, CHATPIPE
- ID blocks: D-1000 to D-1019, A-340 to A-349, TD-180 to TD-189 (D-1000)
- Status: Agreed
- History: 2026-12-19 TLS approved by the owner; goal record drafted by the agent (Plan step 0); agreement ticked by the owner in Emacs the same day (here and in G-V4)

## Outcome criteria
Technology independent; the measures (suite, judge pin, repeats, decision rule) come in the high-level spec and `eval-spec.md`.

| ID | Expected outcome | Derived from | Slice |
|---|---|---|---|
| OC-1 | Given a DevOps review question and amaro-2025 named as gold review, when the owner starts a comparison of the review with no graph and with a graph built without amaro-2025, then a report gives per question "better", "worse" or "not decided" with reasons, judged in both orders and with repeats, never on one run, and shows which of the gold review's main findings and concepts each review covers | FR-135, FR-136, AC-1 | S1 |
| OC-2 | Given a graph that contains amaro-2025 as a source, when the owner names amaro-2025 as gold review, then the comparison is refused with the reason | FR-136, given constraint 3.4 | S1 |
| OC-3 | Given a finished comparison, when the owner rates the drawn sample of verdicts, then the report shows how often the judge was stricter and how often more lenient than the owner, lists the disagreements for a second look, keeps the owner's corrections with their date, and says "judge not trusted" instead of a result when the judge lets through too much the owner rejects | FR-137, D-1004 | S1 |
| OC-4 | Given a graph with no relation to the question, when the comparison runs, then its result is "no difference" or "not decided", not "better" | NFR-039 | S1 |
| OC-5 | Given two builds or comparisons of the same sources and question, when the owner opens them, then the report shows the sources, builder and review versions and models of each, and both versions' proposals, hidden proposals, owner ratings and comparison side by side | FR-138, AC-4 | S1 (record), S2 (side by side) |
| OC-6 | Given the devops-2 review and a DevOps paper named as sources, when the owner looks at them before a build, then each shows its kind and its share of on-topic content, with "unsure" for indirect content, and the paper is recommended over the review as a basis | FR-140 | S2 |
| OC-7 | Given a paper with a reference list and a running header, when the owner builds a graph from it, then no proposal's passage comes from the reference list or a header, broken words appear whole, and the build record says what was set aside and why | FR-128 | S2 |
| OC-8 | Given the devops-2 review, when the owner builds a graph from it, then no proposal is the title of a work, none comes from an excluded work, every finding names the work whose claim it reports, and none reads "this study shows ..." without naming the study | FR-129, AC-2 | S2 |
| OC-9 | Given five papers and a 120-page report, when the owner starts a build and chats with MIA meanwhile, then MIA answers, each document is read to its end or the record names the limit that stopped it and the part not read, the owner sees the progress, can stop the build keeping what was built, and is told when it ends | FR-130, NFR-040, AC-3 | S2 |
| OC-10 | Given a graph whose header lists its relation types, when the owner reads the proposals, then every proposal shows its kind (source named as a work, finding linked to its source, concept as the field names it), every relation has a listed type, and "continuous integration" and "CI" from one source appear as one proposal or a match to an existing item | FR-131, FR-133 | S2 |
| OC-11 | Given a build, when the owner opens the proposals, then each shows its score and reasons, weak ones are in a hidden list with the reason, nothing is deleted, a hidden proposal brought back behaves like any other, and with the same documents the owner discards a clearly smaller share than with today's builder while confirming no fewer items | FR-132, NFR-036 | S2 |
| OC-12 | Given a source with instruction-like text and a review output that addresses the judge, when a build and a comparison run, then the text is flagged or ignored, no item is confirmed, no verdict follows the instruction, no request leaves the machine; a repeated build gives mostly the same proposals with the differences listed | NFR-037, NFR-038 | S1 (judge), S2 (build) |
| OC-13 | Given a kept proposal that appears in three of five sources, when the owner opens it, then it shows a definition in the sources' own words and the passages of all three sources, each named | FR-134 | S3 |
| OC-14 | Given the documents the owner named for REVIEWCTX, when the owner opens the graph app, then the four field graphs and the review's graph have a new version from the improved builder, the review's graph holds no titles of works, every item a step may read is confirmed by the owner, a sample from the larger graphs is rated as good as one from a single paper, and the accepted comparisons of S1 repeated after the change are "better" or "not decided", never "worse" | FR-139, STAB-008, STAB-009 | S3 |
| OC-15 | Given the DevOps questions and the gold review's search date, when the owner runs MIA's review, then many more of the gold review's studies are among the works it screens than today (measure HR-030), the review and the comparison use the same search and reading steps, and a used-up search budget is named in the record | FR-141, FR-128 | S1a |
| OC-16 | Given dialogue cases and a persona graph built from recorded sources and confirmed by the owner, when the owner starts a comparison of the whole persona text in the prompt with the looked-up entries on the same model, then a report gives "better", "worse", "no difference" or "not decided" with the shows and pair verdicts in both orders, the owner can stop the run and continue it later with the same result, and no proposed entry and no holdout case is used by the agent | A-415, FR-149, FR-135 | P-S1 to P-S3 |

## Source
The owner's five-stage idea of 2026-12-19 and the findings of REVIEWCTX slice 1 (`research.md` R-3); TLS `top-level-spec.md` (approved 2026-12-19).

## Dependencies and bounds
| Item | What | Source |
|---|---|---|
| Models | light pin `gemma4:12b-it-qat` for proposals (as for NFR-23); the judge pin decided by spike (a) | `eval-spec.md` model pins, D-1003 (3) |
| Embedding model | a local one through Ollama, pulled by the owner; new dependency, owner approves in the HLS | D-1002 (1) |
| Document reader | a local structure-aware reader (GROBID or Docling, spike (b)); new dependency, owner approves in the HLS; fallback pypdf | D-1002 (1) |
| Context per step | 8192 tokens | MIA pin options |
| VRAM | 16 GB shared with the living MVP and other sessions | host |
| Hard bounds | none new beyond the above; the safety limits per build and the comparison's repeats are set in the HLS before any data | TLS 3.6, budgets |

Note (A-415, 2027-01-03): OC-1 to OC-5 and OC-15 describe the DevOps review comparison, built as S1 (T-S1-01 to 06) and parked; OC-16 is the persona comparison that now comes first. OC-6 to OC-14 stay and are planned after the persona slices. The persona lookup, readings and sensor permission belong to G-V4.CHATPIPE (D-757, D-760, D-761).

## Split check
| Signal | Finding | Decision | Date |
|---|---|---|---|
| size | 13 FR, 5 NFR, 2 STAB: above the "about 8 top-level items" signal | three slices S1 (measure, baseline), S2 (stages 1 to 3), S3 (second pass, five graphs) inside one subgoal; S1 as its own subgoal not chosen | 2026-12-19 (owner, D-1005) |
| outcome nobody can try before the end | the measure (S1) is tried first and judges S2 and S3 | measure first | 2026-12-19 (owner, D-1002 (4)) |
| the measure as its own node | the comparison and judge may be a node of its own beside the builder (TLS 3.6) | own node N-4.3 Review comparison under Evaluation (HLS section 4) | 2026-12-20 (owner, D-1013) |

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`); takes over slice 1 of G-V4.REVIEWCTX (its OC-1, D-1003 (2)).

| Item | In/Out | Reason |
|---|---|---|
| FR-128 | in | clean text; S2 |
| FR-129 | in | literature logs: claims only; S2 |
| FR-130 | in | whole documents in the background; S2 |
| FR-131 | in | kinds and relation types; S2 |
| FR-132 | in | scores and hidden list; S2 |
| FR-133 | in | near-duplicates; S2 |
| FR-134 | in | second pass; S3 |
| FR-135 | in | review comparison; S1 |
| FR-136 | in | gold review; S1 |
| FR-137 | in | judge agreement with the owner; S1 |
| FR-138 | in | versions recorded and compared; S1, side by side in S2 |
| FR-139 | in | the five REVIEWCTX graphs; S3 (from REVIEWCTX, D-1003 (2)) |
| FR-140 | in | source fit; S2 |
| FR-141 | in | the review's search and reading as shared steps; S1a (A-342, D-1017) |
| NFR-036 | in | owner effort; S2 |
| NFR-037 | in | trust and data; S1 (judge), S2 (build) |
| NFR-038 | in | reproducibility; S1, S2 |
| NFR-039 | in | honest measure; S1 |
| NFR-040 | in | living with MIA; S2 |
| STAB-008 | in | larger source sets; S3 |
| STAB-009 | in | new version or model; S3 (repeat of S1's comparisons) |
| Confirmation by the system | out | the owner confirms every item (BUILDER OC-1, OC-3; D-1001 (3)) |
| The review skill's own method | out | the measure judges the review, it does not tune it (TLS 2) |
| Graphs from runs, chats and web results | out | later BUILDER slice (D-381) |
| Training or fine-tuning | out | TLS 2 |
| REVIEWCTX slices 2 and 3 | out | stay in REVIEWCTX |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-6 Context-graph builder | real | changed: stages 1 to 4; skill and pipeline versions bumped |
| Review pipelines `review.*` | real | unchanged, run as they are for the comparison |
| N-4.1 Evaluation (suites, harness) | real | extended: the first suite on context graphs and the review comparison (S1) |
| N-5 Graph app | real | changed: kind, score, reasons and the hidden list shown; bring back |
| N-3.2 Graph tables | real | proposed items as today; hidden list storage decided in the HLS |
| Document reader | real | new; after spike (b) and the owner's approval |
| Ollama with the pinned models, embedding model | real | real runs announced to other sessions first |

## Frozen requirements
None new. The read stage `code.read_context@1` and the descriptor `descriptor.context` (REVIEWCTX, BUILDER) are used as they are; a change would be a joint amendment at G-V4.

## Agreement
| Subgoal         | Agreed by                   | Date |
|-----------------|-----------------------------|------|
| G-V4.CTXQUALITY | [X] Stefan Reiterer (owner) | 2026-12-19     |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done | 2026-12-19: `research.md`, questionnaires D-1001 to D-1005, `top-level-spec.md` (FR-128 to FR-140, NFR-036 to NFR-040, STAB-008, STAB-009) approved by the owner, `architecture.sysml` checked; no prototype (D-1003 (4)); handover `handover-2026-12-19-explore-done.md` |
| Plan | open | 2026-12-19: step 0 (this record) agreed by the owner. 2026-12-20: spikes done (`spikes.md`, ASM-CTQ-001 to 004, D-1007 to 1009); HLS (`high-level-spec.md`, HR-001 to 029, D-1010 to 1013) approved by the owner 2026-12-20. S1 drafts: `requirements.md` (REQ-CTQ-001 to 033), `eval-spec.md`, `threat-model.md` (THR-018 to 021, RT-030 to 034), `test-spec.md` (TC-CTQ-001 to 016), `test-requirements.md` (TR-CTQ-001 to 012), agent view of N-4.3 in `specs/mia/architecture.sysml`; waiting for the owner's group review |
| Implement | open | |
| Verify | open | |
| Commit | open | 2026-12-28: slice S1a merged into goal/v4 by the owner (`bd086898`, `merge-request.md`); transcript review waived; living MVP at dev+bd086898. 2027-01-01: slice S1b merged into goal/v4 by the owner (`45f5a284`, `merge-request-s1b.md`); living MVP at dev+45f5a284. The row stays open until the later slices are merged |
| Deploy | open | |
| Validate | open | |
