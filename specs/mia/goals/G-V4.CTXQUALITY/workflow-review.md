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
