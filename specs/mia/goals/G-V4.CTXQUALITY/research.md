# Research: better context graphs (G-V4.CTXQUALITY, working name)

Status: Draft (Explore, 2026-12-19). Branch `goal/v4.ctxquality` from `goal/v4` at `64fa91b9`. Read-only research; nothing in the program, the eval material or the living MVP's volume was changed.

**Input:** the owner's five-stage idea (sources to text, proposals by a skill, automatic criteria, a second pass for more context, a measure of whether the graph improves the review skill's output, then refine); slice 1 of G-V4.REVIEWCTX (A-334, the devops-2 review, sample of 60); the DevOps sources in `/home/maldun/Documents/mia-reviews/devops-sources-2026-12-19/`.

**Not looked at:** holdout suites and `split:holdout` cases; eval case and baseline JSONL contents; run logs; the `-3` review and the `.tex`; the GUI beyond the confirm functions; no model was run, no test was run.

## R-1 How a context graph is built today (code facts)
- `context_builder.py` (681 lines). Reading: `.txt`/`.md` as UTF-8, `.pdf` through pypdf, pages joined by a blank line (`:75-93`); other formats and empty text are refused.
- Chunks of at most 3000 characters (about 750 tokens), split at paragraphs, then sentence ends (`:28`, `:104-112`).
- One model step per chunk in the default build: items and relations (`ITEMS_PROMPT :45`, schema `:36`); the definitions and facts step (`:57`) runs only where measured (`MEASURED`, `:22`, REQ-CGB-030/032). Options `num_ctx` 8192, temperature 0, think off (`:29`); pin MP-light.
- A proposal is an item `{name, quote}` or a relation `{source, relation, target, quote}`. The relation label is free text (no closed list).
- Checks (`:186-217`): the quote occurs in the document, the name occurs as a whole word, relation ends occur in the quote. **No check of specificity, of minimum length, of the kind of passage (bibliography, list of titles, excluded work) or of whether the item belongs to the graph's topic.**
- Limits (REQ-CGB-022): 300 proposals, 600 s; the document is read **from the start until the time runs out**, the rest is counted as `chunks_not_read` (`:273-299`). Most PDFs are therefore read only from their first pages.
- Dedup: same normalized key in one run becomes one proposal with extra passages (`:321-345`); a name already in the graph is not added again (`saved_version :479-527`). No merging of near-synonyms.
- Versions: `skills/context_build.md` v1, `library/pipelines/context.build/1.json` v1, views `view.builder_items/1`, `view.builder_definitions/1`.

## R-2 How the review reads a graph today
- `library/pipelines/review.{abstract,full,section,keywords}`: three `code.read_context@1` calls (`ctx.review` budget 800, `ctx.fields` 400, the field's graph 800), then the view step.
- `read_context` (`context_builder.py:636-659`): confirmed items only (no `proposed` key), sorted by word overlap with the step's input, cut to the budget, one line per item: name and its other text fields. Relations and source passages do not reach the prompt as structure.
- **No measure of whether a graph helps.** INFO-RCX-001 is the owner's reading of 3 to 5 reviews with and without (TR-RCX-010); VAL-017 to 019 are provisional and not run; no eval suite touches context graphs (`review_toy`, `builder_equiv` have no context cases). NFR-23 ("the builder rarely invents") measures invention, not usefulness: 113 right, 0 invented on the n6 sample (`specs/mia/eval-spec.md:213-219`).

## R-3 Slice 1 findings
- **A-334** (`specs/mia/amendments/A-334-note.md`): `duplicate_connection` did not compare the relation type, so the store refused the whole `ctx.review` graph. The fix is on `goal/v4` (`4f9ec22e`, REQ-GTB-044 text updated); the approval box in the note is still empty. The second part of slice 1 saved `ctx.review` (244 proposals, `slice1-part1.log`).
- **The devops-2 review is a literature log.** `review-2026-11-29-what-is-the-impact-of-devops-2.md` (140,703 bytes, 620 lines): summary 1.4 %, selection 0.5 %, Included 30.4 % (97 entries), Maybe 18.8 % (89), Excluded 9.6 % (34), All screened 39.1 % (353 lines). About 98 % of the text is entries (title, DOI, relevance, reason); synthesis prose is only the summary. The builder treated titles as items (e.g. "Recession and recovery: what do they mean for childcare?", an excluded off-topic work). Also: the review graph is built from a review, so the review skill would read its own earlier output (self-reference).
- **Sample of 60** (`/home/maldun/.local/state/mia-live/slice1/sample60.json`): 45 items, 15 relations, all from the devops-2 review. The owner rates it first; the agent's verdicts (`sample60-claude-verdicts.json`) are compared afterwards and not shown before. Visible kinds of bad proposals, from the sample text alone: titles of works, vague general nouns ("project teams", "system reliability"), relation labels that are half sentences ("evaluating the relationship between"), truncated or empty relation ends.
- **Owner's rough verdict on the sample (2026-12-19, in the chat, no per-item rating yet):** "Many are just reciting sources, several are from off-topic sources and shouldn't be in the context graph at all. Only a few are findings regarding the topic." The agent's own verdicts (made before, shown after): 24 of 60 supported (16 items, 8 relations), 18 doubtful, 18 junk. **The agent was more lenient than the owner**: it counted general terms with a fitting passage ("Agile", "Continuous Integration -[core practice of]-> DevOps") as supported, where the owner's bar is a *finding on the topic*. Consequence for stage 3 and 5: a model judge must be calibrated against the owner's bar, not against "the passage supports it" (RK-4). Per-item rating table for the judge spike: `/home/maldun/.local/state/mia-live/slice1/sample60-rating.org` (F finding, S recites a source, O off-topic, V vague).
- **Owner's per-item rating (2026-12-19, rows 28 and 45 corrected by the owner: 28 was a slip, now O; 45 "V or ?", recorded as ?, because access point deployment can be indirectly related, e.g. over-the-air updates):** F 37, O 10, S 6, V 3, ? 4. Agent's "supported" against the owner's F: both F 19; agent stricter on 18 (14 "doubtful", 4 "junk" rated F by the owner); agent more lenient on 5 (Agile, SRE, deployment, chaos engineering, Database Administrators). Agreement F / not F 37 of 60, Cohen's kappa about 0.27 (agent as a judge: not trusted). Row 45 shows that "off topic" has a grey zone (indirect relevance); the source-fit assessment (FR-140) and the criteria (FR-132) need an "unsure" outcome, not only on/off.
- **Owner's notes with the rating:** a finding phrased "in this study" / "in this work" belongs in a graph only with the cited work named; sources must be identifiable as sources (the work in the name), findings recognisable as findings, and a skill should make that distinction; the devops-2 review is not a good source; the basis of a graph should have as little off-topic content as possible. Taken into the TLS as FR-129 (changed), FR-131 (kinds source / finding / concept) and FR-140 (source fit).
- The PdfReadErrors of slice 1 come from three optimisation PDFs (`/Differences` encodings), not from the DevOps sources.

## R-4 The DevOps sources as text (stage 1)
| File | Pages | Tokens (est.) | 8k windows | References share |
|---|---|---|---|---|
| amaro-2025-mapping-devops-capabilities-slr | 25 | ~37k | 5 | 20 % |
| amaro-devops-metrics-kpis-multivocal-review | 41 | ~36k | 5 | 29 % |
| arxiv-1909.05409-devops-concepts-challenges | 35 | ~27k | 4 | 10 % |
| arxiv-2211.04101-devops-success-factors | 15 | ~8k | 1-2 | 19 % |
| dora-2024-report | 120 | ~36k | 5 | (no reference list) |

pypdf reads all five without error; `pdftotext -layout` adds only whitespace. Problems: line-end hyphenation (up to ~330 per paper), repeated running headers, reference lists of 10 to 30 % of the text, DORA's figures and tables mostly lost (7 pages under 300 characters). With the 600 s limit the builder reads roughly the first part of each; the whole set is about 150k tokens. Scratch output: `/home/maldun/.claude-work/jobs/15bca3d2/tmp/pdfcheck/`.

## R-5 Prior art (extends `G-V4.BUILDER/prior-art.md`, round 3)
Abstract-level reading only; numbers marked (s) are from secondary summaries.
- **Narrow passes beat one broad pass, also for small models.** EDC (Zhang & Soh, EMNLP 2024, https://aclanthology.org/2024.emnlp-main.548/): extract, then define each relation type, then canonicalize against the definitions. iText2KG (https://arxiv.org/pdf/2409.03284): a document distiller first, then entities, then relations; entity merge by embedding similarity. KGGen (https://arxiv.org/abs/2502.09956): extract, then cluster entities and relations. Small zero-shot 7-8B models are weak at open extraction (strict F1 about 0.24 for Mistral-7B in one ontology-guided study).
- **Graphs built by models are noisy and redundant.** DEG-RAG (https://arxiv.org/html/2510.14271v1): entity resolution plus a re-check of each triple removed ~40 % of entities and 30-60 % of relations (s) with equal or better answers. GraphJudge (https://arxiv.org/abs/2411.17388) filters entities by relevance to the document first.
- **Specificity and topic** can be scored without a model judge (embedding distance from generic terms and from the topic; https://ar5iv.labs.arxiv.org/html/2210.13118).
- **A model judge needs calibration.** Agreement with people ranges from moderate to kappa 0.64-0.70 for a large model; the BUILDER's own spike C measured kappa 0.11. No study found for 12B-class local judges of triples.
- **Does a graph help the answer?** GraphRAG-Bench (https://arxiv.org/html/2506.05690v3): graphs help mainly with multi-hop, domain-dense questions, often not otherwise. Zeng et al. 2025 (https://arxiv.org/abs/2506.06331): published gains shrink once position, length and trial bias of pairwise judging are removed (both orders, matched length, repeats, medians). BenchmarkQED (Microsoft) judges pairwise in both orders, 6 trials per query. ARES (https://arxiv.org/abs/2311.09476) calibrates a light judge on a small human-labelled set.
- **PDF to text locally.** GROBID (https://github.com/kermitt2/grobid) separates body and bibliography by structure (CPU); Docling (https://arxiv.org/abs/2408.09869, MIT) handles layout and tables. Both would be new dependencies (owner's approval).

## R-6 What follows for the five stages (input for the interview, not decisions)
1. Sources to text: remove references, headers and hyphenation by structure, not by the model; recognise what kind of document it is (paper, report, literature log) and what part carries claims.
2. Proposals: narrower passes (items, then relations between kept items) and a closed relation vocabulary would remove half-sentence labels at the source.
3. Automatic criteria: cheap deterministic and embedding checks before any model judge; a judge only after calibration against the owner's ratings (the sample of 60 is a start).
4. Second pass: gather context (neighbouring passages, a definition) only for proposals that survive stage 3; this also answers "the whole document was not read".
5. Measure: the review with no graph, with the graph; pairwise in both orders, repeats, length controlled; calibrated on owner-rated pairs; expect gains mainly where the question needs the owner's vocabulary or connections.

## Risks and open questions
- RK-1: a literature log may not be a good source for a context graph at all; it lists works, it does not make claims.
- RK-2: a measurable effect of a graph on review output may be small (R-5); the measure must be able to say "no effect" honestly.
- RK-3: embeddings, GROBID or Docling would be new dependencies; a second model role (judge) would be a new model step.
- RK-4: the owner's time: every proposal is confirmed by hand; better filtering reduces it, but the owner's rating is the truth.
- RK-5: slice 1 of REVIEWCTX is still open (proposals not confirmed, REVIEWCTX not merged into `goal/v4`); this goal must not block or redo it.
