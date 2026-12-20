# Requirements of G-V4.REVIEWCTX (nodes N-3.2, N-5 and N-2.4.1)

Draft by the agent, 2026-12-13, from `high-level-spec.md` (approved by the owner the same day) and D-981 to D-984. They move into the node files of N-3.2, N-5 and N-2.4.1 at the merge, as the earlier subgoals' did. The new library versions are data (D-981 (1)); a requirement on a skill is a requirement on the Pipeline runner that runs it. Defined terms: field (a context of one field of expertise), registry (the graph ctx.fields), read (one run of the stage `code.read_context@1`).

Assumption ASM-RCX-001: the review skills have no stored graph when this subgoal merges; the runs take the old runner, as in the spike (`research.md`, S-1). If the owner imports one, the same routes are made in the stored graph through the editor.

## Groups of G-V4.REVIEWCTX
| Order | Group | What it covers | Requirements | Review |
|---|---|---|---|---|
| 1 | GR | Five graphs, their headers, sources, edits (FR-122, FR-125) | REQ-RCX-001, REQ-RCX-002, REQ-RCX-003, REQ-RCX-004, REQ-RCX-005, REQ-RCX-030, REQ-RCX-031 | discuss – the owner sees the graphs and the editor |
| 2 | RT | The registry of fields, the choice of the graph, the failure cases, a new field (HR-004, HR-019) | REQ-RCX-006, REQ-RCX-007, REQ-RCX-008, REQ-RCX-009, REQ-RCX-010, REQ-RCX-011, REQ-RCX-033, REQ-RCX-034 | discuss – the owner designed the routing |
| 3 | RD | The read, what reaches the prompt, permissions (HR-002, HR-005) | REQ-RCX-012, REQ-RCX-013, REQ-RCX-014, REQ-RCX-015, REQ-RCX-016, REQ-RCX-017 | accept – the existing read stage, checked by the same helpers |
| 4 | SK | The five skills and their versions (HR-001, HR-004) | REQ-RCX-018, REQ-RCX-019, REQ-RCX-020, REQ-RCX-021, REQ-RCX-022, REQ-RCX-023, REQ-RCX-032 | discuss – decides what the owner's skills do |
| 5 | RC | Record, limits and the comparison (HR-006, HR-007, NFR-032, NFR-033) | REQ-RCX-024, REQ-RCX-025, REQ-RCX-026, REQ-RCX-027, REQ-RCX-028 | discuss – the owner reads the record and sees the limits |
| 6 | NC | The no-code rule (HR-008) | REQ-RCX-029 | discuss – the owner's rule |

### REQ-RCX-001 – Five named graphs
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: GR
- Text: The Graph tables shall hold five context graphs named ctx.review, ctx.optimisation, ctx.signals, ctx.numerical_analysis and ctx.algebra.
- Rationale: HR-003, the owner's field list (D-982)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a listing of the store (a copy) names exactly these five IDs, each of kind context
- Verified by: TC-RCX-001
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-002 – Header and budget of each graph
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: GR
- Text: The Graph tables shall give each of the five graphs categories, relations and a budget in its header.
- Rationale: D-632: categories, relations and budget are per graph, in the header (HR-003)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the header of each of the five graphs has the keys categories, relations and budget
- Verified by: TC-RCX-001
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-003 – A source note on every readable item
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: GR
- Text: The Graph tables shall give every readable item of the five graphs a source note.
- Rationale: FR-122: every item shows where it comes from; REQ-GTB-071 gives the field
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: a read of each graph on a copy of the store gives 0 items without a source note
- Verified by: TC-RCX-001
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-004 – A change of the review's graph is a version
- Level: low   Subject: GraphApp
- Node: N-5
- Group: GR
- Text: When the owner keeps a change of ctx.review, the Graph app shall store it as a new version and offer the restore of the earlier version.
- Rationale: FR-125: the same versions and restore as any graph
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: after one change the version count is one higher; after the restore the text equals the first version byte for byte
- Verified by: TC-RCX-002
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-005 – A rule-breaking change is refused
- Level: low   Subject: GraphApp
- Node: N-5
- Group: GR
- Text: If a change of ctx.review breaks a rule of the context kind, then the Graph app shall refuse the change and name the rule.
- Rationale: FR-125: the same checks as any graph
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: a change that breaks the source-note rule is refused and the answer names that rule; the stored versions are unchanged
- Verified by: TC-RCX-002
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-006 – The registry lists the fields
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: RT
- Text: The Graph tables shall hold a registry graph ctx.fields with one item per field naming its keywords and the graph to read, and an empty graph ctx.none.
- Rationale: D-986: the registry is what makes a new context a data entry (NFR-035)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the store holds ctx.fields with one item per field, each item names a graph, and ctx.none has no item
- Verified by: TC-RCX-003
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; changed 2026-12-13 (D-986): the topic step is replaced by the registry; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-007 – The first item is other
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: RT
- Text: The Graph tables shall keep as the first item of ctx.fields the item other, with no keywords and the graph ctx.none.
- Rationale: the read stage keeps ties in graph order, so the first item wins when no item shares a word with the question (spike S-2)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the first item of ctx.fields is named other, has no keywords and names ctx.none
- Verified by: TC-RCX-003
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; changed 2026-12-13 (D-986): the topic step is replaced by the registry; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-008 – A matching field reads two graphs
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RT
- Text: The Pipeline runner shall read ctx.review and then the graph that the best-matching item of ctx.fields names.
- Rationale: D-984, D-986: the pipeline chooses the graph, the code does not
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: for a question that matches the keywords of one field, the reads are [ctx.review, ctx.fields, the field's graph]
- Verified by: TC-RCX-003
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; changed 2026-12-13 (D-986): the topic step is replaced by the registry; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-009 – A question that matches no field
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RT
- Text: The Pipeline runner shall read ctx.none as the field graph when no item of ctx.fields shares a word with the question.
- Rationale: D-984: the review's own knowledge applies to every review; spike S-2
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: for a question that shares no word with any field, the field read is ctx.none and the prompt holds no field text
- Verified by: TC-RCX-003
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; changed 2026-12-13 (D-986): the topic step is replaced by the registry; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-010 – An unreadable registry leaves no field text
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RT
- Text: If the registry cannot be read, then the Pipeline runner shall run the model step with an empty field paragraph.
- Rationale: a registry that is missing or down must not stop a review (REQ-RUN-063's spirit)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a store that raises on the read of ctx.fields, the run ends done and the field paragraph is empty
- Verified by: TC-RCX-004
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; changed 2026-12-13 (D-986): the topic step is replaced by the registry; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-011 – A failed read leaves the step without graph text
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RT
- Text: If the read of a graph fails, then the Pipeline runner shall run the model step with an empty graph paragraph.
- Rationale: a store that is down must not stop a review; the library field on_error with a default does it (S-1)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a store that raises on read, the run ends done and the graph paragraph is empty
- Verified by: TC-RCX-005
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-012 – The read is the existing read stage
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RD
- Text: The Pipeline runner shall read each graph with the stage code.read_context@1, a descriptor of the graph and a token budget.
- Rationale: HR-002: the stage gives confirmed items only, within the budget
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the pipeline holds no other node that reads a graph; the prompt text equals the stage's text
- Verified by: TC-RCX-006
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-013 – The descriptor names no version
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RD
- Text: The Pipeline runner shall read ctx.review at the newest version, with no version named in the descriptor of a review route.
- Rationale: FR-125: the next review reads the new version
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a store of two versions of ctx.review, the read gives the items of version 2
- Verified by: TC-RCX-002
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-014 – Confirmed items only reach the prompt
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RD
- Text: The Pipeline runner shall put the confirmed items of the graph read into the prompt of the model step and no item marked proposed.
- Rationale: FR-122, NFR-031
- Parent: HR-014
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph with one proposed and two confirmed items gives a prompt with the two and not the proposed text, on 5 of 5 routes
- Verified by: TC-RCX-006
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-015 – The graph text is marked as data
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RD
- Text: The Pipeline runner shall put the graph texts under the headings 'Review knowledge (confirmed, data):' and 'Field knowledge (confirmed, data):' before the research question.
- Rationale: BUILDER's rule: text reaches a prompt through a slot of the template, as data (HR-005)
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: the prompt holds each heading once and the question after the two graph texts (exact order)
- Verified by: TC-RCX-006
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-016 – The skill's tools and permissions stay
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RD
- Text: The Pipeline runner shall run a new version of a skill with the same tools and the same maximum safety as the version before it.
- Rationale: NFR-031: a graph never gives a skill a tool, network or write access
- Parent: HR-014
- Priority: Must
- Verification method: Test
- Acceptance criterion: the tools and max_safety lines of each new skill file equal those of the previous version
- Verified by: TC-RCX-007
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-017 – The graph text stays within the budget
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RD
- Text: The Pipeline runner shall cut the graph text of a read at the budget of its descriptor.
- Rationale: NFR-033; the stage cuts the list at the budget
- Parent: HR-016
- Priority: Must
- Verification method: Test
- Acceptance criterion: the tokens in the read step's event are at most the descriptor's budget on 5 of 5 routes
- Verified by: TC-RCX-006
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-018 – review_abstract reads by field
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall run the new version of review_abstract with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step.
- Rationale: D-981 (2): the four review skills read
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the scripted run of review_abstract gives the reads of REQ-RCX-008 and a prompt as in REQ-RCX-014
- Verified by: TC-RCX-008
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-019 – review_full reads by field
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall run the new version of review_full with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step.
- Rationale: D-981 (2)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: as REQ-RCX-018 for review_full
- Verified by: TC-RCX-008
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-020 – review_section reads by field
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall run the new version of review_section with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step.
- Rationale: D-981 (2)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: as REQ-RCX-018 for review_section
- Verified by: TC-RCX-008
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-021 – review_keywords reads by field
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall run the new version of review_keywords with the reads of REQ-RCX-008 and REQ-RCX-009 before its model step.
- Rationale: D-981 (2): the keyword planning can use the graph's terms
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: as REQ-RCX-018 for review_keywords
- Verified by: TC-RCX-008
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-022 – Research planning reads by field
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall run the planning step of the new research pipeline escalate with the reads of REQ-RCX-008 and REQ-RCX-009 before it plans.
- Rationale: D-982 (1): the escalate pipeline only; slice 3
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the scripted run of the escalate branch gives the reads of REQ-RCX-008 in the planning prompt; the other research pipelines are byte for byte unchanged
- Verified by: TC-RCX-009
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-023 – New versions beside the old
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall keep the previous node and pipeline versions of a changed skill in the library.
- Rationale: HR-001: library data only; the old versions are the way back and the 'without' of the comparison
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: for each changed skill the old pipeline file is unchanged and the new skill file names the new pipeline; the library check reports no problem
- Verified by: TC-RCX-007
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-024 – The record names graph and version
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RC
- Text: The Pipeline runner shall name the graph and its version in the done event of each read step.
- Rationale: FR-126 in the done-event form (D-983 (1))
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: in 25 of 25 scripted runs the done event of each read names graph ID and version inside its first 200 characters
- Verified by: TC-RCX-010
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-025 – What the record shows per route
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RC
- Text: The Pipeline runner shall show in the record of a run the read of ctx.none as field graph when no field matches, and no read for a skill that was not changed.
- Rationale: FR-126
- Parent: HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: the record of a run with no matching field names ctx.none as field graph; the record of an unchanged skill has none
- Verified by: TC-RCX-010
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-026 – The step limit follows the steps added
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RC
- Text: The Pipeline runner shall allow a changed skill the steps of its old limit plus the steps its new pipeline adds on the longest route.
- Rationale: D-983 (3): the read steps count as steps (S-1)
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the skill file's steps equal the old value plus the added steps, and a scripted run on the longest route ends done, not 'budget exceeded: steps'
- Verified by: TC-RCX-011
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-027 – The time limit stays
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RC
- Text: The Pipeline runner shall keep the time limit of a changed skill equal to that of the version before it.
- Rationale: NFR-033: time and token limits unchanged
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the seconds of each new skill file equal those of the previous one (exact)
- Verified by: TC-RCX-011
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-028 – The owner can run with and without
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RC
- Text: Where a new skill version exists, the Pipeline runner shall let the owner start a run on the pipeline of the version before it.
- Rationale: NFR-032: one input with and without the graph; `Core.run(pipeline=...)` exists
- Parent: HR-015
- Priority: Must
- Verification method: Test
- Acceptance criterion: one input run on the new and on the previous pipeline gives two records that differ in the pipeline version and the reads
- Verified by: TC-RCX-012
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13

### REQ-RCX-029 – No program file changes
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: NC
- Text: The Pipeline runner shall run a branch of this subgoal that changes no file the product runs outside the folders tests, tools and eval.
- Rationale: OC-4, FR-127
- Parent: HR-008, HR-013
- Priority: Must
- Verification method: Test
- Acceptance criterion: the changed files against goal/v4 hold 0 Python, JavaScript, shell or style files outside tests, tools and eval
- Verified by: TC-RCX-013
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13; A-343 (2026-12-20): met and verified on REVIEWCTX's branch, the branch check retired after the merge

### REQ-RCX-030 – The headers pass the rules
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: GR
- Text: The Graph tables shall give each of the five graphs a header that passes the rules of the context kind.
- Rationale: HR-003; split from REQ-RCX-002
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the rule check passes the header of each of the five graphs on a copy of the store
- Verified by: TC-RCX-001
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new (split from REQ-RCX-002); Approved in batch in Emacs on 2026-12-13

### REQ-RCX-031 – The budget starts at 800 tokens
- Level: low   Subject: Persistence
- Node: N-3.2
- Group: GR
- Text: The Graph tables shall start the budget of each of the five graphs at 800 tokens.
- Rationale: two graphs of 800 tokens leave the prompt inside the 8192-token window; the value is a guess (HR-003)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the budget in the header of each of the five graphs is 800 (exact)
- Provisional: VAL-017 – whether 800 tokens per graph suit the reviews the owner reads
- Verified by: TC-RCX-001
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new (split from REQ-RCX-002); Approved in batch in Emacs on 2026-12-13

### REQ-RCX-032 – Each step reads what its row names
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: SK
- Text: The Pipeline runner shall run each model step of a changed pipeline with the reads named for it in the table "Context per step" and with no read where the table names none.
- Rationale: HR-018, D-985: answer steps of the research pipeline get no background knowledge
- Parent: HR-018
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the scripted runs of the escalate branch the prompts of plan hold graph text and the prompts of write, write1, write2, requery, ask_calc and compose hold none (exact)
- Verified by: TC-RCX-009
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new (D-985); Approved in batch in Emacs on 2026-12-13

### REQ-RCX-033 – A new field joins as data
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RT
- Text: Where the owner adds a graph and one item to ctx.fields, the Pipeline runner shall read that graph for questions that match the item, with no change to a node, pipeline or skill file.
- Rationale: NFR-035, D-986: a new context is a data entry
- Parent: HR-004, HR-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: after one graph and one item are added to a copy of the store, a matching question puts the new graph's text into the prompt of 5 of 5 consumers, and 0 files of library and skills differ (exact)
- Verified by: TC-RCX-014
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new (D-986); Approved in batch in Emacs on 2026-12-13

### REQ-RCX-034 – A registry without a confirmed item leaves no field text
- Level: low   Subject: TaskRuntime
- Node: N-2.4.1
- Group: RT
- Text: If ctx.fields holds no confirmed item, then the Pipeline runner shall run the model step with an empty field paragraph.
- Rationale: an emptied or still unconfirmed registry must not stop a review; spike S-4 (research.md)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a registry that has no item, and with a registry whose only item is marked proposed, the run ends done and the field paragraph is empty (exact)
- Verified by: TC-RCX-004
- Binding: fixed
- Status: Approved
- History: G-V4.REVIEWCTX Plan step 3, 2026-12-13, new (edge case found while writing the test spec); Approved confirmed in Emacs on 2026-12-13

