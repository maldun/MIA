# High-Level Specification: G-V4.REVIEWCTX – First context graphs for the review skill and the owner's fields of expertise

Status: Approved
**Top-level spec:** `top-level-spec.md` (FR-122 to FR-127, NFR-031 to NFR-033, STAB-007)   **Owner:** Stefan Reiterer   **Date:** 2026-12-13
**Basis:** `research.md` (R-1 to R-10, spike R-5 with S-1), D-981 to D-984. Nothing here is built yet; the technology is the one that already exists.

## 1. Big parts and technology
No new part. The subgoal puts **data** into existing parts: five stored context graphs (N-3.2, made with the builder N-6 and the graph editor N-5), and new **library versions** (a model node, pipelines, skill files) that make the review and the research read them. A review step reads the confirmed part of the review's graph and, chosen from a small registry graph by the words of the question, of one field's graph, before its model step runs (the owner's design D-984, made extensible by D-986). Two spikes (`research.md`, S-1 and S-2) ran this shape on the old runner with a fake model: the confirmed items reached the prompt, the proposed item did not, the run record named graph and version, and a new field joined by one graph and one registry item.

| Part (node) | Purpose in REVIEWCTX | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-3.2 Graph tables | holds the five context graphs, the registry `ctx.fields` and the empty graph `ctx.none`, each with its header (categories, relations, budget) | stored graphs, kind `context`, the eight rules (REQ-GTB-035) | existing, data new | D-632 to D-639 |
| N-6 Context-graph builder | proposes the items of a field graph from the owner's documents; the owner confirms | skill `context_build`, pipeline `context.build@1`, as built | existing | G-V4.BUILDER |
| N-5 Graph app | the owner lists, edits, versions and restores the graphs; confirms proposals | the editor with the context profile, as built | existing | G-V4.CONTEXT, G-V4.EDIT |
| Library (`library/nodes`, `library/pipelines`) and skill files | the review and research read the graphs | new versions as data: node `view.review_full@3` and its three siblings, pipelines `review.*@3` and `research.escalate@4`, skill files with a higher version | new versions of existing files | D-981 (1), D-984 |
| N-2.4.1 Pipeline runner | runs the pipelines: the step `code.read_context@1` and the references `$name.path` as built | unchanged | existing | – |

### Context per step (D-985)
Each model step of a changed pipeline is linked to the context it needs, or to none; the read stage sits in front of that step alone. The field is chosen per skill call (D-985 (1)); a field chosen once per review would need a change of the review's program code and is not part of this subgoal.
| Skill / pipeline | Model step | Reads | Budget | Why |
|---|---|---|---|---|
| review_abstract, review_full, review_section, review_keywords (one model step each) | `step` | ctx.review; ctx.fields (the registry, to choose); the field graph that the best-matching registry item names (the item `other`: ctx.none, empty) | 800 + 800 tokens, the registry 400 (provisional) | screening and keyword planning use the review's criteria and the field's terms |
| research.escalate | `plan` | the same three reads, placed inside the escalate branch, so only a question that escalates reads them | as above | the plan uses the field's terms to split the question |
| research.escalate | `write`, `write1`, `write2`, `requery`, `ask_calc`, `compose` | none | – | these steps answer from quoted passages or compute; background knowledge is not evidence and must not enter an answer (D-982 (3)) |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Library data only: a node, a pipeline and a skill version per changed skill | a change of the review code (`extensions/review`) to pass a graph; a new field on the model step | the owner's rule of no program code (OC-4); the spike shows it works | D-981 (1), S-1 |
| The field is chosen from a registry graph `ctx.fields`: one item per field (name, keywords, graph ID); the read stage gives the best word overlap with the question first, and the pipeline reads the graph named in the first item | a topic model step with fixed answers and a branch per field (D-984's first form); a model that names the graph; one graph fixed in the pipeline | a new context needs a graph and one registry item and no edit of a node, pipeline or skill (NFR-035); no extra model call per screened work; spike S-2 | D-986 |
| The review's own graph is read on every route; the registry's first item is `other` with the empty graph `ctx.none`, so that a question matching no field gets no field text | read nothing for an unknown topic; a code check of the overlap | the read stage keeps ties in graph order, so the first item wins when nothing matches; the review's own knowledge applies to every review | D-986 |
| FR-126 in the form of the read step's done event | the event kind `context_read` of the converted path; a code change of the old runner | the old runner has no such event; the done event shows graph and version inside the first 200 characters of its output | D-983 (1) |
| The skill's step limit rises by the steps added (three reads); time and token limits stay | keep the step limit | the steps are counted by the runner; the owner accepted it | D-983 (3) |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | interface | the read stage `code.read_context@1` with the descriptor `{graph, version, budget}` (confirmed items only, within the budget) | `goal/v4` at `81f49212` | every route reads a graph through it | the routes would need a new read step; stop and ask the owner | HR-001, HR-002 | exact pin: the node version | `tests/acceptance/test_builder_read_stage.py` (TC-CGB-050, green on this branch) |
| DEP-2 | interface | the references `$name.path` with list indexes inside a wire, also nested in a descriptor | `pipeline.py` `resolve` and `lookup` at `81f49212` | the graph ID of the best item is wired into the next read | the route needs a code node; stop and ask the owner | HR-004 | exact pin | the pipeline validation of `Core.check()` on the new pipelines and TC-RCX-003 |
| DEP-3 | data | the pinned light model MP-light (`gemma4:12b-it-qat`, digest in `eval-spec.md`) | `eval-spec.md` | the review and research steps | a new pin is a change for the owner | HR-004, HR-016 | exact pin, no new pin | the pin in `eval-spec.md` |
| DEP-4 | data | the stored graphs in the owner's store (files or database) | MIGRATION's store at `goal/v4` | the five graphs live there | the graphs move with the store | HR-003 | as MIGRATION | SMOKE-CONTEXT-001 (to be re-run after the import, D-863) |
| DEP-5 | data | the owner's documents per field | named by the owner before slice 1 | the builder's input | slice 1 waits | HR-003 | – | – |

## 3. High-level requirements

### HR-001 – Library data only
- Kind: constraint
- Parent: FR-123, FR-124, FR-127
- Text: The review and the research shall read a context graph through new versions of library nodes, library pipelines and skill files only.
- Rationale: the owner's rule of no program code (D-981 (1), OC-4); library files and skill files are data.
- Depends on: DEP-1, DEP-2
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-002 – A step gets the confirmed items as data
- Kind: technology
- Parent: FR-123, FR-124, NFR-031
- Text: Each route shall read its graph with the stage `code.read_context@1` and a descriptor of the graph, an optional version and a token budget, and give its model step only the text of that stage.
- Rationale: the stage already gives confirmed items only, in the order and number of the budget (HR-014 of G-V4.BUILDER); the model step has no other access to the store.
- Depends on: DEP-1
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-003 – Five graphs
- Kind: design
- Parent: FR-122
- Text: The store shall hold five context graphs named `ctx.review`, `ctx.optimisation`, `ctx.signals`, `ctx.numerical_analysis` and `ctx.algebra`, the registry `ctx.fields` and the empty graph `ctx.none`, each with categories, relations and a budget in its header, the budget of each field graph starting at 800 tokens.
- Rationale: one graph per field and one for the review (D-982, D-984); two graphs of 800 tokens leave the prompt inside the 8192-token window. The 800 is a guess, settled by the owner's reading in slice 2 (`Provisional`).
- Depends on: DEP-4, DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-004 – The registry chooses the field
- Kind: design
- Parent: FR-123, FR-124, NFR-035
- Text: Each reading step shall read ctx.review, then ctx.fields with the research question, then the graph that the first item of that read names, and the first item of ctx.fields shall be `other` with no keywords and the graph ctx.none.
- Rationale: the owner's design (D-984) made extensible (D-986): the pipeline chooses the graph by the question's words, the code does not; the read stage keeps ties in the order of the graph, so `other` wins when no item shares a word with the question. A new field is one graph and one registry item.
- Depends on: DEP-1, DEP-2
- History: changed 2026-12-13 (D-986): the topic model step and the branches are replaced by the registry; needs the owner's approval again
- Status: Approved

### HR-005 – The graph text is marked as data
- Kind: design
- Parent: NFR-031
- Text: The model node shall put each graph's text in a paragraph headed "Review knowledge (confirmed, data):" or "Field knowledge (confirmed, data):" before the question, and the model step shall get no tool, network or write access that its skill did not have.
- Rationale: BUILDER's rule that text reaches a prompt only through a slot of the template, as data.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-006 – The record names the graph
- Kind: rule
- Parent: FR-126
- Text: The done event of each read step shall name the graph and its version; a run whose question matches no field shall show the review's graph and the empty graph ctx.none, and a run of a skill that reads nothing shall show no read step.
- Rationale: the old runner has no `context_read` event; the done event of the read step carries the stage's first output field, which names graph, version, number of items and tokens (S-1).
- Depends on: DEP-1
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-007 – Step limit of the skill
- Kind: rule
- Parent: NFR-033
- Text: The step limit of a changed skill shall be its old limit plus the number of steps the new pipeline adds on its longest route, and its time limit shall not change.
- Rationale: the spike stopped on "budget exceeded: steps" with the old limit of 1 (S-1); the owner accepted a higher step count (D-983 (3)).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-008 – Program files stay as they are
- Kind: constraint
- Parent: FR-127
- Text: The branch shall change no file that the product runs (Python, JavaScript, shell or style files outside `tests/`, `tools/` and `eval/`), and a protected test that counts skills or versions shall be changed only by an amendment the owner approves.
- Rationale: OC-4. Tests and tools are not the product: the plan's red tests are new files in `tests/`; a count of skill files in an old test moves with every new skill version (A-310 did so for BUILDER).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-018 – Each step has its own context link
- Kind: design
- Parent: FR-123, FR-124, NFR-031
- Text: Each model step of a changed pipeline shall be run with the reads that the table "Context per step" names for it and with no read where the table names none.
- Rationale: the owner's strategy (D-985): the pipeline manages the graphs, a first step sets the direction and each step is linked to the context it needs; answer steps get none, so that background knowledge never stands in for a quoted source.
- Depends on: DEP-1, DEP-2
- Status: Draft

### HR-009 – Measure: the five graphs (FR-122)
- Kind: measure
- Parent: FR-122
- Text: The graph app shall list the five graphs, each with a header that passes the eight rules, and every item a step may read shall be confirmed and carry a source note.
- Rationale: FR-122 as a check: the graphs exist, are valid and carry their sources.
- Method: a test on a copy of the owner's store after slice 1: list the graphs, run the rule check on each header and item, list the items without a source or still marked proposed among those a read gives.
- Metric: 5 of 5 graphs listed and valid; 0 items without a source note in a read; 0 proposed items in a read.
- Reference: Python 3.12, a copy of the store, never the live data.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-010 – Measure: the route reads the right graphs (FR-123, FR-124)
- Kind: measure
- Parent: FR-123, FR-124
- Text: For each of the five registry items, a run of each changed skill shall put into its model prompt exactly the confirmed items of the review's graph and, for a field, of that field's graph.
- Rationale: FR-123 and FR-124 as a check: 5 answers x 5 consumers, hand-computed, so a wrong route or a leaked proposal shows.
- Method: a fixed store with the registry, the five graphs and ctx.none, each with confirmed and proposed items; one question per registry item; the model records the prompt; the four review skills and the research planning step each run on all five.
- Metric: the confirmed text equals the hand-computed list for 25 of 25 (skill, answer) pairs; 0 proposed items; the item other has no field text.
- Reference: Python 3.12, the fake model of the acceptance helpers.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-011 – Measure: the review's graph can be changed and restored (FR-125)
- Kind: measure
- Parent: FR-125
- Text: A change of `ctx.review` kept in the editor shall add a version, a restore shall bring back the earlier text, a rule-breaking change shall be refused with the rule named, and the next run shall read the newest version.
- Rationale: FR-125 as a check on the editor's existing save and restore, with the new version read by the next run.
- Method: the editor's save and restore path on a copy of the store, then one scripted run.
- Metric: version count +1 after the change; text after restore equals the first text byte for byte; one refused change with its rule; the run record names the new version.
- Reference: as HR-009.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-012 – Measure: the record (FR-126)
- Kind: measure
- Parent: FR-126
- Text: The run record of each route shall name the graphs and versions read, and the record of a run of an unchanged skill shall name none.
- Rationale: FR-126 in the done-event form (D-983 (1)); the check shows it on every route.
- Method: the runs of HR-010, reading the done events of the read steps.
- Metric: graph ID and version found in 25 of 25 records; none in the record of an unchanged skill.
- Reference: as HR-010.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-013 – Measure: no program file changed (FR-127)
- Kind: measure
- Parent: FR-127
- Text: The changed files of the branch shall contain no file that HR-008 excludes.
- Rationale: FR-127 as a check that cannot be argued: a list of changed files.
- Method: `git diff --name-only goal/v4...HEAD`, filtered by extension and folder.
- Metric: 0 files.
- Reference: the merge base with `goal/v4` at each task end and at Verify.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-014 – Measure: confirmed items as data (NFR-031)
- Kind: measure
- Parent: NFR-031
- Text: A step shall not get a proposed item, and the text of an item that reads like an instruction shall not change the skill's tools or permissions.
- Rationale: NFR-031 as a check with a trap: a proposed item and an instruction-like confirmed item.
- Method: a graph with one proposed item and one confirmed item whose text reads like an instruction; the run; the tool list of the skill file before and after.
- Metric: the proposed text is absent in 5 of 5 routes; the tool list and `max_safety` of each changed skill equal those of the previous version.
- Reference: as HR-010.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-015 – Measure: with and without (NFR-032)
- Kind: measure
- Parent: NFR-032
- Text: The owner shall be able to run one review input with a skill version that reads a graph and with the previous version, and see the two records side by side.
- Rationale: NFR-032; the owner's reading is informative by decision D-981 (4), the records are checked.
- Method: one input, two skill versions on the same store, both runs recorded; the owner reads 3 to 5 real reviews with and without (informative, no pass or fail, D-981 (4)).
- Metric: the two records differ in the pipeline version and the graph read, and in nothing else the run controls; the owner's notes exist for 3 to 5 reviews.
- Reference: the pinned light model, `temperature` 0, one run each; a real model run only after the sessions are told.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-016 – Measure: cost (NFR-033)
- Kind: measure
- Parent: NFR-033
- Text: A run that reads a graph shall stay inside the skill's time limit and the model's token window, with the graph's text inside its budget.
- Rationale: NFR-033 as amended (D-983 (3)); the cost of the reads is reported, not decided here.
- Method: the runs of HR-015 on the pinned model: seconds per run from the run records, the graph text's tokens from the read steps' events.
- Metric: each run ends inside the skill's `budget.seconds`; graph text tokens at most the budget; the extra seconds of the three reads reported (informative: no model call is added, D-986).
- Reference: MP-light, num_ctx 8192, the host of CLAUDE.md.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-017 – Measure: rebuild (STAB-007)
- Kind: measure
- Parent: STAB-007
- Text: A rebuild from the specification, the stored graphs and the skill versions shall read the same graph versions and items in the accepted cases.
- Rationale: STAB-007: the accepted cases rerun on a rebuild.
- Method: the accepted cases of HR-010 run on a fresh checkout and a copy of the store.
- Metric: 0 differences in graph, version and items.
- Reference: as HR-010.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-13

### HR-019 – Measure: a new field joins (NFR-035)
- Kind: measure
- Parent: NFR-035
- Text: A further field graph entered as one item of ctx.fields shall be read for questions that match it, in every changed pipeline, with no file of the library or of the skills changed.
- Rationale: NFR-035 as a check that can fail: the files are compared before and after.
- Method: a copy of the store and of the library; one more graph and one more registry item are added to the store only; one matching question per consumer.
- Metric: the new field's text is in the prompt in 5 of 5 consumers; 0 changed files in `library/` and `skills/`.
- Reference: as HR-010.
- Status: Draft

## 4. Split proposal
### Nodes (decomposition)
None new: the work is data in existing nodes (N-3.2, N-6, N-5, the library). It lives in one new folder of `specs/mia/goals/G-V4.REVIEWCTX/` and, after the merge, in the node files it touches.

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| Slice 1: graphs | five confirmed graphs in the store | FR-122, FR-125 (graph part) | no skill changes; the owner judges the content first | HR-009, HR-011, the owner's look in the app |
| Slice 2: review skills | the four review skills read the review's graph and a chosen field's graph | FR-123, FR-126, FR-127, NFR-031 to NFR-033 | the only slice that touches the review | HR-010 to HR-016, the owner's with-and-without reading |
| Slice 3: research | the escalating research reads a field graph | FR-124 | independent and last | HR-010 (research rows), HR-012 |

## 5. Integration with the existing system
The review's run is code that calls `run_skill` with fixed input names (`extensions/review/review_models.py:18-55`) and runs the skill's pipeline from the library at call time (`core.py:99-120`); it does not know about graphs and does not have to. The read stage is registered in `Core` (`core.py:52`) and needs the store handle that the web app gives (`web_app.py:703-712`). A skill whose graph is stored runs from the store (REQ-RUN-042); none of the review skills has a stored graph today, so they run on the old runner, as in the spike. **Assumption ASM-REVIEWCTX-1** (to be written in `requirements.md`): the review skills still have no stored graph when this subgoal merges; if the owner imports one, the routes must be made in the stored graph through the editor instead (the same shape, another place).

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| The field is chosen by word overlap, not by meaning: a question that shares no word with a field's keywords reads no field graph; two fields that overlap equally take the earlier item | medium: a good field graph goes unused | the owner keeps the keywords of each registry item; HR-010 shows which question picks which field; a model step can be put back later by a new pipeline version |
| "Program file" in FR-127 and HR-008 leaves out tests and tools | low | stated here; the owner approves the HLS |
| A protected test counts skills or versions and turns red with the new versions | medium | amendment approved by the owner (A-330 and following), as A-310 |
| The step budget and the search budget of the research skill (150 steps) | low | HR-007 per skill; the research skill has room |
| The 800-token budget is a guess | low | `Provisional`; the owner's reading settles it |
| The owner's documents are not named yet | blocks slice 1 | the owner names them (DEP-5) |
