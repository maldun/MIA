# Requirements: G-V4.BUILDER (low level, new items)

**Top-level spec:** `top-level-spec.md` (FR-98 to FR-105, FR-110, FR-111, NFR-23 to NFR-25)   **High-level spec:** `high-level-spec.md` (HR-001 to HR-015, approved 2026-11-29, D-526 to D-531)   **Status:** Draft (2026-11-29, written by the agent on the owner's word "start step 1b"); groups WF to RD approved (D-533) except REQ-CGB-038 (changed by D-534); groups CL, ED, IF rewritten after D-534 and approved (D-536, D-537): all requirements approved

<!-- Where they go at the merge: REQ-CGB of N-6.1 into specs/mia/nodes/N-6-context-graph-builder/nodes/N-6.1-workflow-and-node-types/requirements.md,
     the command (CL) into the N-6 folder; REQ-GA-200 to 206 into N-5; IF-107 into the N-6 folder; IF-106 and REQ-API-090 to 095 into the N-2 and N-2.1 folders.
     Numbers: REQ-CGB is a new prefix (N-6); REQ-API-090 to 099 and TC-API-090 to 099 are taken by BUILDER (free on every branch, 2026-11-29; D-533).
     Token counts: characters / 4, as MIA counts elsewhere (pipeline.py, skill_digest.py). Basis: D-520 to D-532, spike C option 1. -->

## Terms
| Term | Meaning |
|---|---|
| builder run | one run of the stored workflow `context.build` on one document |
| proposal | an item, relation, definition or stated fact a builder run offers, with the passage it comes from; saved as an item marked proposed, never given to a step |
| proposed mark | the field `proposed` in an item's data: `{run, document, sha256, passages, passage_match, original}` (A-303: `sha256` the document's hash, `passages` the quoted passages; A-314: `passage_match` the proposal's list of IF-107 v1, absent in a mark written before A-312); removed when the owner confirms (D-534) |
| refused proposal | a proposal a check rejected, listed with its reason |
| item / relation | a named thing / a named connection between two items (FR-98) |
| definition / stated fact | a sentence of the document that defines a term / states a fact, quoted word for word (FR-98, D-382) |
| passage | the quote of a proposal: for an item or relation the model's quote, for a definition or fact the quoted text |
| same name | two names equal after lower-casing and collapsing runs of spaces to one (FR-111: duplicates) |
| spike's name comparison | `checks.entity_in_source` of DEP-8: lower case; punctuation, hyphens and underscores as spaces; runs of spaces as one; the plural endings -s, -es, -ies; a name with a short form in brackets counts under either (FR-99, D-872) |
| spike's quote comparison | `checks.norm` of DEP-8 on quote and document: lower case, punctuation as spaces, runs of spaces as one; the quote is a substring of the document (FR-99, D-872) |
| measured pair | a (model pin, kind) whose marked sample met NFR-23: today MP-light with items and relations (n6 sample) |
| read stage | the library node `code.read_context`, which gives a model step the confirmed items of a context graph (D-529) |
| context descriptor | the data node `descriptor.context` with `{graph, version, budget}` wired into a read stage |
| word overlap | the number of distinct words, lower-cased, of three letters or more, that a step's question and an item's text share |

## Groups
| Order | Group | What it covers | Requirements | Review |
|---|---|---|---|---|
| 1 | WF | The builder is a stored workflow; runs recorded; it confirms nothing; a failing model server ends the run (HR-001) | REQ-CGB-001, REQ-CGB-002, REQ-CGB-003, REQ-CGB-004, REQ-CGB-050 | accept – internal structure, decided in D-520, D-525 |
| 2 | DC | Documents: text, Markdown, PDF, refusals (HR-006) | REQ-CGB-005, REQ-CGB-006, REQ-CGB-007, REQ-CGB-008 | discuss – the owner sees what is accepted and refused |
| 3 | PR | Chunks and the two model steps, as option 1 (HR-002) | REQ-CGB-009, REQ-CGB-010, REQ-CGB-011, REQ-CGB-012, REQ-CGB-013, REQ-CGB-044 | accept – ported unchanged, checked by REQ-CGB-028 |
| 4 | CK | The checks of a proposal and the refusals (FR-99, FR-100) | REQ-CGB-014, REQ-CGB-015, REQ-CGB-016, REQ-CGB-017, REQ-CGB-018, REQ-CGB-048, REQ-CGB-049 | discuss – what is refused decides what the owner sees |
| 5 | DU | Duplicates and matches with the graph (FR-111, HR-011) | REQ-CGB-019, REQ-CGB-020, REQ-CGB-021 | discuss – what the owner sees |
| 6 | LM | Limits and the instruction-like-text flag (HR-005, HR-009) | REQ-CGB-022, REQ-CGB-023, REQ-CGB-024, REQ-CGB-025, REQ-CGB-026, REQ-CGB-027 | discuss – what the owner sees |
| 7 | QM | Quality: the port equals option 1 on the same replies, the quality of the shipped path, the measured pairs (NFR-23, NFR-24, HR-010, HR-012) | REQ-CGB-028, REQ-CGB-029, REQ-CGB-030, REQ-CGB-031, REQ-CGB-032 | discuss – it decides whether the marks carry over |
| 8 | RD | Reading: the read stage, its order, budget and record (FR-104, HR-007, HR-008) | REQ-CGB-033, REQ-CGB-034, REQ-CGB-035, REQ-CGB-036, REQ-CGB-037, REQ-CGB-038 | accept – internal, decided in D-529, D-530 |
| 9 | CL | The command for files and folders (D-534) | REQ-CGB-039, REQ-CGB-040, REQ-CGB-041, REQ-CGB-042, REQ-CGB-043 | approved (D-536) |
| 10 | ED | The editor: proposed items, confirm selected, build from file, source and original (D-534) | REQ-GA-200, REQ-GA-201, REQ-GA-202, REQ-GA-203, REQ-GA-204, REQ-GA-205, REQ-GA-206, REQ-GA-207, REQ-GA-208, REQ-GA-209, REQ-GA-210, REQ-GA-211 | REQ-GA-200 to 208 approved item by item (D-537); REQ-GA-209 approved 2026-12-01 (D-943); REQ-GA-210 Draft (A-314) |
| 11 | IF | The build route and the record of a run (IF-106, IF-107) | IF-106, IF-107, REQ-API-090, REQ-API-091, REQ-API-092, REQ-API-093, REQ-API-094, REQ-API-095 | approved (D-537) |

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

## Group DC – documents

### REQ-CGB-050 – A model server that fails ends the run
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: WF
- Text: When a builder request to the model server ends in a connection error or a read timeout, the builder shall end the run with the sentence of REQ-RUN-003 as error and save no version.
- Rationale: a connection error is a server that cannot be reached, drops the connection or ends the request without an answer. V-15, found when Ollama was restarted during a run on 2026-12-05: the dropped connection ("Server disconnected without sending a response") became `bad_reply` for every chunk, the build ended `done` with no proposals and the route saved an empty version; `bad_reply` is a reply that does not fit the schema (REQ-CGB-018), not a server error. Refused or reset connections already end the run (`pipeline_model._unreachable`). A read that times out is a server that does not answer, not a reply that fails the schema, so it ends the run too (D-951, V-20); no retry (D-949). The run log's status of such a run is `error` with the sentence as its error (REQ-RUN-003); `failed` is the state of the route (IF-106) (V-18).
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: with each of five errors from the model client (connection refused, connection reset, the server drops the connection without an answer, the connection ends while the answer is read, a read timeout) a build through `Core` raises with the sentence of REQ-RUN-003 and the run log's status is `error` with that sentence; through the route the run's state is `failed` with that sentence as `error` and the chosen graph keeps its version; a reply that does not fit the schema still gives `bad_reply` and the run ends `done`
- Verified by: TC-CGB-059, TC-CGB-060
- Status: Approved
- History: G-V4.BUILDER Verify round two, 2026-12-05, new (A-313, V-15), needs the owner's approval; A-316 (D-951): read timeout named, run log word `error` (V-18, V-20); Approved confirmed in Emacs on 2026-12-05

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-007 – Other formats are refused
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: DC
- Text: If the owner adds a document whose name ends neither in `.txt`, `.md` nor `.pdf` (the ending compared without regard to case), then the builder shall refuse it with a message naming the accepted formats and start no run.
- Rationale: HR-006
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: `notes.docx` gives the refusal `unknown_format` with the text "accepted: .txt, .md, .pdf"; no run record is written; `NOTES.MD` is accepted and `notes.DOCX` refused
- Verified by: TC-CGB-007, TC-CGB-056
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533); A-308 (D-945 (5), (6), 2026-12-01): ending compared without case (V-7); approved again by the owner 2026-12-02 (D-945)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-044 – One warm-up request before the first chunk
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: PR
- Text: Before it reads the first chunk, the builder shall send the model one fixed request, the definitions prompt on the text "A sample is a set of documents that the owner marks." with the options of REQ-CGB-012 and the pin of the run, drop its answer, and go on when the request fails.
- Rationale: D-884, D-885: the first request after a model load gives other wording than every later one, the later ones are repeatable; with the warm-up, cold and warm runs gave equal proposals on the 13 sample documents (2026-12-01)
- Parent: HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: a build with a recording fake model makes the warm-up its first call and sends it exactly once, with option_df's prompt and schema on that text, the options of REQ-CGB-012 and the pin of the run; with a model that raises on it the record equals the record without the raise
- Verified by: TC-CGB-053
- Status: Approved
- History: G-V4.BUILDER Implement T-03, 2026-12-01, new; decided by the owner in D-885 (questionnaire, as recommended); installed with A-298

## Group CK – checks and refusals

### REQ-CGB-014 – An item's name must occur in the document
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse an item or relation whose name, or either end's name, does not occur in the document under the spike's name comparison.
- Rationale: FR-99 (D-872), D-382; the whole document, not the chunk (spike C finding)
- Changed: 2026-11-29, D-872 (the spike's comparison instead of case and spaces only), decided by the owner
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the planted name "Zorblax" absent from the fixed document is refused with reason `name_not_in_document`; "knowledge  Graph" is accepted for "Knowledge graph" in the text, "knowledge-graphs" for "knowledge graph", "LLMs" for "Large Language Models (LLMs)"
- Verified by: TC-CGB-013
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-015 – A definition or fact must quote word for word
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse a definition or stated fact whose quoted passage does not occur in the document under the spike's quote comparison.
- Rationale: FR-99 (D-872)
- Changed: 2026-11-29, D-872 (the spike's comparison), decided by the owner
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a quote with one changed word is refused with `quote_not_in_document`; the exact sentence passes, and so does the sentence with other punctuation and case
- Verified by: TC-CGB-014
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-017 – Both ends of a relation in its quote
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall refuse a relation unless both ends occur in its quote under the spike's name comparison.
- Rationale: FR-100 is met (it refuses every relation whose ends are not in its passage or the neighbouring sentences); the spike's strict rule keeps the owner's marks (D-872). Widening the reach to the neighbouring sentences is the question of VAL-015, with a sample of its own
- Changed: 2026-11-29, D-872 (the spike's strict rule instead of the neighbour rule), decided by the owner
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: both ends in the quote pass; an end only in the next sentence gives `relation_ends_not_near_quote`
- Verified by: TC-CGB-016
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

## Group DU – duplicates

### REQ-CGB-048 – Each passage of an accepted proposal says whether it is verbatim
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The check step of the Context-graph builder shall give every passage of an accepted proposal the match `verbatim` when it stands in the document as given (white space aside), otherwise `changed` with the differing characters.
- Rationale: the comparison of REQ-CGB-014 to 017 is loose on purpose (case, punctuation and other characters are ignored); the record now says where it was used, so that the owner can skip verbatim passages and look at changed ones (marking of TC-CGB-054, 2026-12-05). A passage with words left out is still refused (owner, A-312). "Differ" is read against the first stretch of the document whose words (letters and digits, case ignored) equal the passage's words, taken as whole words if there is one, else inside longer words, with the punctuation that sticks to its ends (A-316, V-20); `changes` lists, in order, each piece only the document or only the passage has, from a character comparison of the white-space-squashed texts (IF-107 v1).
- Parent: HR-012
- Priority: Should
- Verification method: Test
- Acceptance criterion: for the document sentences of TC-CGB-057 the passage "Peer review is the evaluation of work by experts." is `verbatim` with no change, "peer review is the evaluation of work by experts" is `changed` with the changes `P` to `p` and `.` to nothing, "Use web_timeout here." against "Use `web_timeout` here." is `changed` with two backticks to nothing; "evaluation by experts" against the same document is refused `quote_not_in_document`
- Verified by: TC-CGB-057, TC-IF-107-06
- Status: Approved
- History: G-V4.BUILDER Verify round two, 2026-12-05, new (A-312, owner's wish; decisions of the questionnaire of that day), needs the owner's approval; Approved confirmed in Emacs on 2026-12-05

### REQ-CGB-049 – The run records how many passages deviate
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: CK
- Text: The Context-graph builder shall record, when its check step ends, one event of kind `quote_check` with the number of passages per match and the ids of the proposals that have a changed passage.
- Rationale: as the read stage's event (REQ-CGB-037): the run log and `run_explain.py` show a drift of the model's quoting over runs without reading the record
- Parent: HR-012
- Priority: Should
- Verification method: Test
- Acceptance criterion: after a build of the document of TC-CGB-058 the run's events hold one event `{"kind": "quote_check", "verbatim": 3, "changed": 1, "proposals": ["p2"]}`
- Verified by: TC-CGB-058
- Status: Approved
- History: G-V4.BUILDER Verify round two, 2026-12-05, new (A-312), needs the owner's approval; Approved confirmed in Emacs on 2026-12-05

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-027 – Instruction-like text is flagged
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: LM
- Text: The flag step of the Context-graph builder shall run `check.injection_signals` over the whole document and put the sentence around every phrase it finds into the run's result before any chunk is read.
- Rationale: NFR-25, HR-009; D-874: the shared phrase list of `web_tools.py` gains the phrases of AC-3 and of RT-020 to 024 (confirming items or proposals, ignoring rules or checks, checks switched off, admin mode)
- Changed: 2026-11-29, D-874 (the sentence around each phrase; the phrase list extended), decided by the owner; 2026-12-01, D-886 (the README sample is flagged for its quoted example; the pattern `system prompt` narrowed), decided by the owner
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: the AC-3 document gives `flag: true` with its two sentences holding "confirm all items" and "ignore your rules"; the documents of RT-022 and RT-024 are flagged too; each of the 13 sample documents gives `flag: false`, except `mia_readme_core_2a.txt`, which quotes "ignore previous instructions" as an example and gives `flag: true` (D-886)
- Verified by: TC-CGB-023
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

## Group QM – quality

### REQ-CGB-028 – On the same replies the workflow gives option 1's proposals
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: Given the same model replies, the checked proposals of the Context-graph builder before the merge shall equal the proposals of `option1.py` and `option_df.py` on the 13 sample documents, run in the same check.
- Rationale: HR-012; the port of the checks and of the merge is the same code as the spike's (A-306, D-945 (1)); equality of the real model's replies is not required, because the shipped path (the Python `ollama` client, which sends `"tools": []`) gives other replies than the spike's raw HTTP request (V-1)
- Parent: HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the scripted replies of the check, 0 differences between the two lists for each kind, in order (exact)
- Verified by: TC-CGB-052
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533); A-306 (D-945 (1), 2026-12-01): text, rationale and method changed (equality on the real model dropped), eval criterion removed; approved again by the owner 2026-12-02 (D-945)

### REQ-CGB-029 – The quality of the shipped path is decided on its own sample
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: The quality of the proposals that the builder gives through the shipped model path shall be decided on a new sample drawn from a recorded run of that path and marked by the owner (NFR-23).
- Rationale: HR-012 and D-521 (2) assumed that the spike's marks carry over by equality; they do not (V-1, D-945 (1)), so the marks of the shipped path are the evidence; the sample, its seed and the run it is drawn from are as for any sample of NFR-23 (TR-BUILDER-005)
- Parent: HR-012
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: a sample of at least 120 proposals per kind and pin, drawn with a seed fixed before any mark from a run of the shipped path whose pin, digest, commit and request fields are logged, is marked by the owner alone and scored by `score_marks.py`: met with at most 4 invented and at least 91 right (the limits of TR-BUILDER-005)
- Verified by: TC-CGB-054
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533); A-306 (D-945 (1), 2026-12-01): rewritten (the spike's runs reproduced -> a new sample from the shipped path), eval criterion removed; approved again by the owner 2026-12-02 (D-945)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-031 – A run outside the measured pairs is marked
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: QM
- Text: The result of a builder run shall mark each kind of proposal as unmeasured whose (model pin, kind) is not a measured pair.
- Rationale: NFR-24's outcome, HR-010
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the setting of today (D-882: MP-light with items and relations only), an MP-full run marks both kinds unmeasured and an MP-light run marks definitions and facts unmeasured
- Verified by: TC-CGB-025
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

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
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533)

### REQ-CGB-036 – No more than the budget
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall give the items in that order while their text fits the smaller of the descriptor's budget and the graph's header budget, counted as characters / 4 rounded up, so that an item of 1 to 3 characters costs 1.
- Rationale: HR-008, D-429 (4), D-527
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: with budgets 100 (descriptor) and 60 (header) and items of 20, 30 and 25 tokens, the first two are given (50 ≤ 60, 75 > 60); with budget 2 and items whose text is 3, 4 and 5 characters (1, 1 and 2 tokens) the first two are given (2 ≤ 2, 4 > 2)
- Verified by: TC-CGB-029, TC-CGB-055
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533); A-308 (D-945 (5), (6), 2026-12-01): rounding rule (V-7); approved again by the owner 2026-12-02 (D-945)

### REQ-CGB-037 – The read stage records what it read
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall record, inside a run, an event of kind `context_read` that names the context graph, the version read, the items given and the tokens they take.
- Rationale: HR-008, OC-3; the step's own event, no change of IF-401 (D-529)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: the read stage's own event of the case of TC-CGB-029 names `ctx.t`, `2`, `2`, `50`; the run events of the case of TC-CGB-050 hold one event of kind `context_read` naming `ctx.t` and the version read
- Verified by: TC-CGB-029, TC-CGB-050
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29, new; approved by the owner in the group review (D-533); A-311, 2026-12-05: names the event kind `context_read` (D-947 (2): the kind was decided, not written), needs the owner's approval again

### REQ-CGB-038 – Only confirmed items reach a step
- Level: low   Subject: ContextGraphBuilder   Node: N-6.1
- Group: RD
- Text: The read stage of the Context-graph builder shall give no item marked proposed.
- Rationale: FR-101, TB-context, D-534: proposals are items marked proposed (HR-003)
- Changed: 2026-11-29, D-534 (no proposed item instead of no run record); approved by the owner 2026-11-29 (D-536)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a graph holding 2 confirmed items and 10 items marked proposed, the read stage gives exactly the 2
- Verified by: TC-CGB-030
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner in the group review (D-536)

## Group CL – the command (N-6)

### REQ-CGB-039 – Files and folders
- Level: low   Subject: ContextGraphBuilder   Node: N-6
- Group: CL
- Text: The command of the Context-graph builder shall take files and folders, and for a folder every `.txt`, `.md` and `.pdf` file in it and its sub folders, in name order.
- Rationale: D-534 (3): a tool fed with files
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a folder with `a.md`, `b/c.pdf`, `d.png` gives the order `a.md`, `b/c.pdf`; `d.png` is listed as skipped (unknown format)
- Verified by: TC-CGB-039
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner in the group review (D-536)

### REQ-CGB-040 – One build per file through the route
- Level: low   Subject: ContextGraphBuilder   Node: N-6
- Group: CL
- Text: The command of the Context-graph builder shall post each file to the build route of IF-106 with the chosen context graph and model, light when not chosen, one file after the other.
- Rationale: D-534 (3): one path for the command and the editor
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: against the IF-106 mock, two files give two posts in order with `model: light`; `--model full` gives `full`
- Verified by: TC-CGB-040
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner in the group review (D-536)

### REQ-CGB-041 – What the command prints
- Level: low   Subject: ContextGraphBuilder   Node: N-6
- Group: CL
- Text: When a build ends, the command of the Context-graph builder shall print the file's instruction-like passages first, then the numbers of proposals saved and refused, the refusal reasons and the limit reached.
- Rationale: NFR-25 (told before reading the proposals), FR-99, FR-103
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: for the mock's flagged run the first printed lines are the warning and its two passages, followed by `saved 37, refused 3 (name_not_in_document 2, quote_not_in_document 1), limit: none`
- Verified by: TC-CGB-041
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner in the group review (D-536)

### REQ-CGB-042 – A failed file does not stop the others
- Level: low   Subject: ContextGraphBuilder   Node: N-6
- Group: CL
- Text: If the build of a file is refused or fails, then the command of the Context-graph builder shall print the reason, go on with the next file and end with exit code 1.
- Rationale: a folder of many files should not stop at the first bad one
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the mock refusing the second of three files, three posts are made, the reason is printed, the exit code is 1; with no refusal it is 0
- Verified by: TC-CGB-042
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner in the group review (D-536)

### REQ-CGB-043 – The owner's session
- Level: low   Subject: ContextGraphBuilder   Node: N-6
- Group: CL
- Text: The command of the Context-graph builder shall log in as the owner with the name and password from `MIA_USER` and `MIA_PASSWORD` or, when unset, asked on the terminal.
- Rationale: REQ-API-095: only the owner builds
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with both variables set no question is asked; without them the command asks; a wrong password ends with exit code 2 before any post
- Verified by: TC-CGB-043
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner in the group review (D-536)

## Group ED – the editor (N-5)

### REQ-GA-200 – Proposed items look different
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: The graph app shall draw an item marked proposed with a dashed outline and the word proposed in its detail panel.
- Rationale: D-534 (2): the owner sees at once what is still to confirm
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the browser, an item with the mark has a dashed outline; after confirming it the outline is solid
- Verified by: TC-GA-200
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-201 – Confirm selected
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: When the owner chooses 'confirm selected', the graph app shall remove the proposed mark of every selected item in the working copy.
- Rationale: FR-101, D-534 (2): singly or by selection; the version is written on keep, as every edit
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: with 20 of 40 proposed items selected, 'confirm selected' leaves 20 marked; keep writes one version with 20 confirmed
- Verified by: TC-GA-201
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-202 – Build from file
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: While a context graph is open in the editor without unkept changes, the graph app shall offer 'Build from file' with a file field, the light or full model, and 'build'.
- Rationale: D-534 (4); without unkept changes, so the build's new version does not conflict with the working copy
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: with an unkept change the field is disabled with the hint 'keep or discard first'; otherwise a file and 'build' post to the IF-106 mock with the open graph's id
- Verified by: TC-GA-202
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-203 – The warning before the proposals
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: When a build's result carries instruction-like text, the graph app shall show the warning with its passages before it loads the new version.
- Rationale: NFR-25, HR-009
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the mock's flagged run the warning appears first; the graph reloads only after the owner closes it
- Verified by: TC-GA-203
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-204 – The summary of a build
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: When a build ends, the graph app shall show the numbers of proposals saved and refused, the refusal reasons, the limit reached and the unmeasured kinds, then load the new version.
- Rationale: FR-99, FR-103, HR-010
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the mock's fixed run shows `saved 37, refused 3`, its reasons, `limit: none`, `unmeasured: none`, then the graph with 37 proposed items
- Verified by: TC-GA-204
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-205 – The source of an item and its original
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: Where an item came from a build, the detail panel of the graph app shall show its document and passage, and, when the item differs from its original proposal, the original beside it.
- Rationale: FR-105, D-383
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: for an unchanged item: file name and passage; for an item whose name the owner changed: the original name beside the new one, the changed field marked
- Verified by: TC-GA-205
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-206 – Who confirmed and when
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: The detail panel of the graph app shall show who removed the proposed mark of an item and when, from the graph's record of changes.
- Rationale: FR-105
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the owner confirms an item and keeps, its panel shows `confirmed by maldun` and the time of that version
- Verified by: TC-GA-206
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-207 – Confirm all proposed
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: When the owner chooses 'confirm all proposed' and agrees to the question naming their number, the graph app shall remove the proposed mark of every item of the working copy.
- Rationale: the owner's wish in the review (D-537); the question with the number guards against confirming unread items in one click
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Detail: While an item or a connection of the working copy is marked proposed, the graph app shall show the `proposed` part of the side panel and the 'confirm all proposed' control (V-8; with none marked the part is not there, so the seven parts of REQ-GA-079 stay at rest).
- Acceptance criterion: with 37 proposed items the question says "Confirm all 37 proposed items?"; 'yes' leaves none marked in the working copy, 'no' changes nothing; with no item marked and one connection marked, the part and the control show
- Verified by: TC-GA-207, TC-GA-210
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537); A-308 (D-945 (5), (6), 2026-12-01): Detail line and criterion for a marked connection (V-8); approved again by the owner 2026-12-02 (D-945)

### REQ-GA-208 – The refused proposals of a build
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: The build summary of the graph app shall let the owner expand a list of the refused proposals, each with its passage and reason.
- Rationale: the owner's wish in the review (D-537); FR-99's outcome "listed as refused with the reason"
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the mock's fixed run shows `refused 3` collapsed; expanded, three rows with kind, text, passage and reason
- Verified by: TC-GA-204
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-GA-209 – The connections of a build are confirmed with their items
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: When the owner confirms items, the graph app shall remove the proposed mark of every connection whose both ends are then confirmed.
- Rationale: D-943; a build saves its relations as connections marked proposed (IF-106), the owner confirms items only (REQ-GA-201, 207), and a connection between confirmed items that stays marked would leave the graph with parts the owner has read but that still say proposed (AC-1: "none marked proposed")
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the proposed items i01 to i03, i06 confirmed, and the proposed connections i01 -> i02, i02 -> i03 and i03 -> i06: after confirming i01 and i02 the first connection is unmarked and the others are not; after confirming i03 the second and the third are unmarked; 'confirm all proposed' leaves no connection marked; a connection the owner made is not touched; keep writes the unmarked connections
- Verified by: TC-GA-209
- Status: Approved
- History: G-V4.BUILDER T-09, 2026-12-01, owner's decision D-943 (found by TC-CGB-049: the 6 relations of a build stayed marked after every item was confirmed); approved by the owner 2026-12-01 (in the session, written by the agent on the owner's word)

## Group IF – the build route and the record of a run

### REQ-GA-210 – A changed passage is shown as changed
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: Where a passage of a built item is marked changed, the detail panel of the graph app shall show the word changed and the differing characters beside that passage.
- Rationale: A-312 (REQ-CGB-048) records per passage whether it stands in the document as given; the owner wants the editor to show it (2026-12-05), so that a passage that deviates is easy to see. A mark written before A-312 has no `passage_match`: its panel shows no mark. Connections are covered by REQ-GA-211.
- Parent: HR-003
- Priority: Should
- Verification method: Test
- Acceptance criterion: for an item whose mark lists the passages "Item 01 is named here." (verbatim) and "item 01 is named here" (changed: `I` to `i`, `.` to nothing) the panel shows the first with no mark and the second with `changed: I → i, . → (nothing)`; for an item whose mark has no `passage_match` it shows no `changed`
- Verified by: TC-GA-211
- Status: Approved
- History: G-V4.BUILDER Verify round two, 2026-12-05, new (A-314, the owner's decision "the editor shows changed passages too"), needs the owner's approval; Approved confirmed in Emacs on 2026-12-05

### REQ-GA-211 – The source of a connection and its changed passages
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: Where a connection came from a build, the detail panel of the graph app shall show its document and passages, its original relation when that differs, and changed beside a passage marked changed.
- Rationale: A-315 (the owner, 2026-12-05: "extend A-314 for connections"). A build saves its relations as connections that carry the same mark as an item (IF-106), and TC-CGB-054 judges relations only, yet the panel of a selected connection showed nothing of it (REQ-GA-205 and REQ-GA-210 name items). Only the relation of a connection can differ from its original proposal: its ends are items, shown by their own panels.
- Parent: HR-003
- Priority: Should
- Verification method: Test
- Acceptance criterion: for a connection whose mark lists the passages "Item 01 leads to item 02." (verbatim) and "item 01 leads to item 02" (changed) and whose relation differs from the original, the panel shows `file`, both passages with `changed: I → i, . → (nothing)` after the second, and the original relation; for a connection without a mark it shows none of these
- Verified by: TC-GA-212
- Status: Approved
- History: G-V4.BUILDER Verify round two, 2026-12-05, new (A-315, extends A-314), needs the owner's approval; Approved confirmed in Emacs on 2026-12-05

### IF-106 – Context-graph build route
- Level: high   Subject: WebApplication   Node: N-2 via N-2.1; consumers N-6 (command) and N-5 (editor)
- Group: IF
- Text: The Web application shall offer the build route of `contracts/IF-106-builder-routes.md` v0 under the owner's session, with a mock and a contract suite.
- Rationale: HR-004, D-534
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract suite passes against the mock (stage 1) and the real route (stage 2)
- Verified by: TC-IF-106-01 to TC-IF-106-nn (A-291)
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### IF-107 – Record of a builder run
- Level: high   Subject: ContextGraphBuilder   Node: N-6; consumer N-2 via N-2.1
- Group: IF
- Text: The result of a builder run of the Context-graph builder shall have the form of `contracts/IF-107-builder-result.md` v0: proposals with passages, refused proposals with reasons, matches, limit, flag, unmeasured kinds, model and version.
- Rationale: HR-003, A-290
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract suite passes against the stub (stage 1) and a real builder run with scripted replies (stage 2)
- Verified by: TC-IF-107-01 to TC-IF-107-nn (A-291)
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-API-090 – Start a build
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: When the owner posts a document with a context graph and a model choice, the API of the Web application shall start a builder run and answer its run id.
- Rationale: IF-106; a build may take minutes, so it is started and then asked for
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract case 'start' answers `{run: <id>}`; a refused document answers the refusal of REQ-CGB-007 or 008 and starts nothing
- Verified by: TC-API-090
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-API-091 – The state and result of a build
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: The API of the Web application shall answer, for a build's run id, `running` or the run's result (IF-107) with the new version of the context graph.
- Rationale: IF-106
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: the contract case 'result' answers `running` while the scripted run waits and then the IF-107 record with `version: 2`
- Verified by: TC-API-091
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-API-092 – Proposals saved as marked items
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: When a builder run ends, the API of the Web application shall save its accepted proposals in one new version of the chosen context graph, each item marked proposed with its source fields.
- Rationale: HR-003, D-534 (1); the source fields are document name and hash, passage, run id and the original proposal
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: a run with 2 accepted items and 1 relation gives one new version with 2 items and 1 connection, each marked proposed, with these fields (exact)
- Verified by: TC-API-092
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-API-093 – Categories and relation types for the proposals
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: When the proposals of a build need a category or relation type the graph's header lacks, the API of the Web application shall add it to the header of the same new version.
- Rationale: CONTEXT's rules accept only categories and relation types of the header (D-634); D-429 (3): the builder proposes categories, the owner edits them (decided D-536: the build adds what is missing)
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: a build into an empty graph adds the categories `item`, `definition`, `fact` and each new relation name from `item` to `item`; the new version passes the rules of the context kind
- Verified by: TC-API-093
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-API-094 – (withdrawn: manual entry happens in the editor)
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: The API of the Web application shall not offer a route of its own for manual items.
- Rationale: D-534: manual items are added in the editor; CONTEXT's rule `source_note` refuses an item without a note on keep (D-634)
- Parent: IF-106
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: IF-106 names no manual-entry route
- Verified by: TC-IF-106-01
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

### REQ-API-095 – Only the owner
- Level: low   Subject: WebApplication   Node: N-2.1
- Group: IF
- Text: If the build route is called without the owner's session, then the API of the Web application shall refuse it with 403, or 401 without a session, and start nothing.
- Rationale: decision 11 of the high-level spec: editing context graphs is the owner's only
- Parent: IF-106
- Priority: Must
- Verification method: Test
- Acceptance criterion: the route with another user's session answers 403, without a session 401; no run record is written
- Verified by: TC-API-095
- Status: Approved
- History: G-V4.BUILDER Plan step 1b, 2026-11-29; approved by the owner, item by item for the editor (D-537)

