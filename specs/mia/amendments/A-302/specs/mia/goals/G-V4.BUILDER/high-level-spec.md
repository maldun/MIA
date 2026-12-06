# High-Level Specification: G-V4.BUILDER – Tool to build context graphs

**Status:** Approved by the owner, 2026-11-29 (box ticked; groups 1 to 3, D-526). **Changed 2026-11-29 (D-527):** HR-007 and HR-008 rewritten for a context graph per model step, DEP-10 and a key decision added; HR-007 and HR-008 approved again (D-528). **Changed again 2026-11-29 (D-529):** the link is a data node `descriptor.context` wired into a read stage `code.read_context`; no IF-301 change (DEP-10 dropped); HR-007, HR-008 approved again (D-530). **D-534:** the builder is a file tool, proposals are items marked proposed in the graph, confirmed in the editor; HR-003, HR-004, HR-008, HR-013 approved again (D-536). **D-530:** no runner change: the limits by a time gate in the workflow, the context text by a slot in the template of the model node that wants it; HR-005 back to review
**Top-level spec:** `top-level-spec.md` (FR-98 to FR-105, FR-110, FR-111, NFR-23 to NFR-25; refines FR-41, FR-42)   **Owner:** Stefan Reiterer   **Date:** 2026-11-29
**Basis:** spike C option 1 (`explore-skill-rework/spikes.md`; scripts `spikes/lightrag/option1.py`, `option_df.py`, `checks.py` on `spike/builder-samples` at `3bebc69f`), the n6 sample (113 right, 0 invented of 120), samples A and B (drawn, marks pending), the prior-art survey (`prior-art.md`), RUN's stored-graph run (merged), CONTEXT's approved IF-301 v6 (on `goal/v4.context`, not merged), the decisions D-520 to D-525. No prototype round (TLS: prototype not needed; spike C answered feasibility).

## 1. Big parts and technology
The builder is MIA's own: a **stored workflow** (kind `workflow`) that the pipeline runner runs like any other, built from node types that port spike C's option 1 unchanged, so the owner's marks carry over (D-521 (2), D-525). A builder run reads one document and ends with a list of checked proposals; the proposals stay in the run's record. The owner confirms on the builder's **page** in the web app; only a confirmed item is written into a context graph. Steps of other workflows read only the context graph, within its budget, best matches first.

| Part (node) | Purpose in BUILDER | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-6 Context-graph builder: workflow and node types | the builder's workflow `context.build` (read document, flag instruction-like text, cut into chunks, a `map` over the chunks with one model step each, check every proposal, merge duplicates, collect); node types ported from option 1: the sentence chunker (at most 3000 characters, no overlap), the two model steps (items and relations; definitions and facts) with their prompts and JSON schemas, the checks (name in document ignoring case and spaces, quote word for word, both ends of a relation in the quote or its neighbouring sentences) | library entries (`library/pipelines/context.build/`, `library/nodes/…`), Python 3.12 code nodes; model steps through the model layer to Ollama (IF-103) | new | D-520, D-525 |
| N-6 Context-graph builder: command | `tools/build_context.py <files or folder> --graph <id> [--model full]` posts each file to the build route with the owner's session and prints per file the counts, the refusals, the limit and any instruction-like text | a Python script, standard library only (D-534 (3)) | new | D-534 |
| N-2.1 API and accounts | the build route of **IF-106** (new): runs `context.build` on one document and saves its accepted proposals as items marked proposed in one new version of the chosen context graph; answers the run's result (IF-107) | the server's existing route style; the save path of context graphs (CONTEXT); a mock and a contract suite of IF-106 before code | existing, new route | D-525, D-534 |
| N-2.4.1 Pipeline runner | runs `context.build` from its stored graph (RUN's path); keeps the proposals in the run record | RUN's `GraphRunner` on the loaded graph; the `map` construct as it is; the skill's run budget is set above the builder's seconds limit plus one chunk, so the run's own limit never cuts the builder off | existing, unchanged | D-473, D-520, D-530 |
| N-2.3 Workflow management | the link and the pin as a stage detail: a data node `descriptor.context` (`{graph, version, budget}`) wired into a read stage, like `descriptor.model`; one descriptor wired to several read stages is the workflow's default; the library node type `code.read_context` | library entries and the existing settings wiring; the `value` of a data node is free JSON in IF-301, so IF-301 stays unchanged | existing, new library node | D-522, D-525, D-527, D-529, D-530 |
| N-3.2 Workflows and context graphs | the context graph with its header (categories, relations, budget), the rules of the context kind, the source note on every item | IF-301 v6 (CONTEXT, A-225) | existing (CONTEXT) | D-632 to D-639 |
| N-5 Graph app | shows `context.build` like any workflow (FR-110); in the editor of a context graph: items marked proposed drawn differently, 'confirm selected', 'Build from file' (file, model, build; the warning shown first), the original proposal beside the item | plain JavaScript modules in EDIT's editor (D-631) | existing, changed | D-534 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Option 1's chunker, prompts, schemas and checks ported unchanged as node types | MIA's `code.chunk_text` (overlap, paragraph breaks) and `check.quote_in_source` ('...' skips text); LangExtract | only the same proposals carry the owner's marks over (D-521 (2)); LangExtract matches fuzzily (D-523) | D-525 (1) |
| Instruction-like text is flagged by the existing `check.injection_signals` before the proposals are shown; no delimiters in the prompt now | `code.untrusted_wrap` (spotlighting) now | wrapping changes the prompt and so the proposals; the owner's confirmation is the defense (D-523); spotlighting later as its own prompt version with its own sample (TD-150) | D-525 (2) |
| A build writes its proposals into a new version of the chosen context graph, each item marked proposed with its source (document name and hash, passage, run, the original proposal); the read stage never gives a proposed item; the owner confirms in the editor | proposals only in the run's record with a page of their own (D-525 (3)); a separate proposals graph; a draft version confirmed as a whole | the owner edits generated graphs in the one editor (D-534); per item confirmation stays (FR-101); the mark keeps proposals from steps (TB-context) | D-534 |
| "Best match" for FR-104 is word overlap computed in code | embeddings through the model server | deterministic and exactly testable; no new model, pin or VRAM | D-525 (4) |
| The limits are kept inside the workflow: a time gate before each chunk (a `branch` in the `map` body) and a cut of the list at the proposal limit | a `map` that stops and keeps its results (a runner change) | no change of shared runner code; the seconds limit stops further chunks, the proposal limit keeps the first proposals (work on the chunk under way still finishes) | D-530 |
| Text reaches a model step's prompt only through a slot of its own template (`{{context.text}}` of the read stage's output, A-302; later `{{step_skill}}`) | a generic rule in `model_step` for reserved input names | no change of the shared model operation; no model node reads context today, so nothing is rebuilt | D-530 |
| The build route is a new interface IF-106, used by the command and the editor alike | IF-104 v4; a command that runs in-process | IF-104 stays frozen; one path to run and save (D-534 (3)) | D-525 (5), D-534 |
| The pin is `context_graph_version` in the workflow header | the skill file | versioned with the workflow, shown in the viewer, set when the workflow becomes tested or trusted | D-525 (7) |
| A context graph is linked per model step as a stage detail: a data node `descriptor.context` wired into an explicit read stage `code.read_context`, whose text output feeds the model step; a step without a read stage reads nothing; code steps read nothing | a field on the model step (IF-301 v7); the model operation reads the descriptor itself; one graph per workflow | different steps need different knowledge; uses the existing descriptor wiring (no IF-301 or IF-401 change); the reading is a visible, testable step that records graph and version in its own event; the model step stays generic | D-527, D-529 |
| Documents: plain text, Markdown and PDF; PDF text extracted by pypdf before the workflow | text only | the owner's choice (D-525 (8)); the checks run on the extracted text, so FR-99 stays exact | D-525 (8) |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | node types, routes, reading | as CORE | HR-001 to HR-011 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | model | MP-light `gemma4:12b-it-qat`, digest `sha256:38044be4…` (`eval-spec.md`), `num_ctx` 8192, temperature 0, thinking off | as pinned in `eval-spec.md` | the default model of a builder run (NFR-24) | a different digest: the equivalence of HR-012 and the marks no longer count | HR-001, HR-012 | exact; a new digest is an amendment with a new equivalence run | HR-012 |
| DEP-3 | model | MP-full `gemma4:26b`, digest `sha256:001e5daf…` | as pinned in `eval-spec.md` | the owner's choice per run (NFR-24); sample B | as DEP-2; it does not fit the 16 GB card alone (runs part on the CPU, about 170 s per document in the sample run) | HR-010, HR-012 | exact | HR-012 (sample B) |
| DEP-4 | service | Ollama, as in `eval-spec.md` (podman container `ollama`) | as pinned | the model steps | the builder stops with a message (FR-103 style) | HR-001 | as `eval-spec.md` | IF-103 contract suite |
| DEP-5 | library | pypdf | `pypdf==7.2.0` (BSD-3-Clause, pure Python, no required dependencies on 3.12; **new in `requirements.txt`**, owner D-525 (8)) | the text of a PDF document | a PDF yields no or broken text: the builder refuses the document with a message | HR-006 | exact | a contract test on a few fixed PDFs (text, ligatures, hyphenated line ends) |
| DEP-6 | interface | IF-301 v6 (CONTEXT, A-225) | CONTEXT's approved draft on `goal/v4.context` | the header (categories, relations, budget), the source note, the rules of the context kind | BUILDER's Implement waits for CONTEXT's merge | HR-003, HR-007, HR-008 | follows CONTEXT | the IF-301 v1 to v6 suites |
| DEP-7 | interface | the run of a stored graph (RUN: HR-004, IF-301 v5 `load`) | `goal/v4` (merged `1392e5ff`) | the builder is a stored workflow | – | HR-001 | follows `goal/v4` | RUN's suites |
| DEP-8 | data | the spike scripts `option1.py`, `option_df.py`, `checks.py` and their runs (`option1-run`, `option1-run-n6`, `nfr23-run`) | `spike/builder-samples` at `3bebc69f` | the oracle of the equivalence (HR-012) | – | HR-002, HR-012 | frozen at that commit | HR-012 |
| DEP-9 | data | the owner's marks: spike C option 1 (72), the n6 sample (120), samples A (120) and B (128) | as in the repository | the evidence of NFR-23 | – | HR-012 | the owner's only | – |

No other new dependency.

## 3. High-level requirements
Hard bounds: **none** (D-525 (6)). The limits of FR-103 are settings with provisional defaults (HR-005); the context of 8192 tokens per model call is a constraint of the pin (DEP-2), held by the chunk size of 3000 characters.

### HR-001 – The builder is a stored workflow
- Kind: technology
- Parent: FR-110
- Text: The Context-graph builder shall be a stored workflow `context.build` of the kind `workflow`, run by the Pipeline runner from its stored graph and recorded like every other run, with the workflow's version and the model.
- Rationale: D-520; FR-110's outcome: viewed, checked and changed like any workflow; every run recorded.
- Depends on: DEP-1, DEP-2, DEP-4, DEP-7
- Status: Approved

### HR-002 – Option 1's steps, unchanged
- Kind: rule
- Parent: FR-98, FR-99, FR-100
- Text: The node types of `context.build` shall chunk, prompt, parse and check exactly as `option1.py` and `option_df.py` of DEP-8 do: chunks at sentence borders of at most 3000 characters, one model call per chunk with the same prompt and schema, the same checks.
- Rationale: D-521 (2), D-525 (1): only the same proposals carry the owner's marks over; HR-012 checks it.
- Depends on: DEP-8
- Status: Approved

### HR-003 – Proposals are items marked proposed
- Kind: rule
- Parent: FR-101, FR-105
- Text: A build shall save its accepted proposals in one new version of the chosen context graph, each item marked proposed with its source: document name and hash, passage, run, and the original proposal.
- Rationale: D-525 (3); steps read only the context graph, so no proposal can reach a step (TB-context); FR-105's side-by-side view needs the original.
- Depends on: DEP-6
- Changed: 2026-11-29, D-534 (proposals in the graph, marked); approved by the owner 2026-11-29 (D-536)
- Status: Approved

### HR-004 – The build route is IF-106
- Kind: technology
- Parent: FR-101, FR-102
- Text: The command and the editor shall start a build through one route, a new interface IF-106 (one document, the chosen context graph and model in; the run's result out), with a mock and a contract suite before code.
- Rationale: D-525 (5); IF-104 stays frozen.
- Depends on: DEP-1
- Changed: 2026-11-29, D-534 (one build route); approved by the owner 2026-11-29 (D-536)
- Status: Approved

### HR-005 – The limits are settings
- Kind: rule
- Parent: FR-103
- Text: The builder shall read its limits from settings, by default at most 300 proposals and 600 seconds per document, start no further chunk once the seconds limit has passed, keep at most the proposal limit, and name the limit reached.
- Rationale: FR-103; the defaults are about four times the largest spike document (about 70 accepted proposals, about 110 s on MP-light, 170 s on MP-full). Kept inside the workflow by a time gate and a cut (D-530): the chunk under way finishes, so a run may pass the seconds limit by one chunk.
- Provisional: VAL-014 – whether 300 proposals and 600 s suit the owner's documents
- Changed: 2026-11-29, D-530 (a time gate and a cut in the workflow, no runner change); back to review
- Depends on: DEP-1
- Status: Draft

### HR-006 – Document formats
- Kind: rule
- Parent: FR-98
- Text: The builder shall accept plain text, Markdown and PDF documents, take a PDF's text with pypdf before the workflow runs, check every proposal against that text, and refuse any other format with a message.
- Rationale: D-525 (8); the checks of FR-99 run on the text the builder read, so they stay exact. A PDF run counts as measured by the text samples (D-526): the model reads the same kind of text.
- Depends on: DEP-5
- Status: Approved

### HR-007 – The link and the pin
- Kind: rule
- Parent: FR-41, FR-104
- Text: A read stage `code.read_context` shall read the context graph named in the data node `descriptor.context` wired into it, at the version that node names, or else at the newest version.
- Rationale: D-522 (1), D-527, D-529: a context graph is a stage detail like the model; one descriptor wired to several read stages is the workflow's default; the version is set when the workflow becomes tested or trusted (the pin).
- Changed: 2026-11-29, D-529 (a descriptor and a read stage instead of fields on the model step); approved by the owner 2026-11-29 (D-530). 2026-12-01, A-302 (D-941): "the newest version" as REQ-CGB-034 says; only confirmed items are given at any version (REQ-CGB-038)
- Depends on: DEP-6
- Status: Approved

### HR-008 – Reading within the budget, best word overlap first
- Kind: rule
- Parent: FR-104
- Text: The read stage shall give the model step after it the confirmed items, never one marked proposed, ordered by word overlap with the step's question, as many as fit its descriptor's budget, at most the header's, and record graph and version.
- Rationale: D-525 (4), D-527, D-529; D-429 (4) keeps one budget per context graph in its header as the cap; the record answers OC-3 without a change of IF-401.
- Depends on: DEP-6
- Changed: 2026-11-29, D-534 (never a proposed item); approved by the owner 2026-11-29 (D-536)
- Status: Approved

### HR-009 – Instruction-like text is flagged first
- Kind: rule
- Parent: NFR-25
- Text: The builder shall run `check.injection_signals` over the whole document before the proposals are shown and, where it finds something, shall show the owner a warning with the passages first.
- Rationale: D-525 (2); the defense is the owner's confirmation (D-523); spotlighting is deferred (TD-150).
- Depends on: DEP-1
- Status: Approved

### HR-010 – Local models only; the full model is marked unmeasured
- Kind: rule
- Parent: NFR-24
- Text: A builder run shall reach only the local model server, with MP-light by default and MP-full when the owner chooses it for the run; a run with a model whose sample has not met NFR-23 shall be marked unmeasured.
- Rationale: NFR-24, D-384; sample B decides MP-full for items and relations, sample A MP-light for definitions and facts (D-382).
- Depends on: DEP-2, DEP-3, DEP-4
- Status: Approved

### HR-011 – Duplicates are one item
- Kind: rule
- Parent: FR-111
- Text: The builder shall show proposals with the same name, ignoring case and extra spaces, as one proposal with all their passages, and mark a proposal that matches an item of the chosen context graph.
- Rationale: FR-111 (D-523); merging is the owner's decision. A merge step after the checks does not change option 1's proposals, so HR-012 compares before it.
- Depends on: DEP-1
- Status: Approved

### HR-012 – Measure: the workflow gives option 1's proposals (OC-2)
- Kind: measure
- Parent: NFR-23
- Text: On the documents of the marked samples, `context.build` shall give the same accepted and refused proposals as `option1.py` and `option_df.py` run in the same check with the same model and settings.
- Method: both paths on the 13 spike documents (`docs/`, `docs-n6/`), MP-light for items and relations and for definitions and facts, MP-full for items and relations; one check runs the spike script and then the workflow on the same server and compares the proposals before the duplicate step (HR-011); the spike script's run is also compared with the runs the marks were drawn from.
- Metric: 0 differences between the two paths (then the marks carry over: the n6 sample, sample A, sample B, each decided by NFR-23: at least 91 right and at most 4 invented of at least 120); if the spike script no longer reproduces its marked run, or the paths differ, a new sample of at least 120 per kind is marked by the owner.
- Rationale: D-521 (2): the marks carry over by equivalence, not by a new marking.
- Reference: the owner's host, Ollama as pinned, DEP-2 and DEP-3 with their digests, temperature 0, thinking off.
- Detail in: `eval-spec.md` and the test requirements of this subgoal.
- Status: Approved

### HR-013 – Measure: AC-1, AC-3 and AC-4 end to end (OC-1, OC-4, OC-5)
- Kind: measure
- Parent: FR-98, FR-101, FR-102, FR-103, FR-105, FR-110, FR-111, NFR-25
- Text: AC-1, AC-3 and AC-4 of the top-level spec shall pass as a build from the command and from the editor, then a walk through the editor, against the backend with scripted model replies.
- Method: a fixed document with planted names, a refused proposal, a duplicate, an instruction-like sentence and a PDF variant; the model server replaced by scripted replies; the command run on a folder; the owner's actions in the editor scripted in the browser; plus a limit case (a slow and a large scripted reply).
- Metric: every outcome of AC-1, AC-3, AC-4 holds (counts exact: proposals, refusals, the 27 confirmed items, nothing confirmed by the document, the warning shown first, the limit named).
- Rationale: the deterministic part of the outcomes; the model part is HR-012.
- Reference: the owner's host, Firefox through Playwright as in VIEW.
- Detail in: the test requirements of this subgoal.
- Changed: 2026-11-29, D-534 (the command and the editor instead of a page); approved by the owner 2026-11-29 (D-536)
- Status: Approved

### HR-014 – Measure: a step reads the confirmed part (OC-3)
- Kind: measure
- Parent: FR-104, FR-41
- Text: A workflow that names a confirmed context graph shall, in one run, give its step exactly the confirmed items in the order and number HR-008 gives, and the run record shall name the graph and version.
- Method: a fixed context graph with confirmed items, proposals of a run and a budget; a pinned and an unpinned workflow; scripted model replies record the step input.
- Metric: the step input equals the hand-computed list for both workflows; no proposal in it; the record names graph ID and version.
- Rationale: OC-3 with the pin (D-522).
- Reference: Python 3.12, fake storage as in RUN.
- Detail in: the test requirements of this subgoal.
- Status: Approved

### HR-015 – Measure: documents never leave the host (NFR-24)
- Kind: measure
- Parent: NFR-24
- Text: During a builder run no connection shall leave the host except to the local model server.
- Method: a builder run in a container whose network reaches only the model server (as the smoke checks in the stack), with a document holding a unique marker; the run log and the server's outbound log inspected.
- Metric: 0 outbound connections; the marker appears only in requests to the model server.
- Rationale: NFR-24's outcome.
- Reference: the owner's host, podman, the stack network.
- Detail in: the test requirements of this subgoal.
- Status: Approved

## 4. Split proposal
### Nodes (decomposition)
**N-6** is a node of `decomposition.yaml` (A-290, D-531). After D-534 its page is gone: the GUI part moves into the editor (N-5) and the command stays in N-6, N-6 keeps its two children (D-536): **N-6.1 workflow and node types** and **N-6.2 command** (renamed from page by amendment A-291); N-5 becomes a consumer of IF-106 for 'Build from file'. Interfaces: **IF-106** build route (N-2 provides; N-6's command and N-5's editor consume), **IF-107** record of a builder run (N-6 provides, N-2 consumes), IF-102 (storage), the run of a stored graph (RUN). Each with a mock and a contract suite before code.

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| BUILDER (this) | the owner builds a context graph from documents and by hand, confirms what steps may read | FR-41, FR-42 (FR-98 to FR-105, FR-110, FR-111, NFR-23 to NFR-25) | kept together (D-522 (2)) | HR-012 to HR-015 |

## 5. Integration with the existing system
- New: `library/pipelines/context.build/`, node types for the chunker, the two model steps and the checks (from DEP-8), the duplicate step, the PDF reader; the read stage `code.read_context`; the command `tools/build_context.py`; IF-106 and IF-107 with mocks and contract suites; `pypdf==7.2.0` in `requirements.txt`.
- Changed: the server (the IF-106 build route), the editor of the graph app (proposed items, 'confirm selected', 'Build from file', the original beside the item; D-534). Not changed: the runner and the model operation (D-529, D-530).
- Reused: `check.injection_signals`, the `map` construct, the run record, the context graph's save path (CONTEXT).
- Order: BUILDER's Implement starts after CONTEXT's merge into `goal/v4` (DEP-6).

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| The spike script may not reproduce its marked run today (Ollama or digest changed since 2026-11-23) | the marks carry over for neither path | HR-012 compares both; if it fails, a new sample (owner's time) |
| PDF text (ligatures, hyphenated line ends, columns) differs from what a reader sees | more refusals by FR-99; passages look broken | refusals are listed with the reason; **decided (D-526):** a PDF run counts as measured by the text samples; extraction artefacts show up as refusals with their reason |
| MP-full does not fit the card alone | slow runs (about 170 s per document) | the limit of HR-005 stops it; the owner chooses it per run |
| `check.injection_signals` was written for web text | misses or over-flags | a second signal only (D-523); red-team cases in Plan step 4 |
| CONTEXT is not merged | Implement waits | DEP-6 |

## Approval
Reviewed by group with the owner (review log: `../../review-log.md`). The approval of the whole document is the owner's: tick the box; the agent then sets the status to Approved and never before.

- [X] Approved by maldun (owner). Date: 2026-11-29
