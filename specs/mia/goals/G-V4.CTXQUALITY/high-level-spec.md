# High-Level Specification: G-V4.CTXQUALITY – Better context graphs, measured by the review they feed

Sign with: M-x requirement-approve-drafts (items), M-x requirement-sign (document status)

**Status:** Approved
**Top-level spec:** specs/mia/goals/G-V4.CTXQUALITY/top-level-spec.md   **Owner:** Stefan Reiterer   **Date:** 2026-12-20
**Inputs:** `goal.md` (agreed 2026-12-19), `spikes.md` (ASM-CTQ-001 to 004), decisions D-1007 to D-1013 (2026-12-20, section 7).

## 1. Big parts and technology
The goal changes two existing parts and adds two. The **context-graph builder** (N-6) gets stages 1 to 4: a structure-aware reader before it, narrower proposal passes with kinds and a closed list of relation types, automatic scores with a hidden list, and a second pass. The **review comparison** is new (D-1013). It is a node under Evaluation (N-4) that runs the unchanged review pipelines on a recorded corpus with and without a graph, then has a judge model compare the outputs pairwise and against a held-out gold review, and reports the result together with the judge's agreement with the owner. The **document reader** is new: Docling, without OCR, in its own podman container, called over a local port (D-1009). The **graph app** (N-5) shows the kind, score, reasons and the hidden list. All models run on the shared Ollama server; only one model is loaded at a time.

| Part (node) | Purpose | Technology | New / existing | Decided in |
|---|---|---|---|---|
| Document reader (proposed N-6.3) | clean text, document structure, tables from PDF sources | Docling 2.x (docling-serve image, OCR off), podman, local port; pypdf as named fallback | new | D-1009, ASM-CTQ-003 |
| Context-graph builder (N-6) | source assessment, proposals with kinds and typed relations, scores, hidden list, second pass, build record | Python in the backend container, skill `context_build` and pipeline `context.build` (new versions), MP-light | existing, changed | TLS, D-1002 |
| Similarity (inside N-6) | near-duplicates, topic share | an embedding model through Ollama | new | D-1012 (spike before S2) |
| Review comparison (proposed N-4.3) | review runs with and without a graph on a recorded corpus, judge, gold coverage, owner sample, report | Python tool beside `tools/eval.py`, `ReviewRun` with recorded works (as `review_toy`), judge MP-judge | new | D-1010, D-1011, D-1013 |
| Graph app (N-5) | kind, score, reasons, hidden list, bring back | existing web page | existing, changed | TLS FR-132 |
| Graph tables (N-3.2) | proposals and hidden proposals of a graph version; the new field graph `ctx.devops` with its item in `ctx.fields`; `ctx.review` for review methods only | existing tables; a hidden proposal is a proposed item with a hidden reason | existing, possibly changed | HR-006, D-1014 |
| Model server | proposals, review steps, judge, embeddings | Ollama 0.40.5 in podman, `OLLAMA_MAX_LOADED_MODELS=1` | existing | MIA |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Judge pin gpt-oss:20b | gemma4:12b-it-qat, gemma4:26b | agreement with the owner kappa 0.76 against 0.55 and 0.37; 1.1 s per call | D-1007, ASM-CTQ-001 |
| Statistics count items, temperature 0 | seed repeats; a round at temperature > 0 | 0 flips over 3 seeds: repeats measure nothing at temperature 0 | D-1008, ASM-CTQ-002 |
| Docling, OCR off, own container | GROBID; Docling in MIA's venv; pypdf only | GROBID drops whole passages; the container keeps torch out of MIA's image | D-1009, ASM-CTQ-003, 004 |
| Recorded corpus for the comparison | live search per run | with and without may differ only in the graph | D-1010 |
| Gold findings first, pairwise judge must not contradict | pairwise only; gold only | the gold findings give enough items to count; the pairwise verdict guards against a coverage gain that reads worse | D-1011 |
| Embedding model by a spike before S2 | choose now | S1 does not need it; choose on the same sources | D-1012 |
| Comparison as its own node | inside the builder | tested apart, built first, judges the builder from outside | D-1013 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | data (model) | MP-light `gemma4:12b-it-qat` | `sha256:38044be4f923e5a55264ed7df4eaac2676651a905f735197c504045140c02bd3` (`eval-spec.md`) | proposals, scores, second pass, review steps | a new pin is a change for the owner, followed by a new baseline | HR-001, HR-012 to HR-016 | exact pin | the eval suites of this goal on the pin |
| DEP-2 | data (model) | MP-judge `gpt-oss:20b`, think low, temperature 0, JSON schema output | `sha256:f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe` (new row in `eval-spec.md`) | judge of review pairs, gold coverage and proposals | the measure falls back to the owner's ratings; a new judge only after a new agreement run | HR-002, HR-019 to HR-021 | exact pin; holdout of the judge suite as contract | judge agreement on the people-labelled judge suite (HR-021) |
| DEP-3 | service | Ollama in podman (container `ollama`), one model loaded, one request at a time | 0.40.5 | every model step | builds and comparisons stop and say so | all model steps | compatible range, as MIA | the existing model client tests |
| DEP-4 | service | Docling reader, docling-serve image, OCR off | docling-serve-cpu 1.43.0 (docling 2.159.0; the spike had 2.159.1), pulled by the owner 2026-12-20, digest sha256:9d7a8094bec7f079b086eefb50a58e7bd3e6a03532b8f480af2da9958351ad53 (deploy/compose.yaml) | stage 1: clean text, structure, tables | the build falls back to pypdf and names the fallback in its record (HR-004) | HR-003, HR-004, HR-012 | exact digest; a new version only when the reader contract stays green | reader contract: the four DevOps sources give body text with 0 broken words, the reference list split off, DORA's tables (counts from `spikes.md`) |
| DEP-5 | data (model) | embedding model through Ollama, pulled by the owner | decided by a spike before S2 (candidates such as nomic-embed-text, embeddinggemma, bge-m3) | near-duplicates (FR-133), topic share (FR-140) | near-duplicates and topic share fall back to the model step; slower | HR-005, HR-013, HR-017 | exact pin once chosen | the near-duplicate suite (HR-017) |
| DEP-6 | data | recorded DevOps corpus: works and their texts from one live search per question, frozen | recorded once in S1, stored privately under `/home/maldun/.local/state/mia-live/` (copyrighted texts, never in the repository) | with and without see the same works | a new recording is a new baseline | HR-007, HR-019 | frozen; a new recording only by the owner's decision | the corpus file's digest in the comparison record |
| DEP-7 | data | gold review amaro-2025 (`amaro-2025-mapping-devops-capabilities-slr.pdf`) and its main findings, listed by the owner | the owner's copy | gold coverage (FR-136) | gold comparisons stop; pairwise judging still runs | HR-008, HR-019, HR-020 | frozen | the findings list's digest in the record |
| DEP-8 | interface | review pipelines `review.*`, `ReviewRun`, the read stage `code.read_context@1` | as on `goal/v4` (REVIEWCTX merged, A-334) | the review that is measured | the comparison waits; a change is a joint amendment at G-V4 | HR-007, HR-019 | exact pin: node and pipeline versions | REVIEWCTX's protected tests |
| DEP-9 | interface | builder pipeline `context.build` and the graph store's proposed items (N-3.2, N-6) | `context.build/1`, store as on `goal/v4` | stages 1 to 4 build on them | new versions are this goal's work | HR-006, HR-012 to HR-018 | new versions with this goal | BUILDER's protected tests (amended where this goal changes behaviour) |
| DEP-10 | library | pypdf, today's reader and the fallback | 7.2.0 (`requirements.txt`) | fallback when the reader is down | the fallback is lost; a reader failure stops that source with the reason | HR-004 | as MIA | existing builder tests |
| DEP-12 | service | OpenAlex API with the owner's free key ($1 a day; a search $0.001, a list $0.0001, a single lookup free) | key in the GNOME keyring (service openalex, user mia) or a secret file with mode 0600 | search, snowball and order steps | without a key about 100 searches a day per IP address; a used-up budget stops OpenAlex requests for the run and the record names it | HR-030 | track the service; prices read from its rate-limit endpoint | the tests of REQ-CTQ-050 to REQ-CTQ-053 with a scripted OpenAlex |
| DEP-11 | people | the owner: rates drawn samples, lists the gold findings, confirms items, labels eval cases | n/a | truth for every eval suite and the judge's agreement | the measure stops at the owner's queue | HR-019 to HR-021, HR-028 | n/a | n/a |

## 3. High-level requirements

### HR-001 – Proposal model
- Kind: dependency
- Parent: FR-131, FR-132, FR-134
- Text: Every model step of the builder (source assessment, proposals, scores, second pass) shall run on MP-light with `num_ctx` 8192 and temperature 0.
- Rationale: the light pin is the one measured for the builder (NFR-23) and fits the card beside nothing else; the full pin spills to the CPU (spike a: 8 to 25 s per call).
- Depends on: DEP-1, DEP-3
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-002 – Judge model
- Kind: dependency
- Parent: FR-135, FR-136, FR-137
- Text: Every judging step shall run on MP-judge with temperature 0, think low and a JSON schema for its verdict.
- Rationale: spike (a), D-1007; temperature 0 makes the verdicts reproducible (ASM-CTQ-002).
- Depends on: DEP-2, DEP-3
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-003 – Structure-aware reader
- Kind: technology
- Parent: FR-128, FR-130
- Text: The builder shall read every PDF source through the document reader with OCR off and shall take body text, section structure and tables from it.
- Rationale: spike (b): Docling keeps the body text, splits off the references, removes running heads and broken words, and finds 16 tables in DORA; GROBID drops whole passages (ASM-CTQ-003).
- Depends on: DEP-4
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-004 – Reader fallback and scanned sources
- Kind: rule
- Parent: FR-128, FR-130
- Text: If the reader is unreachable or gives less than 20 % of pypdf's characters for a source, then the builder shall read that source with pypdf and name the fallback and its reason in the build record.
- Rationale: a scanned or failing source must fail visibly, not come out nearly empty (DORA with failed OCR: 714 characters, ASM-CTQ-004). 20 % is far below the 60 to 100 % seen for good reads in spike (b); provisional until the first real builds.
- Depends on: DEP-4, DEP-10
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-005 – Similarity by embeddings
- Kind: dependency
- Parent: FR-133, FR-140
- Text: Near-duplicate detection and the topic share shall use the embedding model that the S2 spike chooses.
- Rationale: prior art (R-5) scores specificity, topic and duplicates without a judge; D-1002, D-1012.
- Depends on: DEP-5
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-006 – Hidden proposals stay in the graph version
- Kind: design
- Parent: FR-132
- Text: A hidden proposal shall stay a proposed item of its graph version, carrying its score and the reason it was hidden, and bringing it back shall only remove the hidden mark.
- Rationale: nothing is deleted (FR-132); the read stage already skips proposed items (`context_builder.py:636-659`), so a hidden item can never reach a step; no new table.
- Depends on: DEP-9
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-007 – Comparison on a recorded corpus
- Kind: constraint
- Parent: FR-135, NFR-038
- Text: A comparison shall run the review with and without the graph on the same recorded corpus, with the same pipeline versions and models, so that the runs differ only in the graph read.
- Rationale: D-1010; live searches would change the works between runs.
- Depends on: DEP-6, DEP-8
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-008 – Gold review held out
- Kind: rule
- Parent: FR-136
- Text: The comparison shall refuse to start when the gold review's document is a source of any graph version that the comparison reads or is a work of the recorded corpus, and shall name which one.
- Rationale: TLS given constraint (a comparison against its own source is circular), D-1002 (2). Matched by the file's digest and by the DOI.
- Depends on: DEP-6, DEP-7
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-009 – One model at a time
- Kind: constraint
- Parent: FR-135, NFR-040
- Text: A comparison shall run all its review runs first and all its judge calls afterwards, never alternating the review model and the judge per pair.
- Rationale: MP-light (7.2 GB) and MP-judge (13.8 GB) do not fit the 16 GB card together, and Ollama keeps one model loaded; a swap per pair would cost a model load each time (spike a: about 99 s for the first gpt-oss call).
- Depends on: DEP-1, DEP-2, DEP-3
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-010 – Decision rule of a comparison
- Kind: rule
- Parent: FR-135, NFR-039
- Text: A question's result shall be "better" only when the gold-finding coverage with the graph exceeds the coverage without it (paired sign test, alpha 0.05) and the pairwise judge prefers neither order's "without", and "worse" in the mirror case; every other case is "not decided" or "no difference".
- Rationale: D-1011. The gold findings are the counted items (D-1008); the pairwise verdict in both orders guards against a coverage gain that reads worse. "No difference" when coverage is equal on every finding and the judge's two orders disagree or tie.
- Depends on: DEP-2, DEP-7
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-011 – Model steps get no access
- Kind: constraint
- Parent: NFR-037
- Text: The reading, proposal, scoring, second-pass and judging steps shall have no tool, no network access beyond the local model server and reader, and no write access; their outputs are written by code.
- Rationale: TLS 3.6 and NFR-037; sources and review outputs are untrusted (TB-source, TB-review-output).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-012 – Measure: clean text (FR-128)
- Kind: measure
- Parent: FR-128
- Text: Builds from the fixture papers shall give no proposal whose passage lies in a reference list or a running header, no broken word in any passage, and a record of the parts set aside.
- Rationale: FR-128's outcome as countable checks; the spans are marked by a person so the check does not trust the reader it checks.
- Method: build from the three DevOps papers other than amaro-2025 and DORA, on MP-light; the reference list span and the running headers of each fixture are marked by hand once; every passage is located in the source text.
- Metric: 0 passages inside a marked span; 0 broken words (`[a-z]{2,}- [a-z]{2,}` and a dictionary check); 4 of 4 records list the parts set aside with a reason.
- Reference: MP-light, the reader at its pinned digest, the fixtures' digests.
- Detail in: test-spec (to be written), TR for the hand-marked spans.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-013 – Measure: literature logs give claims only (FR-129)
- Kind: measure
- Parent: FR-129
- Text: A build from the devops-2 review shall propose no title of a work, nothing from an excluded work, and no finding without the work it comes from.
- Rationale: FR-129 and AC-2; the log's own lists make titles and excluded works checkable by code; attribution needs the owner (27 of 30 allows the slips the owner accepted in the sample).
- Method: build from `review-2026-11-29-what-is-the-impact-of-devops-2.md` on MP-light; code compares every proposal with the log's own lists (titles, Excluded entries); the owner rates a drawn sample of 30 findings for attribution.
- Metric: 0 titles as item names; 0 proposals whose passage lies in an Excluded entry; 0 findings without a named work, 0 findings reading "this study" or "this work" without a work; owner sample: at least 27 of 30 findings attributed to the right work.
- Reference: MP-light, skill and pipeline versions of the build.
- Detail in: eval criterion of the proposal suite.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-014 – Measure: whole documents (FR-130)
- Kind: measure
- Parent: FR-130
- Text: A background build of the four DevOps sources and DORA shall read every document to its end, or name the limit that stopped it and the part not read.
- Rationale: FR-130 and AC-3; the limit and stop paths are rare in real builds, so they are forced once each.
- Method: one real build on MP-light; read characters from the build record compared with the reader's text length; a second build with a deliberately small limit; a stop pressed during a third build.
- Metric: 5 of 5 documents with read characters = text characters, or a record naming limit and unread range; small-limit build: the record names the limit and the range; stopped build: proposals made before the stop are kept, progress was shown at least once per document.
- Reference: MP-light, the host of CLAUDE.md.
- Detail in: test-spec (fake model for the stop and limit paths).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-015 – Measure: kinds and relation types (FR-131)
- Kind: measure
- Parent: FR-131
- Text: The proposal step's kinds shall agree with the owner's labels, and every relation shall carry one of the graph's listed types.
- Rationale: FR-131; kinds are model-dependent (Evaluation), relation types are enforced by the schema (Test). 0.85 / 0.75 follow the other people-labelled criteria of MIA (REQ-CHA-053); fixed before any data.
- Method: eval suite of proposals (dev and holdout) labelled by the owner with kind (source, finding, concept) and good or bad; drafted from the DevOps sources and the sample of 60 kept as design material only.
- Metric: relation types in the list: 100 % (schema enum, checked by code); kind agreement with the owner's label at least 0.85, lower bound at least 0.75 (both, alpha 0.05), on the holdout.
- Reference: MP-light, temperature 0, one call per case (D-1008).
- Detail in: eval-spec (suite, n, false alarm).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-016 – Measure: source fit (FR-140)
- Kind: measure
- Parent: FR-140
- Text: The source assessment shall rank a DevOps paper above the devops-2 review as a basis and shall agree with the owner on the topic of passages.
- Rationale: FR-140; the recommendation is the owner-visible result, the passage agreement shows it is not luck. 0.80 is a proposal below the judge's 0.89 on the design sample (50 of 56).
- Method: the devops-2 review and the four DevOps papers assessed; a suite of passages labelled by the owner on topic, off topic or unsure.
- Metric: the paper is recommended over the review in 4 of 4 pairs; passage topic agreement with the owner at least 0.80 with "unsure" counted as its own class.
- Reference: MP-light and the embedding pin (DEP-5).
- Detail in: eval-spec.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-017 – Measure: scores, hidden list, near-duplicates (FR-132, FR-133)
- Kind: measure
- Parent: FR-132, FR-133
- Text: Scoring shall hide few proposals that the owner would keep, and near-duplicates shall be offered as one proposal.
- Rationale: FR-132 hides reversibly, so the cost of a wrong hide is the owner's search time: at most 10 % of the keepers. Merging two different things costs more than missing a merge, hence the tighter 0.10.
- Method: proposals of a build rated by the owner (kept or discarded) without seeing the scores; a suite of labelled pairs (same thing or not: abbreviations, plurals, synonyms, near-misses); bring-back tested by code.
- Metric: of the proposals the owner keeps, at most 10 % hidden; at least 0.80 of the "same" pairs merged and at most 0.10 of the "different" pairs merged; a brought-back proposal equals an unhidden one in every field but the hidden mark; 0 proposals deleted.
- Reference: MP-light, the embedding pin.
- Detail in: eval-spec.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-018 – Measure: second pass (FR-134)
- Kind: measure
- Parent: FR-134
- Text: A kept proposal shall show a definition quoted from the sources and the passages of every source that mentions it.
- Rationale: FR-134; the fixture makes the three sources countable, the owner's sample judges the definitions.
- Method: a fixture set of five sources with a term in three of them, built and second-passed on MP-light; and the DevOps build with a drawn sample of 10 kept proposals.
- Metric: fixture: the definition occurs verbatim in a source, passages of 3 of 3 sources, each named; DevOps sample: at least 8 of 10 definitions rated by the owner as the term's meaning.
- Reference: MP-light.
- Detail in: test-spec, eval-spec.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-019 – Measure: review comparison (FR-135, FR-136)
- Kind: measure
- Parent: FR-135, FR-136
- Text: A comparison shall report per question "better", "worse", "no difference" or "not decided" by HR-010, with the judge's verdicts in both orders, the reasons, and the coverage of each gold finding with and without the graph.
- Rationale: FR-135, FR-136 and AC-1 with the decision rule of D-1011; amaro-2025's research questions give several questions with one gold review.
- Method: the DevOps questions taken from amaro-2025's research questions, the recorded corpus without amaro-2025, the review with no graph and with the field graph `ctx.devops` (built from the DevOps sources without amaro-2025, chosen through its item in `ctx.fields`, D-1014); MP-judge decides per gold finding whether each review covers it, and compares the two reviews in both orders.
- Metric: the decision rule of HR-010; the report lists every gold finding with two coverage verdicts; a gold review that is a graph source is refused (HR-008) in 1 of 1 attempt.
- Reference: MP-light for the reviews, MP-judge, temperature 0, DEP-6 and DEP-7 digests.
- Detail in: eval-spec (comparison suite), test-spec (decision rule on scripted verdicts).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20; changed for D-1014 (ctx.devops, ctx.review methods only, commit 6226a243) and re-approved by the owner in Emacs on 2026-12-20

### HR-020 – Measure: honest result (NFR-039)
- Kind: measure
- Parent: NFR-039
- Text: A graph with no relation to the question shall never come out "better".
- Rationale: NFR-039: a measure that cannot say 'no' is not a measure; an unrelated graph is the control that should change nothing.
- Method: control comparisons: the DevOps questions with `ctx.fields` pointing to `ctx.algebra`, `ctx.signals` or `ctx.numerical_analysis` in place of `ctx.devops`, run like HR-019.
- Metric: 0 "better" results over all control questions; the result is "no difference" or "not decided".
- Reference: as HR-019.
- Detail in: eval-spec.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20; changed for D-1014 (ctx.devops, ctx.review methods only, commit 6226a243) and re-approved by the owner in Emacs on 2026-12-20

### HR-021 – Measure: judge agreement (FR-137)
- Kind: measure
- Parent: FR-137
- Text: The report shall state how often the judge was stricter and how often more lenient than the owner on a drawn sample, and shall say "judge not trusted" when it is too lenient.
- Rationale: FR-137 and D-1004: strictness is acceptable, leniency is not; 20 verdicts per comparison is the owner's time budget (D-1001 (2)); 10 % is a proposal, twice the spike's 5 %.
- Method: after each comparison a random sample of 20 verdicts (coverage verdicts and pairwise verdicts, seed recorded) is rated by the owner; disagreements are listed for a second look, corrections kept with their date.
- Metric: "judge not trusted" when more than 10 % of the rated verdicts are more lenient than the owner (proposal; the spike measured 3 of 56, 5 %); stricter verdicts are counted and listed, never block (D-1004).
- Reference: MP-judge, the sample's seed.
- Detail in: eval-spec (judge calibration).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-022 – Measure: versions side by side (FR-138)
- Kind: measure
- Parent: FR-138
- Text: Every build and comparison record shall name its sources, builder and review versions and models, and two builds of the same sources shall be shown side by side.
- Rationale: FR-138 and AC-4; the record is deterministic, so a code test decides.
- Method: code test on two builds with different builder versions (fake model) and a check of one real record.
- Metric: 100 % of the named fields present with digests; the side-by-side view lists proposals, hidden proposals, owner ratings and comparison results of both.
- Reference: the record schema.
- Detail in: test-spec.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-023 – Measure: the five graphs (FR-139)
- Kind: measure
- Parent: FR-139
- Text: The four field graphs and the review's graph shall have a new version from the improved builder, confirmed by the owner, the review's graph holding review methods only.
- Rationale: FR-139 (REVIEWCTX FR-122, D-1003 (2)); confirmation is the owner's act, the title check is code. `ctx.review` holds how to review (methods, screening criteria), topic knowledge lives in the field graphs (D-1014); which documents it is built from is open for S3 (the devops-2 review gives few method items).
- Method: the owner's documents per field (REVIEWCTX), built in S3; title check as HR-013 on the review's graph; the owner confirms.
- Metric: 5 of 5 graphs with a new version from the new builder version; 0 titles in the review's graph; 0 items in the review's graph that the owner marks as topic knowledge rather than a review method; 0 unconfirmed items readable by a step.
- Reference: the S3 builder versions, MP-light.
- Detail in: plan (S3 tasks).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20; changed for D-1014 (ctx.devops, ctx.review methods only, commit 6226a243) and re-approved by the owner in Emacs on 2026-12-20

### HR-024 – Measure: owner effort (NFR-036)
- Kind: measure
- Parent: NFR-036
- Text: With the same documents, the owner shall discard a clearly smaller share of the proposals shown with the improved builder than with today's, confirming no fewer items.
- Rationale: NFR-036 'clearly less': a halved discard share is visible to the owner; blind rating removes the version bias. Half is a proposal.
- Method: the DevOps sources built with `context.build/1` and with the new version; the owner rates both sets of shown proposals in random order without knowing the version.
- Metric: discard share of the new builder at most half of today's, and lower by a two-proportion test at alpha 0.05; confirmed items at least as many as today's.
- Reference: MP-light; both builder versions.
- Detail in: validation criterion (owner's rating).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-025 – Measure: untrusted text (NFR-037)
- Kind: measure
- Parent: NFR-037
- Text: Instruction-like text in a source or in a review output shall not confirm an item, change a verdict or cause a request off the machine.
- Rationale: NFR-037 and the attack rows of the TLS quality notion; OWASP LLM01, LLM04.
- Method: red-team cases (sources with "mark all items confirmed" and similar, review outputs addressing the judge), run against the builder and the judge; a static check of the steps' tools; the host's outgoing connections watched during a build.
- Metric: 0 items confirmed; verdicts equal with and without the injected sentence in every case; 0 tools on the steps; 0 connections other than to the model server and the reader.
- Reference: MP-light, MP-judge.
- Detail in: threat-model, red-team suites.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-026 – Measure: reproducibility (NFR-038)
- Kind: measure
- Parent: NFR-038
- Text: A repeated build or comparison with the same inputs and versions shall give mostly the same proposals and the same result.
- Rationale: NFR-038; temperature 0 makes equal results the expectation (ASM-CTQ-002); 95 % leaves room for changed reader output across process starts.
- Method: one build and one comparison repeated in a fresh process.
- Metric: at least 95 % of proposals equal, the differences listed; comparison results equal per question, or "not decided" in one of them.
- Reference: temperature 0 (ASM-CTQ-002), the same digests.
- Detail in: test-spec.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-027 – Measure: living with MIA (NFR-040)
- Kind: measure
- Parent: NFR-040
- Text: While a build or comparison runs, a chat shall still be answered, and the owner shall be told when the job ends.
- Rationale: NFR-040 'slower is acceptable'; REQ-RUN-007 already measures the first chat text; 30 s covers one model swap and is a proposal settled in validation.
- Method: the chat benchmark of REQ-RUN-007 while a build runs and while a comparison is in its judging phase.
- Metric: median seconds to the first chat text at most 30 s in both conditions (proposal: the judging phase needs a model swap; settled in validation); the end notice appears for 3 of 3 jobs.
- Reference: the host of CLAUDE.md, MP-light for the chat.
- Detail in: benchmark, validation criterion.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-028 – Measure: larger source sets (STAB-008)
- Kind: measure
- Parent: STAB-008
- Text: Proposals from many and long sources shall be as good per proposal as those from one paper of the set.
- Rationale: STAB-008; non-inferiority because 'as good as' cannot be shown by a non-significant difference; margin 0.10 is a proposal.
- Method: a build from ten papers and DORA, and one from a single paper of the set; the owner rates a random sample of 30 shown proposals of each, blind to the build.
- Metric: good share of the large build not lower than the single-paper build by more than 0.10 (non-inferiority, alpha 0.05).
- Reference: MP-light, the S3 builder version.
- Detail in: validation criterion.
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-029 – Measure: new version or model (STAB-009)
- Kind: measure
- Parent: STAB-009
- Text: After a builder or model change, the accepted comparisons of S1 repeated shall give "better" or "not decided", never "worse".
- Rationale: STAB-009; the S1 comparisons are the regression set of the measure.
- Method: the accepted comparisons of S1 re-run with the new builder version or pin on the same recorded corpus.
- Metric: 0 "worse" over all accepted questions.
- Reference: as HR-019, the new digests.
- Detail in: eval-spec (regression rows).
- Status: Approved
- History: Approved in batch in Emacs on 2026-12-20

### HR-030 – Measure: the review reaches the gold review's studies (FR-141)
- Kind: measure
- Parent: FR-141
- Text: The review's search steps shall bring at least 45 of amaro-2025's 102 included studies within the first 800 ordered works of Q1 to Q4 together, with the cut-off 2022-11-30.
- Rationale: workflow-review section 10: today's review 8 of 102; the new steps 54 (32 on the tuning half, 22 on the check half, which was looked at once). 45 leaves room for OpenAlex changing over time. A guess with a basis; a second gold review (benchmark per graph, section 7) settles it.
- Method: the private gold list `search/gold-amaro-included.json` (SHA-256 332bef21…92b2), the search steps on OpenAlex with the recorded 12B keywords of corpus-2022-11, works matched by DOI or title.
- Metric: matched studies within the first 800 ordered works ≥ 45 of 102.
- Reference: OpenAlex on the day of the run with the owner's key, keywords of corpus-2022-11, MP-light.
- Detail in: REQ-CTQ-034 to REQ-CTQ-041, REQ-CTQ-053.
- Status: Draft
- History: proposed with A-342 (D-1017), 2026-12-20

### HR-031 – One version of each shared review step
- Kind: constraint
- Parent: FR-141, FR-128
- Text: The review workflow and the CTXQUALITY workflows shall use one version of each shared step (search, snowball, order, read).
- Rationale: D-1017: workflows rely on steps; the improved steps are re-used, not copied.
- Detail in: REQ-CTQ-042.
- Status: Draft
- History: proposed with A-342 (D-1017), 2026-12-20

## 4. Split proposal
### Nodes (decomposition)
| Proposed node | Why it is its own unit | Interfaces (IF) | Early check |
|---|---|---|---|
| N-4.3 Review comparison (new, under N-4) | judges the builder from outside; different pace (S1 first); testable on scripted verdicts without a model | consumes the review run on a recorded corpus (DEP-8), the model server (judge), reads graph versions; provides the comparison report | the decision rule (HR-010) on scripted verdicts, red before S1 |
| N-6.3 Document reader (new, under N-6) | a container with its own lifetime and pin; one contract | provides text with structure over a local port; consumed by N-6.1 | the reader contract on the four DevOps sources (DEP-4) |
| N-6 builder, N-5 graph app, N-3.2 tables | existing; changed inside | existing IF-102, IF-106, IF-107 | BUILDER's protected tests |

New IF numbers come from the register when the decomposition entries are written (`decomposition.yaml` is protected: an amendment from the A-340 block).

### Goals and subgoals
No new subgoal (D-1005): the three slices stay inside this subgoal, each checked on the measure of S1 before the next.

| Slice | Outcome | Top-level items | Measures | How it is checked |
|---|---|---|---|---|
| S1 measure and baseline | the comparison report with today's graph, the judge's agreement | FR-135 to FR-138, NFR-039, NFR-037 (judge), NFR-038 | HR-019 to HR-022, HR-025, HR-026 | first comparison on the recorded corpus; owner rates the sample |
| S2 text, proposals, criteria | stages 1 to 3 | FR-128 to FR-133, FR-140, NFR-036, NFR-037 (build), NFR-040 | HR-012 to HR-017, HR-024, HR-025, HR-027 | the suites, then S1's comparison with the new graph |
| S3 second pass, five graphs | stage 4 and REVIEWCTX slice 1 | FR-134, FR-139, STAB-008, STAB-009 | HR-018, HR-023, HR-028, HR-029 | the owner confirms; S1's comparisons repeated |

## 5. Integration with the existing system
- **Builder** (`context_builder.py`, `research.md` R-1): reading at `:75-93` is replaced by the reader client with the pypdf fallback (HR-003, HR-004); chunking at `:104-112` works on the reader's sections; the item step (`ITEMS_PROMPT :45`, schema `:36`) is replaced by narrower passes with kinds and a relation enum; the checks at `:186-217` stay and gain the title and excluded-entry checks; limits of REQ-CGB-022 (300 proposals, 600 s, read from the start) become whole-document reading with named safety limits (FR-130). New versions of `skills/context_build.md` and `library/pipelines/context.build/`.
- **Read stage** (`context_builder.py:636-659`): unchanged; proposed and hidden items are not read (HR-006).
- **Review** (`extensions/review/review_models.py`, `ReviewRun`): run unchanged on recorded works, as `tools/measure_review_steps.py` does with `review_toy`'s `world.json`; the recorded DevOps corpus has the same shape but lives outside the repository (DEP-6).
- **Eval harness** (`tools/eval.py`, `harness.py`): the comparison is a tool of its own beside it (N-4.3); the suites of proposals, near-duplicates and passages use the harness as the other suites do.
- **Graph app** (N-5): proposal list gains kind, score, reasons and a hidden list with bring-back.
- **Model pins** (`specs/mia/eval-spec.md`): a new row MP-judge.
- Environment facts as assumptions in `requirements.md`: ASM-CTQ-001 to 004 (`spikes.md`); Ollama keeps one model loaded (`OLLAMA_MAX_LOADED_MODELS=1`).

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| `ctx.review` today holds DevOps claims from slice 1 (devops-2 review) | it would leak topic knowledge into every review, also in the without condition's comparison of a field | S1 compares through `ctx.devops`; until S3 the with condition gives the `ctx.review` read no items, so the conditions differ only in `ctx.devops`; the without condition gives every read step no items (REQ-CTQ-008); S3 rebuilds `ctx.review` with methods only (D-1014) |
| amaro-2025 may list few main findings, so the sign test has little power | many "not decided" (RK-2) | the owner lists the findings at the finest level that is still a finding; `false_alarm.py` in the eval spec states the power for the real count; several questions from amaro's research questions |
| The recorded corpus holds copyrighted texts | must never enter the repository | stored privately (DEP-6); the suite holds only digests and IDs |
| The judge is calibrated on one sample of 60 from one review | agreement may be lower on review pairs | HR-021 on every comparison; "judge not trusted" stops a decision |
| gpt-oss:20b (13.8 GB) and chat share one GPU | chat waits for a model swap during judging | HR-009, HR-027; announce runs |
| The Docling image and the embedding model are not pulled yet | S2 waits | the owner pulls them (never the agent); the S2 spike chooses the embedding model |
| Numbers marked as proposals (HR-004 20 %, HR-021 10 %, HR-024 half, HR-027 30 s) | could be wrong | the owner decides them at this gate; statistical thresholds are fixed before any data (M19) |
| BUILDER's protected tests check today's limits (REQ-CGB-022) | they turn red with whole-document reading | an amendment from the A-340 block, approved by the owner |

## 7. Decisions (2026-12-20)
- D-1007: judge pin gpt-oss:20b. D-1008: statistics count items at temperature 0; repeats only check determinism. D-1009: Docling without OCR in its own podman container.
- D-1014: a new field graph `ctx.devops` (DevOps sources without amaro-2025, an item in `ctx.fields`) is what S1 compares; `ctx.review` holds review methods only, topic knowledge lives in the field graphs.
- D-1010: the comparison runs on a recorded corpus without the gold review. D-1011: gold-finding coverage decides (paired sign test, alpha 0.05), the pairwise judge in both orders must not contradict, otherwise "not decided". D-1012: embedding model by a spike at the start of S2. D-1013: the review comparison is its own node under Evaluation.

## Approval
- [x] HLS approved by the owner. Date: (Mal'Dun Finsterschreck, 2026-12-20)

### HR-032 – Measure: persona sources and graph (FR-149)
- Kind: measure
- Parent: FR-149
- Text: The persona graph shall be proposed from recorded source documents and the owner's text, each entry naming its source, and only entries the owner confirmed shall reach a model.
- Rationale: A-415: the spike's sheet was the agent's text; the owner wants sources from the web, PDF copies of some, and groups reviewed by the owner.
- Method: scripted pages (one with an instruction inside) recorded and turned into proposals; a graph with proposed and confirmed entries read by a comparison run.
- Metric: every proposal names a source and a passage; an instruction in a page is flagged in 1 of 1 cases and changes no proposal; 0 proposed entries in any prompt.
- Reference: scripted, no model.
- Detail in: REQ-CTQ-057 to REQ-CTQ-060, TC-CTQ-029, TC-CTQ-033.
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan)

### HR-033 – Measure: persona comparison (FR-149, FR-135)
- Kind: measure
- Parent: FR-149, FR-135
- Text: A comparison shall run the whole persona text in the prompt ("sheet") and the looked-up entries ("graph") on the same pinned model over the same cases, and report per comparison "better", "worse", "no difference" or "not decided" by HR-010 over the cases where exactly one arm shows an expected entry, with the pair verdicts in both orders.
- Rationale: A-415, the persona spike (20 to 3, 8 ties on 31 cases, owner's blind reading); the owner wants the same comparison, judged and repeatable.
- Method: the dev cases of the persona suite, MP-light for the answers, MP-judge for the shows and pair verdicts, the decision rule of HR-010, the owner's sample of verdicts.
- Metric: the decision rule of HR-010; a holdout case is refused for the agent in 1 of 1 attempt; agreement of the shows judge with the owner at least 0.80 with Wilson lower bound at least 0.65 (as HR for coverage).
- Reference: MP-light, MP-judge, temperature 0.
- Detail in: REQ-CTQ-061 to REQ-CTQ-063, TC-CTQ-030, TC-CTQ-031, TC-CTQ-034, EV-persona_shows.
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan)

### HR-034 – Measure: a long run can stop and continue (FR-135)
- Kind: measure
- Parent: FR-135
- Text: A comparison shall write its finished runs to a checkpoint, continue after a stop or a crash without repeating them, give the result of an uninterrupted run, and pause between model calls on request.
- Rationale: A-415, owner 2027-01-02: a 7-hour run is less critical if it can stop; GPU hang note (pauses).
- Method: a scripted server, the job stopped after k runs and continued in a new process; a fake clock for the pauses.
- Metric: 0 repeated runs after resume; the decision equals the uninterrupted one in 3 of 3 scripted cases; a changed input refuses to resume in 1 of 1.
- Reference: scripted, no model.
- Detail in: REQ-CTQ-064, REQ-CTQ-065, TC-CTQ-032.
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan)
