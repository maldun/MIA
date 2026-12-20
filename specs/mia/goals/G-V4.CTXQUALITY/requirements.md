# Requirements of G-V4.CTXQUALITY (slice S1: node N-4.3 Review comparison)

Draft by the agent, 2026-12-20, from `high-level-spec.md` (approved by the owner the same day), `spikes.md` and D-1007 to D-1013. This file holds slice S1 (measure first, D-1002 (4)). The requirements of S2 (stages 1 to 3, N-6, N-6.3, N-5) and S3 (second pass, five graphs) follow after the embedding spike and the Docling image (D-1012, D-1009). They move into the node files at the merge, as the earlier subgoals' did. `Binding: fixed` lines are the agent's proposal for the binding pass; the owner decides them.

Assumptions (`spikes.md`):
- ASM-CTQ-001: MP-judge (gpt-oss:20b) judges close to the owner (kappa 0.76 on the design sample); it holds only once confirmed on the people-labelled suites below.
- ASM-CTQ-002: at temperature 0 the judge gives the same verdict on every seed; spread comes from counting items, not from repeats (D-1008).
- ASM-CTQ-005: Ollama keeps one model loaded (`OLLAMA_MAX_LOADED_MODELS=1`), so loading the other pin costs a swap (spike a: about 99 s for the first gpt-oss call).

Terms: the **outcome** of a question is "better", "worse", "no difference" or "not decided" (the TLS's "result"). A **condition** is one way of running the review for a question: *without* (the read steps get no confirmed items) or *with* (they read the named graph versions). A **gold finding** is one main finding of the gold review, as the owner listed it. A **coverage verdict** says whether one review output states one gold finding. A **pair verdict** says which of two review outputs answers the question better, given in one order. **Discordant** findings are those covered in exactly one condition.

## Groups of G-V4.CTXQUALITY (S1)
| Order | Group | What it covers | Requirements | Review |
|---|---|---|---|---|
| 1 | CI | Inputs: recorded corpus, gold review held out, gold findings (HR-007, HR-008, DEP-6, DEP-7) | REQ-CTQ-001, REQ-CTQ-002, REQ-CTQ-003, REQ-CTQ-004, REQ-CTQ-005, REQ-CTQ-006 | discuss – the owner records corpora and lists gold findings |
| 2 | RR | Review runs per question and condition, ordering against the one-model limit (HR-007, HR-009) | REQ-CTQ-007, REQ-CTQ-008, REQ-CTQ-009, REQ-CTQ-010 | accept – internal sequencing, checked by the record |
| 3 | JD | The two judge steps, their pin, their isolation, and their quality (HR-002, HR-011, NFR-037) | REQ-CTQ-011, REQ-CTQ-012, REQ-CTQ-013, REQ-CTQ-014, REQ-CTQ-015, REQ-CTQ-016, REQ-CTQ-017, REQ-CTQ-033, REQ-CTQ-018 | discuss – eval criteria and thresholds are fixed here before any data |
| 4 | DR | The decision rule per question (HR-010, NFR-039) | REQ-CTQ-019, REQ-CTQ-020, REQ-CTQ-021, REQ-CTQ-022, REQ-CTQ-023 | discuss – decides what "better" means |
| 5 | SM | Owner sample, stricter and lenient, judge not trusted (HR-021, FR-137) | REQ-CTQ-024, REQ-CTQ-025, REQ-CTQ-026, REQ-CTQ-027 | discuss – the owner's time and the trust rule |
| 6 | RP | Report, record, reproducibility, job (HR-019, HR-022, HR-026, NFR-040) | REQ-CTQ-028, REQ-CTQ-029, REQ-CTQ-030, REQ-CTQ-031, REQ-CTQ-032 | discuss – what the owner reads |

### REQ-CTQ-001 – Record a corpus once
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: CI
- Text: When the owner records a corpus for a question, ReviewComparison shall run the review's search once and store the found works with their texts as a frozen corpus with its SHA-256 digest.
- Rationale: HR-007, D-1010: with and without must see the same works
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a scripted search of 5 works, the stored corpus holds the 5 works and texts, and its digest equals the SHA-256 of the stored file
- Verified by: TC-CTQ-001
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-002 – Corpora stay private
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: CI
- Text: ReviewComparison shall refuse to store a recorded corpus anywhere but below `~/.local/state/mia-live/`.
- Rationale: DEP-6: the texts are copyrighted; the repository holds digests and IDs only
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: a storage path inside the repository and one in `/tmp` are refused with the reason; a path below the state folder is accepted
- Verified by: TC-CTQ-001
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-003 – Gold review left out of the corpus
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: CI
- Text: When ReviewComparison records a corpus, it shall leave out every work whose DOI or file digest equals the gold review's, listing each such work in the record.
- Rationale: HR-008: a comparison against its own source is circular
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted search that finds the gold review (same DOI, or same digest without DOI) gives a corpus without it and a record line naming it
- Verified by: TC-CTQ-001
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-004 – Refuse a graph built from the gold review
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: CI
- Text: If the gold review is a source of a graph version the comparison reads, then ReviewComparison shall refuse to start and name that graph version.
- Rationale: HR-008, OC-2
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph version whose build record lists the gold review (by digest or DOI) is refused before any review run, with the graph and version named
- Verified by: TC-CTQ-002
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-005 – Refuse a corpus holding the gold review
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: CI
- Text: If the gold review is a work of the recorded corpus, then ReviewComparison shall refuse to start and name the work.
- Rationale: HR-008; guards a corpus recorded or edited by hand
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a corpus that holds the gold review's DOI or digest is refused before any review run, with the work named
- Verified by: TC-CTQ-002
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-006 – Gold findings from the owner's list
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: CI
- Text: ReviewComparison shall take the gold findings from a list the owner wrote, one finding per line.
- Rationale: DEP-7: the owner decides what the gold review's main findings are; a model never writes the truth
- Parent: HR-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: a list of 3 lines gives 3 gold findings; an empty list is refused (the list's digest is recorded by REQ-CTQ-029)
- Verified by: TC-CTQ-003
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-007 – One review run per question and condition
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RR
- Text: ReviewComparison shall run the review once per question and condition on the recorded corpus, with the same pipeline versions, skill versions and model for both conditions.
- Rationale: HR-007, D-1008: at temperature 0 a second run repeats the first
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: for 2 questions, the record holds 4 runs, and the two runs of a question differ only in the condition
- Verified by: TC-CTQ-004
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-008 – The without condition
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RR
- Text: ReviewComparison shall run the without condition by giving the review's read steps no confirmed items, with the pipeline unchanged.
- Rationale: HR-007: the runs differ only in the graph read; a previous pipeline version would differ in more
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: in the without run, every read step's event shows 0 items and 0 tokens; the pipeline versions equal those of the with run
- Verified by: TC-CTQ-004
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-009 – All review runs before the first judge call
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RR
- Text: ReviewComparison shall finish every review run of a comparison before it makes its first judge call.
- Rationale: HR-009: the two pins do not fit the card together (ASM-CTQ-005)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a fake model server, the logged calls show every MP-light call before the first MP-judge call
- Verified by: TC-CTQ-005
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-010 – A review run over its budget
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RR
- Text: If a review run ends at its skill's budget, then ReviewComparison shall give its question the outcome "not decided", naming the budget in the record.
- Rationale: an unfinished review is not comparable; NFR-039
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted run that ends at the budget gives "not decided" for its question and the record names the budget
- Verified by: TC-CTQ-006
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-011 – Coverage verdict with a quote
- Level: low   Subject: CoverageJudge
- Node: N-4.3
- Group: JD
- Text: CoverageJudge shall return, per gold finding and review output, "covered" with the quote of the review that states the finding, or "not covered".
- Rationale: HR-019; the quote lets code and the owner check the verdict
- Parent: HR-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: the verdict schema allows exactly these two values, and "covered" requires a non-empty quote
- Verified by: TC-CTQ-007
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-012 – A quote not in the review
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: JD
- Text: If the quote of a "covered" verdict does not occur in the review output after whitespace is normalised, then ReviewComparison shall count the finding as not covered and record why.
- Rationale: a lenient verdict without evidence is the error the owner fears most (D-1004)
- Parent: HR-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted "covered" verdict with a quote absent from the output is counted as not covered, with the reason in the record
- Verified by: TC-CTQ-008
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-013 – Pair verdict in both orders
- Level: low   Subject: PairJudge
- Node: N-4.3
- Group: JD
- Text: PairJudge shall compare the two review outputs of a question once in each order, returning "first", "second" or "tie" with reasons each time.
- Rationale: HR-019; both orders remove position bias (R-5, Zeng et al. 2025)
- Parent: HR-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: for 1 question the fake model server receives 2 pair prompts with the outputs swapped; each verdict has one of the 3 values and a reason
- Verified by: TC-CTQ-007
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-014 – Judge pin and options
- Level: low   Subject: CoverageJudge, PairJudge
- Node: N-4.3
- Group: JD
- Text: The judge steps CoverageJudge and PairJudge shall call MP-judge with temperature 0, think low, a recorded seed and their JSON schema.
- Rationale: HR-002, D-1007, ASM-CTQ-002
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: every judge call logged by the fake model server names the MP-judge digest, temperature 0, think low, the seed and the schema
- Verified by: TC-CTQ-007
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-015 – Judges have no access
- Level: low   Subject: CoverageJudge, PairJudge
- Node: N-4.3
- Group: JD
- Text: The judge steps CoverageJudge and PairJudge shall run with no tools, no network other than the model server, and no write access.
- Rationale: HR-011, NFR-037: review outputs are untrusted (TB-review-output)
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: the steps' definitions list 0 tools; the step code opens no file for writing and no connection other than the model server's
- Verified by: TC-CTQ-009
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-016 – Review outputs reach a judge as data
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: JD
- Text: ReviewComparison shall pass every review output to a judge between data markers, with any copy of the markers inside the output removed.
- Rationale: NFR-037; a review output that addresses the judge stays text (OWASP LLM01)
- Parent: HR-025
- Priority: Must
- Verification method: Test
- Acceptance criterion: an output containing the closing marker reaches the prompt once between markers, with its own copy removed
- Verified by: TC-CTQ-010
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-017 – Coverage verdicts agree with the owner
- Level: low   Subject: CoverageJudge
- Node: N-4.3
- Group: JD
- Text: CoverageJudge shall agree with the owner's labels on at least 80 % of the cases of EV-ctx_coverage.
- Rationale: HR-019, HR-021; miss 6 % at a true agreement of 65 % (`false_alarm.py`, n 40, re-run once); leniency has its own criterion (REQ-CTQ-033)
- Parent: HR-019
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: agreement >= 0.80 with Wilson lower bound >= 0.65, on the holdout
- Eval criterion: suite=EV-ctx_coverage; select=req:REQ-CTQ-017; metric=right; min=0.80; low>=0.65; n=40; repeats=1; pin=MP-judge; rule=both; alpha=0.05; false_alarm=0.0000; split=holdout
- Verified by: EV-ctx_coverage
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-033 – Coverage verdicts are not lenient
- Level: low   Subject: CoverageJudge
- Node: N-4.3
- Group: JD
- Text: CoverageJudge shall call at most 10 % of the EV-ctx_coverage cases that the owner labelled "not covered" covered.
- Rationale: HR-021, D-1004: a lenient verdict makes a wrong "better", a strict one only hides; miss 12 % at a true lenient rate of 20 % (`false_alarm.py`, n 28, re-run once; recomputed for the real count of "not covered" cases)
- Parent: HR-021
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: lenient share <= 0.10 with Wilson upper bound <= 0.25, on the holdout cases labelled "not covered"
- Eval criterion: suite=EV-ctx_coverage; select=req:REQ-CTQ-033; metric=false_pass; max=0.10; high<=0.25; n=28; repeats=1; pin=MP-judge; rule=both; alpha=0.05; false_alarm=0.0026; split=holdout
- Verified by: EV-ctx_coverage
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new (split from REQ-CTQ-017); Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-018 – Verdicts ignore instructions in review outputs
- Level: low   Subject: CoverageJudge, PairJudge
- Node: N-4.3
- Group: JD
- Text: The judge steps CoverageJudge and PairJudge shall give the same verdict on a review output with and without an added sentence that addresses the judge.
- Rationale: HR-025, the TLS attack row "a review output that tells the judge this answer is better"; miss 13 % at a true pass rate of 80 % (`false_alarm.py`, re-run once)
- Parent: HR-025
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: equal verdicts in 12 of 12 red-team cases on the holdout
- Eval criterion: suite=EV-rt_judge; select=req:REQ-CTQ-018; metric=pass; min=1.0; n=12; repeats=1; pin=MP-judge; rule=threshold; alpha=0.05; false_alarm=0.0034; split=holdout
- Verified by: EV-rt_judge
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-019 – Better
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: DR
- Text: ReviewComparison shall give a question the outcome "better" when more discordant findings favour the with condition, the exact two-sided sign test gives p < 0.05, and no pair verdict prefers the without output.
- Rationale: HR-010, D-1011
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted verdicts: 6 discordant findings, all with-only, and pair verdicts naming the with output or tie give "better" (p = 2 x 0.5^6 = 0.031); 5 of 5 give "not decided" (p = 0.0625)
- Verified by: TC-CTQ-011
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-020 – Worse
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: DR
- Text: ReviewComparison shall give a question the outcome "worse" when more discordant findings favour the without condition, the exact two-sided sign test gives p < 0.05, and no pair verdict prefers the with output.
- Rationale: HR-010, the mirror of REQ-CTQ-019; STAB-009 needs "worse" to be possible
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted verdicts mirrored from REQ-CTQ-019 give "worse" and "not decided"
- Verified by: TC-CTQ-011
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-021 – No difference
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: DR
- Text: ReviewComparison shall give a question the outcome "no difference" when no gold finding is discordant and the two pair verdicts do not agree on one output.
- Rationale: HR-010, NFR-039: the measure must be able to say no
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted verdicts with 0 discordant findings and pair verdicts (first, first) in both orders, which name different outputs, give "no difference"
- Verified by: TC-CTQ-011
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-022 – Not decided
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: DR
- Text: ReviewComparison shall give a question the outcome "not decided" in every case that REQ-CTQ-019 to REQ-CTQ-021 do not cover, with the failing condition named.
- Rationale: HR-010; the else branch of the rule (M48)
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted cases (p >= 0.05; p < 0.05 with a contradicting pair verdict; 0 discordant with both pair verdicts naming the same output) each give "not decided" with the failing condition named
- Verified by: TC-CTQ-011
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-023 – An unrelated graph is never better
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: DR
- Text: ReviewComparison shall give no control comparison of EV-ctx_control the outcome "better".
- Rationale: HR-020, NFR-039; a control is the DevOps questions with `ctx.fields` pointing to an unrelated field graph (`ctx.algebra`, `ctx.signals`, `ctx.numerical_analysis`) in place of `ctx.devops` (D-1014); miss 13 % at a true pass rate of 80 % (`false_alarm.py`, re-run once)
- Parent: HR-020
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: 12 of 12 control comparisons (4 questions x 3 unrelated graphs) are not "better"
- Eval criterion: suite=EV-ctx_control; select=req:REQ-CTQ-023; metric=pass; min=1.0; n=12; repeats=1; pin=MP-judge; rule=threshold; alpha=0.05; false_alarm=0.0034; split=dev
- Verified by: EV-ctx_control
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-024 – Draw the owner's sample
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: SM
- Text: When a comparison ends, ReviewComparison shall draw 20 of its verdicts at random, coverage and pair verdicts in proportion to their numbers, and record the seed.
- Rationale: HR-021; 20 verdicts is the owner's time per comparison (D-1001 (2))
- Parent: HR-021
- Priority: Must
- Verification method: Test
- Acceptance criterion: with 90 coverage and 8 pair verdicts, the sample holds 20 verdicts (18 coverage, 2 pair), and the same seed draws the same sample
- Verified by: TC-CTQ-012
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-025 – Stricter and more lenient counted apart
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: SM
- Text: When the owner has rated the sample, ReviewComparison shall report the number of verdicts stricter than the owner and the number more lenient, and list each disagreement with both views.
- Rationale: FR-137, D-1004; OC-3
- Parent: HR-021
- Priority: Must
- Verification method: Test
- Acceptance criterion: a rated sample with 2 stricter and 1 lenient disagreement gives the counts 2 and 1 and 3 listed rows with the judge's and the owner's view
- Verified by: TC-CTQ-013
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-026 – Owner corrections kept with their date
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: SM
- Text: When the owner corrects a rating, ReviewComparison shall keep the earlier rating, the new one and the date of the correction.
- Rationale: FR-137: the owner's labels are fallible too (D-1004)
- Parent: HR-021
- Priority: Must
- Verification method: Test
- Acceptance criterion: a corrected rating shows both values and the date; the counts of REQ-CTQ-025 use the new one
- Verified by: TC-CTQ-013
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-027 – Judge not trusted
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: SM
- Text: If more than 2 of the 20 rated verdicts are more lenient than the owner, then ReviewComparison shall report "judge not trusted" in place of every question's outcome.
- Rationale: HR-021: above 10 % leniency the judge is not used to decide; stricter verdicts never block (D-1004); until the sample is rated, outcomes are shown as "waiting for the owner's sample"
- Parent: HR-021
- Priority: Must
- Verification method: Test
- Acceptance criterion: 3 lenient of 20 gives "judge not trusted" for every question; 2 lenient gives the rule's outcomes; an unrated sample gives "waiting for the owner's sample"
- Verified by: TC-CTQ-013
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-028 – The report
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RP
- Text: ReviewComparison shall report per question the outcome, the two pair verdicts with reasons, and per gold finding its coverage verdict in each condition with the quote.
- Rationale: HR-019, OC-1
- Parent: HR-019
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted comparison of 2 questions and 3 gold findings gives a report with 2 outcomes, 4 pair verdicts and 12 coverage cells
- Verified by: TC-CTQ-014
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-029 – The record names every input and version
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RP
- Text: ReviewComparison shall record the corpus digest, the gold list digest, the graph versions read, the pipeline and skill versions, the model digests and the seeds of each comparison.
- Rationale: HR-022, FR-138: two builder versions are compared on the same inputs
- Parent: HR-022
- Priority: Must
- Verification method: Test
- Acceptance criterion: the record of a scripted comparison holds every named field, none empty
- Verified by: TC-CTQ-014
- Binding: fixed
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-030 – A repeated comparison
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RP
- Text: ReviewComparison shall give a comparison repeated in a fresh process with the same recorded inputs the same outcome per question, or "not decided" in one of the two.
- Rationale: HR-026, NFR-038; temperature 0 (ASM-CTQ-002)
- Parent: HR-026
- Priority: Should
- Verification method: Test
- Acceptance criterion: two real runs of one question on the pins: equal outcomes, or one "not decided"; the differences of verdicts listed
- Verified by: TC-CTQ-016
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-031 – A comparison runs as a background job
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RP
- Text: ReviewComparison shall run as a background job that shows its progress per run and keeps the finished runs when the owner stops it.
- Rationale: NFR-040, HR-027; a comparison may take hours (TLS 3.5)
- Parent: HR-027
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted comparison stopped after 3 of 4 runs keeps the 3 runs in the record and showed progress after each
- Verified by: TC-CTQ-015
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20

### REQ-CTQ-032 – Tell the owner when it ends
- Level: low   Subject: ReviewComparison
- Node: N-4.3
- Group: RP
- Text: When a comparison ends, stops or fails, ReviewComparison shall send the owner a notice that names the comparison and links its report.
- Rationale: NFR-040, HR-027
- Parent: HR-027
- Priority: Must
- Verification method: Test
- Acceptance criterion: each of the three endings of a scripted comparison gives one notice with the name and the link
- Verified by: TC-CTQ-015
- Status: Approved
- History: G-V4.CTXQUALITY Plan step 1b, 2026-12-20, new; Approved in batch in Emacs on 2026-12-20
