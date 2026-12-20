# Workflow review: the literature review as it runs today (G-V4.CTXQUALITY)

**Status:** Draft, for the owner's discussion (2026-12-20). Nothing here is decided yet.

## 1. Strategy (owner, 2026-12-20)

1. Take the current review workflow as the starting point and review it step by step (this file).
2. For every step name its partial result. Opus (the coding agent or its subagents) produces a reference result per step on public material; the owner checks a sample of it first, as with the judge (gpt-oss, kappa 0.76).
3. Tune the local steps (MP-light) to reach those partial results, one step at a time, each with the reference output of the step before as its input. Also swap one step at a time into an otherwise Opus chain, to see which local step costs the most in the end result (gold coverage).
4. Only then run the whole workflow on the chosen local model. Holdout, labels and the gold list are never touched by the tuning.

Public material (published papers, the recorded corpus, the gold list of a published review, local step outputs on them) may go to Opus during this development (owner, 2026-12-20).

## 2. Today's workflow (`review_stages.ReviewRun`, five skills on MP-light)

| # | Step | What it does | Partial result | Weak points seen |
|---|---|---|---|---|
| 1 | Keywords (`review_keywords@3`) | splits the question into concepts, keywords and written criteria; the user may replace the keywords | keyword list, criteria | every keyword is searched alone, so broad terms pull in off-topic works |
| 2 | Search and collect | each keyword alone in OpenAlex, Crossref, PubMed, arXiv (10 per source); de-duplication, cut-off, retraction check | corpus | about 650 works per question, about 7 % mention DevOps |
| 3 | Abstract screening (`review_abstract@2`) | one call per work: grade 0 to 3, include / maybe / exclude, checked quote | judgement per work | runs in corpus order; the 30-minute time cap ends it before the later keywords' works |
| 4 | Checkpoint | asks whether full texts are read | yes / no | – |
| 5 | Full-text screening (`review_section@2`, `review_full@3`) | see section 3 | decision per work, one sentence per section | see section 3 |
| 6 | Keyword extension | terms found in at least 3 works are proposed; approved ones start a new round | more keywords | – |
| 7 | Summary (`review_summary@1`) | the 30 best-graded works with 300 characters of notes each, figures, gaps | review text | **bottleneck**: the summary sees short screening notes, not the findings of the papers |

Every model step also reads `ctx.review` and the field graph (up to 800 tokens each); that is where a context graph acts.

Budget correction: in today's default mode "run" the limits are 400 abstracts, 100 full texts, 1500 calls and a hard time cap of 30 minutes (not 40 / 10, which is the slice mode). D-1015 (recorded in `spikes.md`): the comparison's review runs use 800 abstracts, 100 full texts and a 2-hour cap, the same in both conditions; the Q4 measurement (277 works, 22.5 minutes, ended normally) gave the numbers.

## 3. Full-text screening today

The reader cuts the text at recognised headings into parts of up to 6000 characters. The first 12 parts each get one call (grade 0 to 3, one quote, one sentence); one final call decides from these sentences, the abstract statement and the conclusion.

Recorded corpus, Q1 and Q4:

| | Q1 | Q4 |
|---|---|---|
| full texts | 184 | 91 |
| no heading recognised (only "Part n") | 47 (26 %) | 19 (21 %) |
| more than 12 parts (the rest is not read) | 57 (31 %) | 31 (34 %) |
| median number of parts | 9 | 9 |

Problems:
- **No early stop:** every part of every paper is graded, also when the introduction already shows the paper is off topic.
- **Order:** for long papers the 12-part limit cuts results and discussion.
- **Grading, not extraction:** a section gives one sentence on why it is relevant, not what it finds; the findings never reach the summary.
- **Conclusion guessed:** without a Conclusion heading the last part is used (may be an appendix or acknowledgements).

## 4. Proposed staged full-text reading (owner's idea, 2026-12-20)

| Stage | Reads | Produces | Decides |
|---|---|---|---|
| A. Triage | abstract, introduction, conclusion / summary | first verdict: go on or stop, with reason and quotes | stop: exclude, or keep at abstract level |
| B. Targeted reading | the other sections, searched for what A found relevant | findings with quotes: claim, which part of the question it answers, passage | – (it gathers) |
| C. Decision | A's verdict and B's findings | eligibility; the findings go on to the summary | include / exclude |

The summary then works from B's findings instead of 300-character notes; that is where the largest gain in gold coverage is expected, independent of any context graph. B also removes the 12-part limit, since it reads by relevance, not by order.

## 5. Questions and the owner's answers (2026-12-20)

1. Texts without recognised headings (21 to 26 %): **split into paragraph chunks sized for the model and feed them in** (owner). The chunk size follows the model's context, so it is a setting of the local step, not of the workflow.
2. Order of work: **yes** (owner): this review first, then Opus references for stages A to C on about 20 Q1 papers, checked by the owner on a sample, before any local tuning.
3. A second field (a different topic, e.g. numerical analysis, with its own published review as gold) to show the improved workflow helps outside DevOps: open, to be decided when S3 is planned.

## 5a. Stage outputs for the reference run (agent's draft, for the owner's check)

- **A. Triage** (abstract, introduction, conclusion or summary; without headings the first and last chunks): `verdict` go_on / stop, `reason` (one sentence), `quotes` (1 to 3 passages copied word for word), `look_for` (what the other sections should be searched for; empty when stop).
- **B. Targeted reading** (only when A said go_on; every other section or chunk): a list of `findings`, each with `claim` (one sentence in plain words), `answers` (which part of the question), `quote` (the passage, word for word), `section`. Sections with nothing relevant give no finding.
- **C. Decision**: `eligibility` include / exclude, `reason`, and the findings kept for the summary.
- Sample: 20 Q1 works with full text, drawn with a recorded seed: 10 that mention DevOps in title or abstract, 10 that do not, at least 5 of all without recognised headings.

## 6. State of S1 material (2026-12-20)

- Questions Q1 to Q4 from amaro-2025's research questions, cut-off 2022-11-30 (owner).
- Corpus recorded (`~/.local/state/mia-live/ctxquality/corpus-2022-11/`, read only): Q1 656 works (184 full texts), Q2 765 (220), Q3 647 (192), Q4 277 (91); amaro-2025 not found (after the cut-off).
- Gold list (`~/.local/state/mia-live/ctxquality/gold-findings-amaro-2025.txt`, read only): 47 findings, Q1 15, Q2 13, Q3 12, Q4 7; SHA-256 `b5818cb69c28dcce03dde7da5613c6a49770944bde53f56ba21abddadaad1c3c`.
- Running: one local review run on Q4 without a graph (today's settings, time cap raised to 4 h), for the time per step and the screening decisions.

## 7. A benchmark per context graph (owner's proposal, 2026-12-20; placement open)

Every context graph gets a gold benchmark, to improve it and to measure its quality objectively.

**Two measures:**
1. **Intrinsic (the graph itself):** a list of the field's key concepts and findings from an authoritative public source (a survey, a textbook chapter), checked by the owner. Recall: how many gold items the graph holds. Precision: how many items of a drawn sample of the graph the owner rates correct. Cheap; run on every build.
2. **Extrinsic (what the graph does for the review):** the S1 comparison as for DevOps: a published review of the field as gold, questions from its research questions, a corpus recorded with a cut-off before it, its gold findings checked by the owner; review with and without the graph. Expensive; run before a graph version is accepted.

**Workflow for one benchmark:**

| # | Step | Who | Result |
|---|---|---|---|
| 1 | Choose the gold source: a public review or survey of the field, **not** used to build the graph | owner; agent proposes candidates | source, kept out of the graph by its digest |
| 2 | Questions from its research questions; cut-off before its publication | agent proposes, owner decides | questions |
| 3 | Record the corpus | recorder script | frozen corpus with digest |
| 4 | Gold findings: agent drafts, owner checks line by line | both | locked list with digest |
| 5 | Intrinsic gold: key concepts and findings with definitions | agent drafts, owner checks | locked list |
| 6 | Split into dev and holdout (e.g. every second finding or question), rule fixed beforehand, the owner chooses | owner | dev part for tuning, holdout for the final verdict |
| 7 | Measure every new graph version: intrinsic on every build, extrinsic before a version is accepted | automatic plus the owner's sample ratings | entry in the graph's build record |

Step 6 keeps the benchmark honest: what is tuned against becomes a target, so the verdict comes from the part not used for tuning.

**Cost per field:** about 1 to 2 hours of the owner's time (checking the lists), about 30 minutes of recording, a few hours of model runs per extrinsic comparison.

**Special case `ctx.review`:** it holds review methods, not topic knowledge. Its gold would be a methods guideline (e.g. PRISMA, Kitchenham's guidelines for systematic reviews), measured by whether the review steps follow the methods; that measure needs its own design.

**Placement (owner to decide):** today only DevOps has a gold benchmark; S3 rebuilds the four field graphs but measures them only by rated samples. A benchmark for every graph changes the TLS and HLS, so it is an amendment.
- **In S3:** S3 grows by four fields × (source, questions, corpus, two gold lists).
- **A goal of its own after CTXQUALITY** (agent's recommendation): S1 to S3 stay on DevOps; the new goal applies the proven workflow to all graphs, after the DevOps work has shown which steps are worth keeping.

## 8. Reader problems and measures (2026-12-20)

Found by the Opus reference run on the 20 Q1 papers (`~/.local/state/mia-live/ctxquality/reference/q1-opus/`, field `notes`), adding to section 3:

- **Conclusion guessed wrong** in 9 of 20: the reference list (w01, w03, w06, w08), an appendix (w19), author biographies (w17), mid-section or related work (w11, w13), results and appendix (w07). The agents found the real conclusion themselves, often inside a "Part n" chunk.
- **Wrong labels:** the body labelled "Introduction (2) to (8)" (w05, w10, w11, w12, w16), method sections labelled "Related Work" or "abstract (n)" (w02, w04, w15), two different sections with the same label (w07).
- **Garbled extraction:** two columns interleaved (w06, w08, w15), split letters ("C ONCLUSION"), figure labels and overlays in the text (w02, w12), flattened tables, the abstract twice (w18), page numbers inside a passage (w07).
- **Truncated text** (w09): breaks off in the methods; nothing says so.
- **Metadata:** DOI missing (w03, w18, w19) or doubtful (w20); title in the record differs from the paper (w14).

Where they come from: (1) PDF to text (`pdf_text`, pypdf): columns, split letters, overlays; (2) the section cutter (`fulltext.cut_sections`): only about 15 usual names count as headings, a numbered heading like "3. DevOps in practice" is not one, so the last recognised name carries on; HTML headings are thrown away; (3) the conclusion fallback takes the last part.

| # | Measure | Fixes | Effort |
|---|---|---|---|
| 1 | Recognise more headings: numbered lines ("3.", "3.2", "III."), all-caps lines, HTML `h1` to `h3`; label each part with its real heading | wrong labels, part of the 12-part cut-off | small, deterministic code |
| 2 | Find the conclusion: last heading matching conclusion, summary, concluding remarks, discussion and future work; stop before References, Appendix, Acknowledgements, author biographies; without a match the last chunk before those | wrong conclusion guesses | small |
| 3 | Text quality check: flag split words, repeated abstract, mixed columns, page numbers in passages, and truncation (text ends before a conclusion or results, or the fetch hit its size limit) in the record; stage A reads such texts more carefully, or the work stays at abstract level with the reason | garbled or truncated texts going in unnoticed | small to medium |
| 4 | Stage A finds its sections itself as a fallback: the model gets the headings and the first lines of each chunk and picks introduction and conclusion (what the Opus agents did) | what 1 and 2 miss | one model call per paper |
| 5 | Docling for PDFs (planned for the builder in S2: DEP-4, N-6.3): real headings, tables, column order | most of problem (1) at its source | medium: container, longer reading per paper |

**Test set:** the 20 references give per paper where the introduction and conclusion really are (`sections_read`) and what is wrong with the text (`notes`); deterministic tests for measures 1 to 3 take their expected values from them, checked by the owner.

**Recommendation:** 1 to 3 first (plain code, clear tests), 4 as the fallback inside stage A. Measure 5 decided together with S2: if the builder gets the Docling reader, the review's full texts use the same reader rather than a second one. That extends S2's reader (FR-128, clean text) from the builder's documents to the review's full texts: decided by the owner, D-1016 (section 9).

## 9. Reader comparison on the 9 papers with a wrong conclusion guess (2026-12-20)

Papers w01, w03, w06, w07, w08, w11, w13, w17, w19 of the Q1 sample (all PDFs; fetched again from their recorded sources). Expected values: the real introduction and conclusion headings and the first eight words after them (`~/.local/state/mia-live/ctxquality/reader/expected.json`, from the raw text and the Opus notes; owner to check). Script: `spikes/reader_compare.py`.

| Reader | Introduction found | Conclusion found where it starts | Reference list inside the conclusion | Split letters left | Time per paper |
|---|---|---|---|---|---|
| A today (pdftotext in the wall + `cut_sections`) | 2 of 9 | **0 of 9** | 5 papers (1 to 16 citation hits) | 1 to 78 | about 1 s |
| B today's text + small fixes in the cutter | **9 of 9** | **9 of 9** | w06 (25 hits: two columns mixed by pdftotext) | 0 to 58 | about 1 s |
| C Docling without OCR, same end and conclusion rules as B | **9 of 9** | **9 of 9** | none | 0 to 7 | 4 to 66 s, about 20 s |

B's fixes: small caps rejoined ("C ONCLUSION" to "CONCLUSION"); numbered ("VI.", "7.", "4.1") and all-caps headings accepted, table and figure captions not; the body ends at References, Acknowledgements, Appendix or author biographies; the conclusion is chosen by name, not as the last part.

What only Docling fixes: the column order (w06) and most split letters in tables (w17).

**Decided (D-1016, owner 2026-12-20):** Docling becomes the PDF reader of the review's full texts as well as of the builder (one reader, S2, D-1009 already approves it); B's rules run on top of whichever reader is used; pdftotext with B's rules stays as the fallback when Docling is not available or a paper takes too long. For the comparison the texts are read once at recording, so the review runs pay nothing; a live review reading 100 full texts takes about 35 minutes longer.

**All 20 Q1 sample papers (the 11 others added, 2026-12-20):** introduction found / conclusion found where it starts.

| Reader | Introduction (19 with a heading) | Conclusion (20) | Notes |
|---|---|---|---|
| A today | 11 | 9 | also cut w09 at an early "References" line (a table row): the "truncated text" was the cutter, not the fetch |
| B small fixes | 19 | 19 | stop rule guarded: References ends the body only when no main section follows; no regression where A was right |
| C Docling + B's rules | 19 | 19 | a heading Docling made a list item ("- 1 INTRODUCTION", w05) is caught by B's rule; 5 to 21 s per paper |

The one miss of B and C is w20: no conclusion heading, only a closing paragraph "In conclusion"; that case is for stage A's fallback (it picks its sections itself, measure 4).

**Expected values checked by the owner (2026-12-20):** all 20 entries of `reader/expected.json` ok; w20 ok with the caveat that its structure is hard even for a human reader, so it is treated as an outlier (not counted against a reader). File locked read only, SHA-256 `5b4d40f2578352c077dd6510e3d996e196b9ab747dce70bdf2860bc2dc51a5b5`. These are the truth for the reader's tests: B and C find 19 of 19 introductions and 19 of 19 conclusions without the outlier.

## 10. Search step (2026-12-20)

**Gold for the search:** amaro-2025's 102 included studies (the references cited in its Tables 3 to 6; IEEE 2675 left out), private file `search/gold-amaro-included.json`, read only, SHA-256 `332bef21…92b2`. 99 carry a DOI. Split by the owner's rule: sorted by reference number, every second study tunes (51), the rest checks (51); variants are compared on the tuning half only.

**The index is not the gap:** OpenAlex holds 100 of the 102 (80 with an abstract, 61 open access); the two missing are one paper without DOI in two versions. Google Scholar would add little coverage; the queries are the gap.

**Experiment 1** (`spikes/search_experiment.py`, today's four sources, owner-checked keywords, cut-off 2022-11-30; tuning recall of 51):

| Query form | Results per source and query | Tuning recall | Works | Mention DevOps |
|---|---|---|---|---|
| each keyword alone (today) | 10 | 5 | 1775 | 6 % |
| each keyword alone | 50 | 11 | 8136 | 4 % |
| keyword plus "DevOps" | 10 | **16** (lower bound) | 580 | 76 % |
| keyword plus "DevOps" | 50 | 17 (lower bound) | 1276 | 47 % |
| concepts ANDed | 10 / 50 | not valid | | |

- Keyword plus DevOps triples recall with a third of the works: the clearest gain so far.
- **OpenAlex budget:** without an API key OpenAlex grants a free daily budget per IP address (1000 credits, a search costs 10: about 100 searches a day). It ran out during this experiment: 17 of 67 OpenAlex queries failed in the third row, 48 in the fourth, all in the combined rows, so those rows are lower bounds or invalid. **Product finding:** one live review makes about 80 OpenAlex searches, so a second review the same day (any session on this machine) gets 429 answers; `scholar.OpenAlexClient` takes no API key yet (free keys carry their own budget).
- **Product finding:** an empty concept (Q4's "categories" after the owner dropped its terms) makes `review_stages.build_queries` write `AND ()` into the combined query.
- The combined form ANDs four or five concepts and finds almost nothing even where OpenAlex answered; it needs a looser form (core concept AND one facet) before it can be judged.
- **Owner decision (2026-12-20): no OpenAlex key for now; wait for the daily reset.** Tomorrow's re-run serves every answered query from the response cache (7 days) and spends the budget only on the missing ones: 17 + 48 anchored queries and the combined ones, about 70 searches. Later experiments are planned so that one day's run stays under about 100 OpenAlex searches.

**Experiment 1 complete (2026-12-20, with the owner's OpenAlex key from the GNOME keyring; no errors in any row):** tuning recall of 51.

| Query form | Results | Tuning recall | Works | Mention DevOps |
|---|---|---|---|---|
| keyword alone (today) | 10 | 5 (10 %) | 1775 | 6 % |
| keyword alone | 50 | 11 (22 %) | 8136 | 4 % |
| keyword plus "DevOps" | 10 | 17 (33 %) | 681 | 76 % |
| **keyword plus "DevOps"** | **50** | **34 (67 %)** | **2458** | **52 %** |
| concepts ANDed (empty concept left out) | 10 / 50 | 2 / 5 | 79 / 375 | 24 % / 22 % |

Keyword plus DevOps with 50 results reaches two thirds of the tuning half with fewer works than today's 50-result search finds about a fifth with. The AND of all concepts is too narrow and drops out. OpenAlex key: `secret-tool store --label="OpenAlex API key" service openalex user mia`, sent only to OpenAlex as a header; $1 a day (search $0.001, list $0.0001, single lookup free).

**Experiment 2 (2026-12-20, `spikes/search_experiment2.py`, OpenAlex only, keyword plus "DevOps", 51 queries, $0.33):** tuning recall of 51.

| OpenAlex variant | Results | Tuning recall | Works | Mention DevOps |
|---|---|---|---|---|
| default search (today's client) | 50 | **32** | 1512 | 65 % |
| title and abstract only | 50 | 15 | 728 | 96 % |
| title and abstract only | 200 | 27 | 1178 | 96 % |
| title and abstract, 5 topics from a first pass | 50 / 200 | 16 / 27 | 701 / 1115 | 96 % |

- OpenAlex alone gives 32 of the 34 that all four sources found in experiment 1, with 1512 instead of 2458 works: the other three sources add little.
- Title-and-abstract search is cleaner (96 % about DevOps) but misses studies that name DevOps only in the full text; at 200 results it finds 27.
- The topic filter changes nothing: the search already stays inside those topics.
- The two best variants find partly different studies: default 50 and title-and-abstract 200 together reach 39 of 51 (12 only by default, 7 only by title and abstract).

**Experiment 3, snowballing (2026-12-20, `spikes/search_experiment3.py`, OpenAlex lists, 515 s):** pool = experiment 2's two best variants (2080 works, tuning recall 39); seeds = the pool's 881 works with "DevOps" in the title (26); backward = what the seeds cite (7390 works, 14), forward = what cites a seed by 2022-11-30 (3127, 17). A snowballed work is kept when at least k seeds link to it.

| Linked by at least | Snowball works | Seeds + snowball | Tuning recall | Pool + snowball | Tuning recall |
|---|---|---|---|---|---|
| 1 seed | 10145 | 11026 | 46 | 11836 | 49 |
| 2 seeds | 2297 | 3178 | 43 | 4163 | 47 |
| **3 seeds** | 922 | **1803** | **41** | 2882 | 47 |
| 5 seeds | 368 | 1249 | 37 | 2396 | 44 |

- Seeds plus works linked by at least 3 seeds beat the whole pool (41 against 39) with fewer works (1803 against 2080): the citation links rank better than a longer result list.
- Pool plus snowball (at least 3) reaches 47 of 51 (92 %) with 2882 works; the number of works is now the limit, not the recall, so the next lever is ordering the works for the 800-abstract screening (votes, DevOps in title, then the rest).

**Experiment 4, ordering before the screening (2026-12-20, `spikes/search_experiment4.py`, from the cache, no requests):** candidates = pool plus every snowballed work (11836, holding 49 of the 51 tuning studies). Tuning studies within the first n works:

| Ordering | First 200 | First 400 | **First 800** | First 1200 |
|---|---|---|---|---|
| search rank, then links | 9 | 12 | 19 | 28 |
| seeds linked | 13 | 21 | 30 | 36 |
| DevOps in title, then links | 16 | 22 | 31 | 33 |
| queries that found it | 10 | 18 | 30 | 37 |
| **score: links + 2 x queries + 5 x DevOps title** | 15 | 20 | **32** | **41** |

- Within the 800 abstracts of D-1015 the plain score brings 32 of 51 (63 %) to the screening; today's search brings 5 in total. The weights were set once and not tuned.
- Search rank alone is the worst ordering; agreement signals (several seeds, several queries) carry the information.
- Search pipeline so far: keyword plus DevOps on OpenAlex (default 50 and title-and-abstract 200), seeds = DevOps in title, snowball both directions, order by the score, screen the first 800. Requests per question set: about 100 searches and 1000 lists, about $0.25.
- Still to do: confirm on the check half (once, at the end), keyword sources (12B model, Opus, the standard's process names), query refinement by a model step.

**Experiment 5, keyword sources (2026-12-20, `spikes/search_experiment5.py`, the pipeline of experiments 1 to 4 per source):**

| Source | Keywords | Pool (tuning) | Seeds (tuning) | Candidates (tuning) | First 400 | **First 800** | First 1200 |
|---|---|---|---|---|---|---|---|
| 12B model (recorded review_keywords@3, Q4 owner-pruned) | 67 | 2080 (39) | 881 (26) | 11836 (49) | 20 | **32** | 41 |
| Opus, same prompt, no tools, empty knowledge | 74 | 2157 (39) | 1011 (27) | 12108 (49) | 24 | **34** | 40 |
| ISO/IEC/IEEE 12207 process names from the questions | 32 | 1064 (19) | 348 (13) | 7068 (44) | 21 | **29** | 39 |
| union of the three | 165 | 3048 (44) | 1166 (29) | 13889 (50) | 23 | **31** | 42 |

- With the new pipeline the keyword source matters little: 12B 32, Opus 34 within the first 800 (one recorded 12B sample; Opus may know amaro-2025 from training).
- More keywords raise the candidates (union 50 of 51) but not the first 800: the ordering, not the keywords, is now the bottleneck.
- The standard's names alone reach 29 from half the pool: the snowball makes up most of a thin start. As a stand-in for the field graph they add no recall at the screening limit; the graph's gain, if any, has to come in later steps (screening, reading, synthesis) or in the ordering.
- Cost today with the key: $0.67 of $1.

**Check half, once (2026-12-20, 12B keywords, from the cache):** the 51 studies not used for any choice.

| Half | Today's search (10 per keyword) | New pipeline: pool | Candidates | First 400 | **First 800** | First 1200 |
|---|---|---|---|---|---|---|
| tuning | 5 | 39 | 49 | 20 | **32** | 41 |
| check | 3 | 33 | 43 | 19 | **22** | 29 |

- The gain holds on the check half (3 to 22 within the screening limit, seven times today's), but it is smaller than on the tuning half: 22 against 32 at 800, 43 % against 63 %.
- The gap is already there before the ordering (pool 33 against 39, candidates 43 against 49): the check studies are harder to find, and part of the tuning figure is fit or luck (one half of 51 has a standard error of about 3.5 studies). The honest figure for the pipeline is the check half's: **about 22 of 51 within 800 abstracts; 54 of 102 over both halves.**
- The check half has now been looked at; it is not used again to choose variants. A fresh confirmation needs a second gold review (the benchmark per graph, section 7).

## 11. Shared steps (D-1017, 2026-12-20)

The owner decided that the improved search and reading become shared steps, used by the review workflow and by the CTXQUALITY workflows, and that they are built before the S1 baseline. Steps and what fixes them:

| Step | Content (from) | Used by |
|---|---|---|
| search | keyword plus core concept on OpenAlex, default search 50 and title-and-abstract 200, empty concepts skipped (experiments 1, 2) | review workflow, comparison |
| snowball | seeds = core concept in the title; references and citing works by the cut-off; links counted (experiment 3) | review workflow, comparison |
| order | links + 2 x queries + 5 x core concept in the title; the first 800 go to the abstract screening (experiment 4, D-1015) | review workflow, comparison |
| read | Docling without OCR plus reader B's rules, pdftotext plus the rules as fallback (D-1016, section 9) | review full text, graph builder (FR-128) |
| OpenAlex access | the owner's key from the GNOME keyring or a secret file, sent as a header only; budget shown in the run record | every OpenAlex use |

Changes of approved items this needs: N-2.3's review requirement ("search per keyword") by amendment; the scope of CTXQUALITY for the search, snowball and order steps (TLS and goal record); the eval-spec cost estimate (D-1015).
