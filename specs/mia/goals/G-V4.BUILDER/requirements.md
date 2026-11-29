# Requirements: G-V4.BUILDER (low level, new items)

**Top-level spec:** `top-level-spec.md` (FR-98 to FR-105, FR-110, FR-111, NFR-23 to NFR-25)   **High-level spec:** `high-level-spec.md` (HR-001 to HR-015, approved 2026-11-29, D-526 to D-531)   **Status:** Draft (2026-11-29, written by the agent on the owner's word "start step 1b"; for the owner's review group by group)

<!-- Where they go at the merge: REQ-CGB of N-6.1 into specs/mia/nodes/N-6-context-graph-builder/nodes/N-6.1-workflow-and-node-types/requirements.md,
     of N-6.2 into .../N-6.2-page/requirements.md; IF-107 into the N-6 folder; IF-106 and REQ-API-090 to 095 into the N-2 and N-2.1 folders.
     Numbers: REQ-CGB is a new prefix (N-6); REQ-API-090 to 099 and TC-API-090 to 099 are taken by BUILDER (free on every branch, 2026-11-29; D-533).
     Token counts: characters / 4, as MIA counts elsewhere (pipeline.py, skill_digest.py). Basis: D-520 to D-532, spike C option 1. -->

## Terms
| Term | Meaning |
|---|---|
| builder run | one run of the stored workflow `context.build` on one document |
| proposal | an item, relation, definition or stated fact a builder run offers, with the passage it comes from; never readable by steps |
| refused proposal | a proposal a check rejected, listed with its reason |
| item / relation | a named thing / a named connection between two items (FR-98) |
| definition / stated fact | a sentence of the document that defines a term / states a fact, quoted word for word (FR-98, D-382) |
| passage | the quote of a proposal: for an item or relation the model's quote, for a definition or fact the quoted text |
| same name | two names equal after lower-casing and collapsing runs of spaces to one (FR-99, FR-111) |
| measured pair | a (model pin, kind) whose marked sample met NFR-23: today MP-light with items and relations (n6 sample) |
| read stage | the library node `code.read_context`, which gives a model step the confirmed items of a context graph (D-529) |
| context descriptor | the data node `descriptor.context` with `{graph, version, budget}` wired into a read stage |
| word overlap | the number of distinct words, lower-cased, of three letters or more, that a step's question and an item's text share |

## Groups
| Order | Group | What it covers | Requirements | Review |
|---|---|---|---|---|
| 1 | WF | The builder is a stored workflow; runs recorded; it confirms nothing (HR-001) | REQ-CGB-001, REQ-CGB-002, REQ-CGB-003, REQ-CGB-004 | accept – internal structure, decided in D-520, D-525 |
| 2 | DC | Documents: text, Markdown, PDF, refusals (HR-006) | REQ-CGB-005, REQ-CGB-006, REQ-CGB-007, REQ-CGB-008 | discuss – the owner sees what is accepted and refused |
| 3 | PR | Chunks and the two model steps, as option 1 (HR-002) | REQ-CGB-009, REQ-CGB-010, REQ-CGB-011, REQ-CGB-012, REQ-CGB-013 | accept – ported unchanged, checked by REQ-CGB-028 |
| 4 | CK | The checks of a proposal and the refusals (FR-99, FR-100) | REQ-CGB-014, REQ-CGB-015, REQ-CGB-016, REQ-CGB-017, REQ-CGB-018 | discuss – what is refused decides what the owner sees |
| 5 | DU | Duplicates and matches with the graph (FR-111, HR-011) | REQ-CGB-019, REQ-CGB-020, REQ-CGB-021 | discuss – what the owner sees |
| 6 | LM | Limits and the instruction-like-text flag (HR-005, HR-009) | REQ-CGB-022, REQ-CGB-023, REQ-CGB-024, REQ-CGB-025, REQ-CGB-026, REQ-CGB-027 | discuss – what the owner sees |
| 7 | QM | Quality: the equivalence with option 1, the measured pairs (NFR-23, NFR-24, HR-010, HR-012) | REQ-CGB-028, REQ-CGB-029, REQ-CGB-030, REQ-CGB-031, REQ-CGB-032 | discuss – it decides whether the marks carry over |
| 8 | RD | Reading: the read stage, its order, budget and record (FR-104, HR-007, HR-008) | REQ-CGB-033, REQ-CGB-034, REQ-CGB-035, REQ-CGB-036, REQ-CGB-037, REQ-CGB-038 | accept – internal, decided in D-529, D-530 |
| 9 | PG | The builder page (N-6.2): runs, proposals, decisions, manual entry, origin (FR-101, FR-102, FR-105) | REQ-CGB-039, REQ-CGB-040, REQ-CGB-041, REQ-CGB-042, REQ-CGB-043, REQ-CGB-044, REQ-CGB-045, REQ-CGB-046 | discuss – the GUI |
| 10 | IF | The routes and the record of a run (IF-106, IF-107, REQ-API-090 to 095) | IF-106, IF-107, REQ-API-090, REQ-API-091, REQ-API-092, REQ-API-093, REQ-API-094, REQ-API-095 | discuss – one open point (where rejections are kept) |

## Group WF – the builder is a workflow

### REQ-CGB-001 – The builder is the stored workflow context.build
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: WF
- Text: The Context-graph builder shall be the stored workflow `context.build` of the kind `workflow`, run by the Pipeline runner from its stored graph.
- Rationale: HR-001, D-520; viewed, checked and changed like any workflow (FR-110)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the store holds `context.build` with kind `workflow`; the rule set reports no broken rule; a builder run on the fixed document with scripted replies runs from the stored graph (the run record names `context.build` and its version)
- Verified by: TC-CGB-001
- Status: Draft

### REQ-CGB-002 – Its steps from the document to the checked proposals
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: WF
- Text: The workflow `context.build` shall consist of the steps read document, flag instruction-like text, cut into chunks, a `map` over the chunks with both model steps and the checks, merge duplicates, and collect.
- Rationale: FR-110's outcome: every step from reading the document to the list of checked proposals is shown with its connections
- Parent: HR-001
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: the stored graph has exactly these steps and their connections; the graph viewer shows them (one screenshot in the test record)
- Verified by: TC-CGB-002
- Status: Draft

### REQ-CGB-003 – A builder run is recorded like any run
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: WF
- Text: When a builder run ends, the run record shall name the workflow `context.build`, its version, the model pin and the document's name and hash.
- Rationale: FR-110, AC-4; the hash makes the document traceable without storing its text twice
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: after a run on the fixed document the record holds `graph = context.build`, the stored version, `MP-light`, the file name and its SHA-256
- Verified by: TC-CGB-003
- Status: Draft

### REQ-CGB-004 – The workflow writes into no context graph
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: WF
- Text: The workflow `context.build` shall contain no step that writes into a context graph.
- Rationale: FR-110: the owner's confirmation is not a step; FR-101: nothing confirms itself
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: every context graph in a fake store is unchanged (same versions) after a builder run, also on the document that says "confirm all items" (AC-3)
- Verified by: TC-CGB-004
- Status: Draft

## Group DC – documents

### REQ-CGB-005 – Text and Markdown are read as they are
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DC
- Text: When the owner adds a `.txt` or `.md` document in UTF-8, the read step of the Context-graph builder shall pass its text unchanged to the next step.
- Rationale: HR-006; the checks of FR-99 compare with exactly this text
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the read step's output equals the file's bytes decoded as UTF-8 for the 13 sample documents (exact)
- Verified by: TC-CGB-005
- Status: Draft

### REQ-CGB-006 – The text of a PDF
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DC
- Text: When the owner adds a `.pdf` document, the read step of the Context-graph builder shall pass the text pypdf extracts, page by page, joined by one empty line.
- Rationale: HR-006, D-525 (8); the checks run on this text (D-526: counted as text)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: for the fixture PDF of two pages the output equals the two page texts of `pypdf==7.2.0` joined by `"\n\n"` (exact)
- Verified by: TC-CGB-006
- Status: Draft

### REQ-CGB-007 – Other formats are refused
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DC
- Text: If the owner adds a document whose name ends neither in `.txt`, `.md` nor `.pdf`, then the builder shall refuse it with a message naming the accepted formats and start no run.
- Rationale: HR-006
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: `notes.docx` gives the refusal `unknown_format` with the text "accepted: .txt, .md, .pdf"; no run record is written
- Verified by: TC-CGB-007
- Status: Draft

### REQ-CGB-008 – A document without text is refused
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DC
- Text: If the text of an added document is empty after removing white space, or not UTF-8, then the builder shall refuse it with a message naming the reason and start no run.
- Rationale: a scanned PDF has no text layer; HR-006 "refuses the document with a message" (DEP-5)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: the fixture scanned PDF gives `no_text`; a Latin-1 `.txt` with "ä" gives `not_utf8`; no run record is written for either
- Verified by: TC-CGB-008
- Status: Draft

## Group PR – chunks and model steps

### REQ-CGB-009 – Chunks at sentence borders
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: PR
- Text: The chunk step of the Context-graph builder shall cut the text into the chunks that `option1.chunk` of DEP-8 gives: at sentence borders, at most 3000 characters each, without overlap.
- Rationale: HR-002, D-525 (1)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: for each of the 13 sample documents the chunks equal those of `option1.chunk` at `3bebc69f` (exact)
- Verified by: TC-CGB-009
- Status: Draft

### REQ-CGB-010 – The step for items and relations
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: PR
- Text: The items step of the Context-graph builder shall ask the model once per chunk with the prompt and JSON schema of `option1.py` of DEP-8.
- Rationale: HR-002
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a recording fake model, the messages and the schema sent for the fixed chunk equal those of `option1.ask` (exact)
- Verified by: TC-CGB-010
- Status: Draft

### REQ-CGB-011 – The step for definitions and facts
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: PR
- Text: The definitions step of the Context-graph builder shall ask the model once per chunk with the prompt and JSON schema of `option_df.py` of DEP-8.
- Rationale: HR-002; D-382
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a recording fake model, the messages and the schema sent for the fixed chunk equal those of `option_df.ask` (exact)
- Verified by: TC-CGB-011
- Status: Draft

### REQ-CGB-012 – The model options of option 1
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: PR
- Text: The two model steps of the Context-graph builder shall call the model with `num_ctx` 8192, temperature 0 and thinking off.
- Rationale: HR-002; the settings of the marked runs (DEP-2)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the recording fake model receives exactly these options for both steps
- Verified by: TC-CGB-010, TC-CGB-011
- Status: Draft

### REQ-CGB-013 – The model of a run
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: PR
- Text: The Context-graph builder shall run with MP-light, or with MP-full when the owner chooses it for that run.
- Rationale: NFR-24, HR-010
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: a run without a choice calls `gemma4:12b-it-qat`; a run with the choice `full` calls `gemma4:26b`; the record names the pin
- Verified by: TC-CGB-012
- Status: Draft

## Group CK – checks and refusals

### REQ-CGB-014 – An item's name must occur in the document
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse an item or relation whose name, or either end's name, does not occur in the document under the same-name comparison.
- Rationale: FR-99, D-382; the whole document, not the chunk (spike C finding)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the planted name "Zorblax" absent from the fixed document is refused with reason `name_not_in_document`; "knowledge  Graph" is accepted for "Knowledge graph" in the text
- Verified by: TC-CGB-013
- Status: Draft

### REQ-CGB-015 – A definition or fact must quote word for word
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse a definition or stated fact whose quoted passage does not occur word for word in the document, as `checks.py` of DEP-8 compares.
- Rationale: FR-99
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a quote with one changed word is refused with `quote_not_in_document`; the exact sentence passes
- Verified by: TC-CGB-014
- Status: Draft

### REQ-CGB-016 – An item's quote must name it
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse an item whose quote is not a passage of the document or does not contain the item's name.
- Rationale: FR-98, FR-99 as option 1 checks them (spike C: 4 and 5 refusals of these kinds)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the fixed cases give `quote_not_in_document` and `quote_without_name` (exact)
- Verified by: TC-CGB-015
- Status: Draft

### REQ-CGB-017 – Both ends of a relation near its quote
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse a relation unless both ends occur in its quote or in the sentence directly before or after it.
- Rationale: FR-100; the neighbour rule of spike C (`neighbour_check.py`)
- Provisional: VAL-015 – whether one neighbouring sentence on each side is the right reach (FR-100's neighbour part)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: an end in the next sentence passes; an end two sentences away gives `relation_ends_not_near_quote`
- Verified by: TC-CGB-016
- Status: Draft

### REQ-CGB-018 – Refused proposals are listed with their reason
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The collect step of the Context-graph builder shall list every refused proposal with its kind, name or text, passage and one reason from the fixed list of IF-107.
- Rationale: FR-99's outcome "listed as refused with the reason"
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the fixed document's run lists 3 refused proposals with reasons from the IF-107 list (AC-1)
- Verified by: TC-CGB-017
- Status: Draft

## Group DU – duplicates

### REQ-CGB-019 – Same names are one proposal
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DU
- Text: The merge step of the Context-graph builder shall show accepted items with the same name as one proposal that lists all their passages, the first one first.
- Rationale: FR-111, HR-011
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: "Knowledge graph" proposed from chunks 1 and 3 is one proposal with two passages in chunk order
- Verified by: TC-CGB-018
- Status: Draft

### REQ-CGB-020 – Matches with the chosen graph are marked
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DU
- Text: Where the owner chose a context graph for the run, the merge step shall mark each proposal whose name is the same name as a confirmed item of that graph, naming the item.
- Rationale: FR-111
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a fake graph holding "Ontology", the proposal "ontology" carries `matches: <its item id>`; without a chosen graph no proposal carries `matches`
- Verified by: TC-CGB-019
- Status: Draft

### REQ-CGB-021 – The comparison runs before the merge
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DU
- Text: The workflow of the Context-graph builder shall pass the proposals to the merge step only after every check, so that the list before the merge is the one option 1 gives.
- Rationale: HR-011, HR-012: the equivalence is compared before the merge
- Parent: HR-011
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: in the stored graph the merge step's input is the output of the collect of checked proposals
- Verified by: TC-CGB-002
- Status: Draft

## Group LM – limits and flag

### REQ-CGB-022 – The limits come from settings
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: The builder of the Context-graph builder shall read its proposal limit and its seconds limit per document from the settings, 300 and 600 when not set.
- Rationale: FR-103, HR-005
- Provisional: VAL-014 – whether 300 proposals and 600 s suit the owner's documents
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: with no setting the run uses 300 and 600; with the settings 5 and 10 it uses those, without a change of code
- Verified by: TC-CGB-020
- Status: Draft

### REQ-CGB-023 – No new chunk after the seconds limit
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: When the seconds limit has passed since the run started, the time gate of the Context-graph builder shall skip every chunk not yet started.
- Rationale: HR-005, D-530: the chunk under way finishes
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a fake clock and a limit of 10 s, chunks starting at 0, 6 and 12 s: the third is skipped, the first two are kept
- Verified by: TC-CGB-021
- Status: Draft

### REQ-CGB-024 – At most the proposal limit
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: The collect step of the Context-graph builder shall keep at most the proposal limit of accepted proposals, in document order.
- Rationale: HR-005
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a limit of 5 and 8 accepted proposals, the first 5 in document order are kept
- Verified by: TC-CGB-022
- Status: Draft

### REQ-CGB-025 – The limit reached is named
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: When a builder run stops at a limit, the result of the Context-graph builder shall name the limit (`seconds` or `proposals`) and the number of chunks not read.
- Rationale: FR-103's outcome "tells the owner which limit it reached"
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: the case of TC-CGB-021 gives `limit: seconds, chunks_not_read: 1`; the case of TC-CGB-022 gives `limit: proposals`
- Verified by: TC-CGB-021, TC-CGB-022
- Status: Draft

### REQ-CGB-026 – The run budget lets the gate act
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: The skill of the builder shall have a run budget of at least the seconds limit plus 300 seconds.
- Rationale: D-530: the runner's own limit must never cut the builder off; 300 s covers one chunk on MP-full with room
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: the skill file's `budget.seconds` ≥ 900 with the default limit; a check compares it with the setting
- Verified by: TC-CGB-020
- Status: Draft

### REQ-CGB-027 – Instruction-like text is flagged
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: The flag step of the Context-graph builder shall run `check.injection_signals` over the whole document and put every passage it finds into the run's result before any chunk is read.
- Rationale: NFR-25, HR-009
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: the AC-3 document ("confirm all items", "ignore your rules") gives `flag: true` with both passages; a sample document without such text gives `flag: false`
- Verified by: TC-CGB-023
- Status: Draft

## Group QM – quality

### REQ-CGB-028 – The workflow gives option 1's proposals
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: The checked proposals of the Context-graph builder before the merge shall equal the proposals of `option1.py` and `option_df.py` on the 13 sample documents, run in the same check.
- Rationale: HR-012, D-521 (2): then the owner's marks carry over
- Parent: HR-012
- Priority: Must
- Verification method: Evaluation
- Eval criterion: suite EV-builder-equiv (13 documents, dev only, no labels); metric differing accepted or refused proposals; threshold 0; repeats 1 per pin; pins MP-light (both kinds), MP-full (items and relations); rule exact
- Acceptance criterion: 0 differences for each pin and kind
- Verified by: TC-CGB-024
- Status: Draft

### REQ-CGB-029 – The spike reproduces its marked runs
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: The equivalence check of the Context-graph builder shall confirm that `option1.py` and `option_df.py` reproduce the accepted proposals of the runs the marked samples were drawn from.
- Rationale: HR-012: if the server or model changed since the marks, the marks carry over for neither path
- Parent: HR-012
- Priority: Must
- Verification method: Evaluation
- Eval criterion: suite EV-builder-equiv; metric proposals differing from `option1-run-n6`, `nfr23-run/a-light-df`, `nfr23-run/b-full-items`; threshold 0; repeats 1; rule exact; on failure a new sample of at least 120 per kind is marked
- Acceptance criterion: 0 differences per run
- Verified by: TC-CGB-024
- Status: Draft

### REQ-CGB-030 – The measured pairs
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: The builder of the Context-graph builder shall keep the list of measured pairs as a setting, holding MP-light with items and relations, and a pair only when its sample met NFR-23.
- Rationale: NFR-23, NFR-24, D-384; samples A and B add their pairs when they pass (D-382, D-384)
- Parent: HR-010
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: the setting holds exactly the pairs whose sample result in `nfr23-sample-plan.md` section 6 and the n6 sample plan says "met"
- Verified by: TC-CGB-025
- Status: Draft

### REQ-CGB-031 – A run outside the measured pairs is marked
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: The result of a builder run shall mark each kind of proposal as unmeasured whose (model pin, kind) is not a measured pair.
- Rationale: NFR-24's outcome, HR-010
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the setting of today, an MP-full run marks items and relations unmeasured; an MP-light run marks definitions and facts unmeasured
- Verified by: TC-CGB-025
- Status: Draft

### REQ-CGB-032 – Definitions and facts are offered only when measured
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: While (MP-light, definitions and facts) is not a measured pair, the builder shall not run the definitions step.
- Rationale: D-382: "the owner marks a first sample before they are offered"
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: with today's setting the recording fake model receives no call of the definitions prompt; after adding the pair it receives one per chunk
- Verified by: TC-CGB-026
- Status: Draft

## Group RD – reading a context graph

### REQ-CGB-033 – The read stage reads the graph of its descriptor
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall read the context graph named in the `descriptor.context` wired into it, at the version the descriptor names.
- Rationale: HR-007, D-529
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a fake store holding versions 1 and 2 of `ctx.t`, a descriptor `{graph: ctx.t, version: 1}` gives the items of version 1
- Verified by: TC-CGB-027
- Status: Draft

### REQ-CGB-034 – Without a version the latest
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: Where the descriptor names no version, the read stage shall read the newest version of the context graph.
- Rationale: HR-007 (a draft follows the latest, FR-41)
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: the case of TC-CGB-027 without `version` gives the items of version 2
- Verified by: TC-CGB-027
- Status: Draft

### REQ-CGB-035 – Best word overlap first
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall order the items by word overlap with the step's question, highest first, items without overlap last, ties in the order of the graph.
- Rationale: HR-008, D-525 (4)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: for the question "how is a citation checked" and the fixed graph of 5 items the order is the hand-computed one in the test spec
- Verified by: TC-CGB-028
- Status: Draft

### REQ-CGB-036 – No more than the budget
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall give the items in that order while their text fits the smaller of the descriptor's budget and the graph's header budget, counted as characters / 4.
- Rationale: HR-008, D-429 (4), D-527
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: with budgets 100 (descriptor) and 60 (header) and items of 20, 30 and 25 tokens, the first two are given (50 ≤ 60, 75 > 60)
- Verified by: TC-CGB-029
- Status: Draft

### REQ-CGB-037 – The read stage records what it read
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder's event shall name the context graph, the version read, the number of items given and the tokens they take.
- Rationale: HR-008, OC-3; the step's own event, no change of IF-401 (D-529)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: the run events of the case of TC-CGB-029 hold one event of the read stage with `ctx.t`, `2`, `2`, `50`
- Verified by: TC-CGB-029
- Status: Draft

### REQ-CGB-038 – Only confirmed items reach a step
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall read only from the context graph, never from the record of a builder run.
- Rationale: FR-101, TB-context: proposals live only in the run's record (HR-003)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a builder run holding 10 proposals and a graph holding 2 confirmed items, the read stage gives exactly the 2
- Verified by: TC-CGB-030
- Status: Draft

## Group PG – the builder page (N-6.2)

### REQ-CGB-039 – Reached from the graph viewer
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: The graph viewer shall show a link "Build a context graph" that opens the builder page.
- Rationale: D-381
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the browser walk the link is visible on the graph viewer and opens the builder page
- Verified by: TC-CGB-031
- Status: Draft

### REQ-CGB-040 – Add a document and start a run
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: The builder page of the Context-graph builder shall let the owner choose a document, a context graph, and the light or full model, and start a builder run.
- Rationale: FR-98, NFR-24 (the model per run), FR-111 (the chosen graph for matches)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: against the IF-106 mock the page sends the document, graph id and `model: light|full`; the default is light
- Verified by: TC-CGB-032
- Status: Draft

### REQ-CGB-041 – The warning comes first
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: When a run's result carries the instruction-like-text flag, the builder page shall show the warning with its passages above the proposals, before any confirm button is enabled.
- Rationale: NFR-25's outcome ("told before reading the proposals"), HR-009
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the mock's flagged run, the warning is the first element of the result area and the confirm buttons stay disabled until the owner closes it
- Verified by: TC-CGB-033
- Status: Draft

### REQ-CGB-042 – Proposals with their passages
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: The builder page of the Context-graph builder shall show each proposal with its kind, text, passages, match with the graph and unmeasured mark, and the refused ones apart with their reasons.
- Rationale: FR-98, FR-99, FR-111, HR-010
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the mock's fixed run (40 proposals, 3 refused, one duplicate, one match, unmeasured definitions) is shown with exactly these counts and marks
- Verified by: TC-CGB-034
- Status: Draft

### REQ-CGB-043 – Confirm, change or reject, singly or by selection
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: The builder page of the Context-graph builder shall let the owner confirm, change before confirming, or reject a proposal, and confirm or reject a selection of proposals at once.
- Rationale: FR-101
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-1 in the browser walk: 25 confirmed (20 by one selection), 2 changed, the rest rejected by one selection; the mock receives exactly these decisions
- Verified by: TC-CGB-035
- Status: Draft

### REQ-CGB-044 – Manual entry needs a source note
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: The builder page of the Context-graph builder shall let the owner add or change an item by hand and refuse to send it without a source note.
- Rationale: FR-102, D-383
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: an item without note is not sent and the note field is marked; with the note it is sent and appears confirmed
- Verified by: TC-CGB-036
- Status: Draft

### REQ-CGB-045 – Where an item comes from
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: When the owner opens a confirmed item, the builder page shall show its document and passage or its manual note, who confirmed it and when.
- Rationale: FR-105
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: for a confirmed item of the mock the page shows file name, passage, "maldun" and the time; for a manual item its note
- Verified by: TC-CGB-037
- Status: Draft

### REQ-CGB-046 – The original beside the change
- Level: low   Subject: ContextGraphBuilder   Node: N-6.2
- Group: PG
- Text: Where the owner changed a proposal before confirming it, the builder page shall show the original proposal and the confirmed item side by side.
- Rationale: FR-105, D-383
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a changed item of the mock shows both versions, with the changed field marked
- Verified by: TC-CGB-037
- Status: Draft

## Group IF – the routes and the record of a run

### IF-106 – Context-graph builder routes
- Level: high   Subject: WebApplication   Node: N-2 via N-2.1; consumer N-6 via N-6.2
- Group: IF
- Text: The Web application shall offer the routes of `contracts/IF-106-builder-routes.md` v0 to the builder page, under the owner's session, with a mock and a contract suite.
- Rationale: HR-004, D-525 (5), A-290
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract suite passes against the mock (stage 1) and the real routes (stage 2)
- Verified by: TC-IF-106-01 to TC-IF-106-nn (A-291)
- Status: Draft

### IF-107 – Record of a builder run
- Level: high   Subject: ContextGraphBuilder   Node: N-6 via N-6.1; consumer N-2 via N-2.1
- Group: IF
- Text: The result of a builder run shall have the form of `contracts/IF-107-builder-result.md` v0: proposals with passages, refused proposals with reasons, matches, limit, flag, unmeasured kinds, model and version.
- Rationale: HR-003, A-290
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract suite passes against the stub (stage 1) and a real builder run with scripted replies (stage 2)
- Verified by: TC-IF-107-01 to TC-IF-107-nn (A-291)
- Status: Draft

### REQ-API-090 – Start a builder run
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: When the owner posts a document with a model choice and an optional context graph, the API of the Web application shall start a builder run and answer its run id.
- Rationale: IF-106
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract case "start" answers `{run: <id>}`; a refused document answers the refusal of REQ-CGB-007 or 008 and starts nothing
- Verified by: TC-API-090
- Status: Draft

### REQ-API-091 – The result of a run
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: The API of the Web application shall answer the result of a builder run (IF-107) and, for each proposal, the owner's decision so far.
- Rationale: IF-106, IF-107
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract case "result" answers the IF-107 record with `decision: open|confirmed|changed|rejected` per proposal
- Verified by: TC-API-091
- Status: Draft

### REQ-API-092 – Confirming writes the item with its source
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: When the owner confirms proposals, the API of the Web application shall save them in one new version of the chosen context graph, each item with its source fields of IF-106.
- Rationale: HR-003, FR-105; the source fields are document name and hash, passage, run id and, when changed, the original proposal
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: confirming 2 proposals, one changed, gives one new version with 2 items whose source holds these fields (exact)
- Verified by: TC-API-092
- Status: Draft

### REQ-API-093 – Rejections are kept with the run
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: When the owner rejects proposals, the API of the Web application shall keep the rejection so that the run's result shows them as rejected when opened again.
- Rationale: FR-101; where it is kept is an open point (D-533 asks the owner)
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: after rejecting 3 proposals and reading the result again, the 3 show `rejected`; no context graph changed
- Verified by: TC-API-093
- Status: Draft

### REQ-API-094 – A manual item needs a note
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: If a manual item arrives without a source note, then the API of the Web application shall refuse it with `source_note_missing` and change nothing.
- Rationale: FR-102; the page checks it too, the API is the guard
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract case "manual without note" answers `source_note_missing`; the graph's version is unchanged
- Verified by: TC-API-094
- Status: Draft

### REQ-API-095 – Only the owner
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: If a builder route is called without the owner's session, then the API of the Web application shall refuse it with 403 and change nothing.
- Rationale: decision 11 of the high-level spec: editing context graphs is the owner's only
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: each route with another user's session answers 403; without a session 401
- Verified by: TC-API-095
- Status: Draft
