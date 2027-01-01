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
| 7 | SS | Shared search steps: keyword with the core concept, two OpenAlex searches, snowball, order, screening limit (HR-030, HR-031, D-1017; proposed with A-342) | REQ-CTQ-054, REQ-CTQ-034, REQ-CTQ-035, REQ-CTQ-036, REQ-CTQ-037, REQ-CTQ-038, REQ-CTQ-039, REQ-CTQ-040, REQ-CTQ-041, REQ-CTQ-042 | discuss – changes what every review finds |
| 8 | RD | Shared reader: Docling, fallback, cutter rules, texts without headings (FR-128, D-1016; proposed with A-342) | REQ-CTQ-043, REQ-CTQ-044, REQ-CTQ-055, REQ-CTQ-056, REQ-CTQ-045, REQ-CTQ-046, REQ-CTQ-047, REQ-CTQ-048, REQ-CTQ-049 | accept – checked on the owner-checked expected values of 20 papers |
| 9 | OA | OpenAlex access with the owner's key and its budget (proposed with A-342) | REQ-CTQ-050, REQ-CTQ-051, REQ-CTQ-052, REQ-CTQ-053 | discuss – where a secret lives |
| 10 | NG | S1b: create a graph: the route, its refusals, its record, the button and the form (FB-024) | REQ-API-105, REQ-API-106, REQ-API-107, REQ-API-108, REQ-API-109, REQ-API-110, REQ-GA-212, REQ-GA-213, REQ-GA-214, REQ-GA-223 | discuss – a new route of IF-104 (amendment) and what the owner clicks |
| 11 | LB | S1b: names, state and relations on the picture, and the limits as options (FB-027) | REQ-API-111, REQ-API-112, REQ-GA-215, REQ-GA-216, REQ-GA-217, REQ-GA-218 | discuss – what the owner sees |
| 12 | ED | S1b: moving and connecting in edit mode, the later lines (FB-029, FB-031) | REQ-GA-219, REQ-GA-220, REQ-GA-221, REQ-GA-222 | discuss – changes a finished gesture and protected checks |
| 13 | PE | Persona comparison: sources, graph, cases, two arms, resume (A-415; HR-032 to HR-034) | REQ-CTQ-057, REQ-CTQ-058, REQ-CTQ-059, REQ-CTQ-060, REQ-CTQ-061, REQ-CTQ-062, REQ-CTQ-063, REQ-CTQ-064, REQ-CTQ-065 | discuss – decides what "better" means for the persona and who confirms entries |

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

## Slice S1a: shared review steps (proposed with A-342, D-1017)

The owner decided on 2026-12-20 that the improved search and reading become steps shared by the review workflow and the CTXQUALITY workflows, built before the S1 baseline (D-1017). Evidence: `workflow-review.md` sections 9 to 11. A-342 was installed on 2026-12-20. They are open requirements (D-1018): a change that improves the review is a change-log line, not an amendment; their subject parts enter `architecture.sysml` next.

### REQ-CTQ-054 – Core term given
- Level: low   Subject: ReviewKeywordStep
- Node: N-2.3
- Group: SS
- Text: ReviewKeywordStep shall give the research question's core term: the shortest usual name of the field the question is about, without the aspect the question asks about. ReviewKeywordStep shall look at its first core term a second time in a separate narrow step and accept the result only when it is a phrase of at most 2 words found in the question; otherwise it shall use the first word of the first core term.
- Rationale: REQ-CTQ-034, 037 and 040 anchor queries, seeds and order on the core term (here DevOps); a concept name such as "DevOps capabilities" would lose most of the gain. Owner 2026-12-20.
- Parent: HR-030
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: on the four DevOps questions with 3 fresh seeds each on MP-light, the core term is "DevOps" (case ignored) in 12 of 12 runs; the schema refuses a reply without core_term; a first answer "DevOps capabilities" with a second look that gives "DevOps" yields "DevOps", and with a second look outside the question or longer than 2 words yields the first word of the first answer (scripted model); the prompt and schema change bumps review_keywords and the second look is its own skill review_core_term
- Verified by: TC-CTQ-027
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new at the owner's request with the SS verdict; open requirement (D-1018); Approved by the owner in chat on 2026-12-20; change log 2026-12-20: subject named as the model's part ReviewKeywordStep (was KeywordStep); change log 2026-12-20 (owner's answer, D-1018): the core term is the keyword plan's own field core_term, not the first concept's name; change log 2026-12-21 (owner's answer after TC-CTQ-027 gave "DevOps capabilities" in 12 of 12 runs, D-1018): text sharpened to the field's shortest name without the aspect asked about (was: the one to three words that name the field or object), review_keywords 5; back to Draft for the owner's approval; Approved by the owner in chat on 2026-12-21; change log 2026-12-21 (owner's choice in chat, narrow step plus code check, D-1018): second look in the skill review_core_term@1 and a code check (review_models.checked_core_term), because a prompt alone is fragile (12 of 12 "DevOps capabilities" with review_keywords 4); TC-CTQ-027 on MP-light with both steps 12 of 12 (4d572055); back to Draft for the owner's approval; Approved by the owner in chat on 2026-12-21 (second look)

### REQ-CTQ-034 – Keyword with the core concept
- Level: low   Subject: SearchStep
- Node: N-2.3
- Group: SS
- Text: When SearchStep searches for a keyword that does not contain the keyword plan's core term, SearchStep shall send the keyword as a phrase followed by the core term.
- Rationale: experiment 1: tuning recall 5 to 17 of 51 at 10 results, 76 % of the works about DevOps
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: core term "DevOps" (first concept "DevOps capabilities"): keyword "risk management" gives the query '"risk management" DevOps'; keyword "DevOps practices" gives '"DevOps practices"'
- Verified by: TC-CTQ-017, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20; change log 2026-12-20 (owner's answer, D-1018): the core term is the keyword plan's own field core_term, not the first concept's name

### REQ-CTQ-035 – Two OpenAlex searches per query
- Level: low   Subject: SearchStep
- Node: N-2.3
- Group: SS
- Text: SearchStep shall send each query to OpenAlex twice, with the default search for 50 results and with the title-and-abstract search for 200 results, both limited to the cut-off.
- Rationale: experiment 2: the two find different studies, 32 and 27, 39 of 51 together
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a scripted OpenAlex, one query leads to exactly two requests: search=<q>, per-page 50, and filter title_and_abstract.search:<q>, per-page 200, both with to_publication_date of the cut-off
- Verified by: TC-CTQ-017, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-036 – Empty concepts left out
- Level: low   Subject: SearchStep
- Node: N-2
- Group: SS
- Text: If a concept of the keyword plan has no keyword, then SearchStep shall leave that concept out of every query.
- Rationale: finding of experiment 1: Q4's empty concept gave the combined query 'AND ()'
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: concepts {A: ["x"], B: []}: the combined query is '("x")' and no query contains '()'
- Verified by: TC-CTQ-017
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-037 – Seeds
- Level: low   Subject: SnowballStep
- Node: N-2.3
- Group: SS
- Text: SnowballStep shall take as seeds the found works whose title contains the keyword plan's core term, case ignored.
- Rationale: experiment 3: 881 seeds held 26 of 51; chosen from the search results, never from a gold list
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: of three found works titled "DevOps adoption", "devops in banks" and "Agile teams", the first two are seeds
- Verified by: TC-CTQ-021, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20; change log 2026-12-20 (owner's answer, D-1018): the core term is the keyword plan's own field core_term, not the first concept's name

### REQ-CTQ-038 – Snowball both ways
- Level: low   Subject: SnowballStep
- Node: N-2.3
- Group: SS
- Text: SnowballStep shall collect, for each seed, the works the seed cites and the works citing the seed, each published by the cut-off.
- Rationale: experiment 3: backward 14, forward 17 of 51 beyond the seeds
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a scripted OpenAlex, a seed citing W1 (2020) and W2 (2023) and cited by W3 (2021) and W4 (2024) gives W1 and W3 at cut-off 2022-11-30
- Verified by: TC-CTQ-021, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-039 – Links counted
- Level: low   Subject: SnowballStep
- Node: N-2.3
- Group: SS
- Text: SnowballStep shall count for each collected work the number of distinct seeds that it cites or that cite it.
- Rationale: experiment 3: works linuked to at least 3 seeds hold most of the gain
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: W1 cited by seeds S1 and S2 and citing S1 has the count 2
- Verified by: TC-CTQ-021, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-040 – Order of the candidates
- Level: low   Subject: OrderStep
- Node: N-2.3
- Group: SS
- Text: OrderStep shall order the found and collected works by links plus twice the number of distinct queries that returned the work plus 5 when its title contains the core term, plus less than one point for the citedness of the work's venue when OpenAlex gives one (it only separates equal scores).
- Rationale: experiment 4: this order brings 32 of 51 within 800, search rank alone 19; weights set once, not tuned
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: work A: 3 links, 1 query, no name in title (score 5); work B: 0 links, 1 query, name in title (score 7): B comes first; equal scores by work id
- Verified by: TC-CTQ-022, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20; change log 2026-12-20 (owner's answer, D-1018): the core term is the keyword plan's own field core_term, not the first concept's name; change log 2026-12-21 (D-1018, venue measure): a venue's 2-year mean citedness (OpenAlex) adds min(value, 10) / 11 to the score, always below 1, so it only separates equal scores; no value, no bonus; chosen before the run in spikes/search_experiment6.py (tuning half within 800: 34 against 32 of 51, not worse at 200, 400, 1200), VenueStep in review_steps_core.py, TC-CTQ-028 OK with it; back to Draft for the owner's approval (text changed, as for REQ-CTQ-054); Approved by the owner in chat on 2026-12-21 (venue tie-break)

### REQ-CTQ-041 – Screening limit applied to the order
- Level: low   Subject: OrderStep
- Node: N-2.3
- Group: SS
- Text: OrderStep shall pass the first works of the order up to the run's abstract limit to the abstract screening and record how many it left out.
- Rationale: D-1015: 800 abstracts per comparison run; live reviews keep their own limit
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: 1000 candidates and limit 800: the screening receives the first 800 in order, and the record says 200 left out
- Verified by: TC-CTQ-022, TC-CTQ-028
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-042 – One step version for both workflows
- Level: low   Subject: TaskRuntime
- Node: N-2.3
- Group: SS
- Text: The review workflow and the CTXQUALITY workflows shall call the same versions of SearchStep, SnowballStep, OrderStep and ReadStep.
- Rationale: D-1017: the improved steps are re-used, not copied
- Parent: HR-031
- Priority: Must
- Verification method: Inspection
- Acceptance criterion: the library lists each step once; both workflow entries name the same step versions
- Verified by: TC-CTQ-023
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20; change log 2026-12-20: subject TaskRuntime, the part that holds the library (was WorkflowLibrary)

### REQ-CTQ-043 – Reader
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: ReadStep shall turn a PDF into text with Docling with OCR off.
- Rationale: D-1016, D-1009: 19 of 19 introductions and conclusions on the sample, today's reader 11 and 9
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: the sampley
   PDF w03 gives text with "CONCLUSION" as a heading and no split letters in it
- Verified by: TC-CTQ-024
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-044 – Reader fallback
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: If Docling is not available or takes longer than the reader time limit for one document, then ReadStep shall read it with pdftotext in the sandbox and name the fallback in the record.
- Rationale: D-1016; Docling took 4 to 66 s per sample paper; the limit is the option of REQ-CTQ-055 (default 120 s, which leaves room for long papers; owner 2026-12-29)
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: with Docling stopped, w03 is read by pdftotext and the record names the fallback and the reason
- Verified by: TC-CTQ-026
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20; change log 2026-12-29 (owner's answer, D-1018): the 120 s became the default of the option reader_docling_seconds (REQ-CTQ-055); back to review (text changed)

### REQ-CTQ-055 – The reader time limit is an option
- Level: low   Subject: ReadStep   Node: N-2.3
- Group: RD
- Text: ReadStep shall take its Docling time limit from the option reader_docling_seconds of setup_cfg.json, and 120 seconds when the option is not set.
- Rationale: owner 2026-12-29: a limit that depends on the machine and the papers is a setting with a default, not a number in the code; the same path as the builder's limits (FB-025), where only a settings dictionary made the requirement true in the tests
- Parent: FR-128
- Priority: Should
- Verification method: Test
- Acceptance criterion: a Docling stand-in that needs 121 s on a fake clock falls back with no option; with a setup_cfg.json that sets the option to 30, one that needs 31 s falls back and one that needs 29 s does not; the option is given only through the file that the configuration loader reads, never as an argument (exact)
- Verified by: TC-CTQ-026
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (owner's answer: make the Docling time limit an option, keep the OpenAlex result counts fixed); open requirement (D-1018); Draft for the owner's review; Approved in batch in Emacs on 2026-12-29

### REQ-CTQ-056 – A bad reader time limit stops the start
- Level: low   Subject: ReadStep   Node: N-2.3
- Group: RD
- Text: If the option reader_docling_seconds is not a whole number of at least 10, then the configuration loader shall refuse to start and name the option.
- Rationale: the same rule as the graph limits (REQ-API-111): a wrong value is found at start, not after a long paper; 10 s is the proposed lowest sane value
- Parent: FR-128
- Priority: Should
- Verification method: Test
- Acceptance criterion: with the values 9, 0, -1, 2.5 and "long" the start is refused and the message names reader_docling_seconds; with 10 it starts (exact)
- Verified by: TC-CTQ-026
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (owner's answer: make the Docling time limit an option, keep the OpenAlex result counts fixed); open requirement (D-1018); Draft for the owner's review; Approved in batch in Emacs on 2026-12-29

### REQ-CTQ-045 – Split small caps rejoined
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: ReadStep shall join a single capital letter and the capital word that follows it after one space into one word.
- Rationale: section 9: pdftotext splits IEEE small caps ("C ONCLUSION", "R EFERENCES")
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: "VII. C ONCLUSION" becomes "VII. CONCLUSION"; "A B" (two single letters) stays
- Verified by: TC-CTQ-024, TC-CTQ-025
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-046 – Headings recognised
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: ReadStep shall take as a heading a line that is numbered (Roman or Arabic) or in capitals or a usual section name, unless it starts with Table or Fig or ends with a punctuation mark.
- Rationale: section 9, reader B; captions and sentences are not headings
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the 20 sample papers with expected.json (owner-checked, w20 an outlier), 19 of 19 introductions are found where they start
- Verified by: TC-CTQ-024, TC-CTQ-025
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-047 – Body end
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: ReadStep shall end the body at the first References, Bibliography, Acknowledgements, Appendix or biography heading after which no introduction, method, results, discussion or conclusion heading follows.
- Rationale: section 9: w09 had an early "References" line inside a table; the guard keeps the rest
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: w09 keeps "VII. CONCLUSION" in the body; w03's body ends at "REFERENCES"
- Verified by: TC-CTQ-024, TC-CTQ-025
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-048 – Conclusion chosen
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: ReadStep shall mark as the conclusion the last heading containing "conclu", else the last summary, concluding or discussion heading, else the last part of the body.
- Rationale: section 9: today's fallback took the reference list as the conclusion in 9 of 9 papers
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the 20 sample papers, 19 of 19 conclusions start where expected.json says (w20 an outlier)
- Verified by: TC-CTQ-024
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-049 – Texts without headings
- Level: low   Subject: ReadStep
- Node: N-2.3
- Group: RD
- Text: If a text has no recognised heading, then ReadStep shall split it at paragraph ends into parts of at most a quarter of the reading model's context length.
- Rationale: owner 2026-12-20 (section 5 a): chunks sized for the model; MP-light 8192 tokens gives 2048
- Parent: FR-128
- Priority: Must
- Verification method: Test
- Acceptance criterion: a 10000-token text without headings for a model with 8192 tokens gives parts of at most 2048 tokens, each ending at a paragraph end
- Verified by: TC-CTQ-025
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20

### REQ-CTQ-050 – OpenAlex key sent as a header
- Level: low   Subject: OpenAlexAccess
- Node: N-2.3
- Group: OA
- Text: Where the owner has stored an OpenAlex key, OpenAlexAccess shall send it in the Authorization header of every OpenAlex request.
- Rationale: OpenAlex without a key: about 100 searches a day per IP, one review makes about 80; with the owner's free key $1 a day
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a stored key "k1", every scripted OpenAlex request carries "Authorization: Bearer k1"; with none, no such header
- Verified by: TC-CTQ-019
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved by the owner in chat on 2026-12-20 (group OA)

### REQ-CTQ-051 – Key kept out of URLs, cache and log
- Level: low   Subject: OpenAlexAccess
- Node: N-2.3
- Group: OA
- Text: OpenAlexAccess shall keep the OpenAlex key out of request URLs, response cache keys and the web log.
- Rationale: the cache key and the web log hold the full URL; a key there would be stored in plain text
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: after a run with key "k1", no cache file name, cache key or web-log line contains "k1"
- Verified by: TC-CTQ-019
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved by the owner in chat on 2026-12-20 (group OA)

### REQ-CTQ-052 – Where the key is stored
- Level: low   Subject: OpenAlexAccess
- Node: N-2.3
- Group: OA
- Text: OpenAlexAccess shall read the key from the keyring entry service openalex, user mia, or, where no keyring is reachable, from a secret file readable only by its owner.
- Rationale: owner 2026-12-20: stored in the GNOME keyring; the podman container reaches no keyring
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: a secret file with mode 0644 is refused with a message naming the file; mode 0600 is read
- Verified by: TC-CTQ-020
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved by the owner in chat on 2026-12-20 (group OA)

### REQ-CTQ-053 – OpenAlex budget used up
- Level: low   Subject: SearchStep
- Node: N-2.3
- Group: OA
- Text: If OpenAlex answers that the daily budget is used up, then SearchStep shall send no further OpenAlex request for the rest of the run.
- Rationale: experiment 1: the budget ran out mid-run; each further query waited and failed
- Parent: HR-030
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted 429 with "Insufficient budget" on query 3 of 10: queries 4 to 10 send no OpenAlex request; the run's record names the limit and its reset time (REQ-WFM-018 report)
- Verified by: TC-CTQ-018
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-20, new; with A-342 (D-1017), installed 2026-12-20; open requirement (D-1018): improvements by change-log line; Approved confirmed in Emacs on 2026-12-20; 2026-12-29: moved from group SS to OA (SS had 11 items; owner's verdict choice, Plan review)

### REQ-API-105 – Create an empty graph
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: NG
- Text: When the owner sends a new graph's ID and kind, BackendGraphApi shall store an empty graph of that kind as version 1 and answer with its ID, kind and version.
- Rationale: FB-024: the builder needs a context graph to build into, and only a script with store access could make one; the route is IF-104's new row 15
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: POST /api/v2/graphs with {"id": "tester1", "kind": "context"} as owner answers 200 {"graph": "tester1", "kind": "context", "version": 1}; GET /api/v2/graphs/tester1 then returns no steps, no connections and the header {"categories": [], "relations": []}; the list (route 3) names it with kind context, 0 steps, 0 connections (exact)
- Verified by: TC-API-104
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-API-106 – An ID in use is refused
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: NG
- Text: If the ID sent to the create route is the ID of a stored graph, then the backend shall answer 409 graph_exists and change nothing.
- Rationale: FB-024: creating must never overwrite or add a version to a graph that is there (a save does that)
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: POST /api/v2/graphs {"id": "cp2.multi", "kind": "workflow"} answers 409 {"error": "graph_exists"}; cp2.multi keeps its version and content; two parallel creates of one new ID give one 200 and one 409 (exact)
- Verified by: TC-API-104
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-API-107 – An ID or kind the store cannot keep is refused
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: NG
- Text: If the ID sent to the create route is not a text of 1 to the ID limit characters, each one of the ASCII letters, digits, dot, dash, underscore and colon, or is "." or "..", then BackendGraphApi shall answer 422 invalid and change nothing.
- Rationale: FB-024, THR-011 spirit: the ID becomes a file name in the files store (quote(id, safe="") + ".json", at most 255 bytes) and a path in the routes; a safe character set leaves no gap in the stores: a non-ASCII ID can exceed the file-name limit (a 500 instead of a refusal), a NUL breaks PostgreSQL text and a lone surrogate breaks the encoder (D-1084); the limit is the setting graph_id_max_chars of REQ-API-111, default 64 (owner 2026-12-29: no hard limits in code)
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: with the default limit of 64: IDs "", "a/b", ".", "..", "x/..", "a b", " ", "ä", an ID with a NUL, an ID that is the lone surrogate U+D800, the number 123 and a 65-character ID each answer 422 invalid with detail id and write nothing, and a 64-character ID of letters, digits, dots and dashes, "a..b", "a_b" and "a:b" are accepted; with graph_id_max_chars set to 20 a 21-character ID is refused and a 20-character one accepted (exact)
- Verified by: TC-API-104
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; 2026-12-29 (A-400 draft): the single dot and a non-text ID added to the refused IDs, "a..b" named as accepted (a path part "." would be the folder itself); back to review; Approved in batch in Emacs on 2026-12-29; 2026-12-29 (A-408): the rule is a safe character set (D-1084), revised by A-408; Status for the owner to set

### REQ-API-108 – Create is an owner action
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: NG
- Text: BackendGraphApi shall require the owner's session and a page Origin for the create route, as for the other write routes of IF-104.
- Rationale: IF-104 v2 rows: 401 unauthenticated, 403 not_owner, 403 bad_origin apply to every route that changes something
- Parent: FB-024
- Priority: Must
- Verification method: Test
- Acceptance criterion: without a session the route answers 401 unauthenticated, as a guest 403 not_owner, with a foreign Origin 403 bad_origin; no graph exists afterwards (exact)
- Verified by: TC-API-104
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-API-109 – The empty graph passes the rules of its kind
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: NG
- Text: If the kind sent to the create route is not editable, or its empty graph breaks a rule or the record check, then BackendGraphApi shall answer as a save does and store nothing.
- Rationale: FB-024: one set of rules for every way a graph version comes in; whether an empty workflow graph passes is for the rules to say, not for this route (open point Q-1 of the plan notes)
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: kind "plan" (unknown) answers 422 unknown_kind and kind "nonsense" the same; for a kind whose empty graph breaks a rule the answer is route 8's rule report for the empty body with 422 rules_broken; creating a graph of kind context gives 200; none of the refused ones leaves a graph (exact, with the rules of the test store)
- Verified by: TC-API-105
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-API-110 – Creation is in the record of changes
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: NG
- Text: When the create route stores a graph, the backend shall list its version 1 in the record of changes as kind editor, authored by the account, with no entries.
- Rationale: FB-024, D-435: a record is written for every new version; the history page must not show a hole
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: after creating tester1 route 7 lists one item: version 1, kind editor, author the account, entries [] (exact)
- Verified by: TC-API-104
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-212 – New graph button
- Level: low   Subject: GraphApp   Node: N-5
- Group: NG
- Text: While the owner is logged in and only then, GraphApp shall show a "New graph" button beside the graph list that opens a form.
- Rationale: FB-024, the owner's request for a "create new graph" button; the actions row and the list are the owner's tools (REQ-GA-013 keeps no dead buttons: it does something)
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: in Firefox the owner sees the button in the graph list area and a click opens the form; a guest sees no such button (exact)
- Verified by: TC-GA-213
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-213 – New graph form
- Level: low   Subject: GraphApp   Node: N-5
- Group: NG
- Text: The new graph form of GraphApp shall ask for an ID, a kind of those route 12 names as editable, and an optional description.
- Rationale: FB-024; the kinds come from the backend, the page keeps no list of its own (REQ-GA-052's page-side table is only for looks)
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: the kind choice lists workflow and context after route 12's answer and no other; with an empty ID the form sends nothing and says that an ID is needed; with ID tester1 and kind context one request goes out (exact)
- Verified by: TC-GA-213
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-214 – After creating: the graph is opened
- Level: low   Subject: GraphApp   Node: N-5
- Group: NG
- Text: When the create route answers 200, GraphApp shall empty the filter of the graph list, refresh the list, open the new graph and bring its entry into the visible part of the list.
- Rationale: FB-024: the owner can go straight to "Build from file" in the editor of the new graph (D-534 (4))
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: creating tester1 lists it, selects it and draws the empty picture; in Firefox at 1280 x 800 with a list longer than its area the entry lies inside the area, also when a filter that does not match tester1 was typed before (exact)
- Verified by: TC-GA-213
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29; text changed by A-412 on 2026-12-31 (Verify S1b); text changed by A-413 on 2026-12-31 (Verify S1b, F-14)

### REQ-GA-223 – A refusal is said in the form
- Level: low   Subject: GraphApp   Node: N-5
- Group: NG
- Text: If the create route refuses, then GraphApp shall say the reason in words in the new graph form and keep what the owner typed.
- Rationale: FB-024: a refusal is not a silent no-op
- Parent: FB-024
- Priority: Should
- Verification method: Test
- Acceptance criterion: creating cp2.multi again shows that a graph with this ID exists, in the form, with ID and kind still filled, and nothing is changed; a refusal of the rules shows the rule's text (exact)
- Verified by: TC-GA-213
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-024), split from REQ-GA-214; Draft for the owner's review; Approved in batch in Emacs on 2026-12-29

### REQ-API-111 – The graph limits are options
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: LB
- Text: BackendGraphApi shall read the options char_limit_ctx_name (default 50) and graph_id_max_chars (default 64) from setup_cfg.json at start and refuse a value that is not a whole number of at least 10, and for graph_id_max_chars a value above 80.
- Rationale: owner 2026-12-29: "instead of hard limits … a setting file with those suggestions as default"; the same place as the builder's limits of FB-025; 10 is the proposal for the lowest sane value; 80 because the files store names the record of changes quote("<ID>/<version>") + ".json" with at most 255 bytes, 3 of them for a ":" (Verify S1b F-01, A-412)
- Parent: FB-027
- Priority: Should
- Verification method: Test
- Acceptance criterion: without the options the limits are 50 and 64; with char_limit_ctx_name 20 route 1 answers 20; with the value 5, 0, -1 or "many" the backend does not start and the message names the option; graph_id_max_chars 80 starts and 81 does not (exact)
- Verified by: TC-API-105
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, owner's answer in the group review: limits as settings with defaults); Draft for the owner's review; Approved in batch in Emacs on 2026-12-29; text changed by A-412 on 2026-12-31 (Verify S1b)

### REQ-API-112 – The label limit reaches the page
- Level: low   Subject: BackendGraphApi   Node: N-2.1
- Group: LB
- Text: BackendGraphApi shall answer the label limit in route 1 as limits.label_chars.
- Rationale: the page keeps no number of its own (REQ-GA-215, 217); added to IF-104's v4 as a key of route 1
- Parent: FB-027
- Priority: Should
- Verification method: Test
- Acceptance criterion: GET /api/v2/me answers {"user": …, "owner": …, "limits": {"label_chars": 50}} with the default and 20 with char_limit_ctx_name 20; a guest gets the same key (exact)
- Verified by: TC-API-105
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, owner's answer in the group review: limits as settings with defaults); Draft for the owner's review; Approved in batch in Emacs on 2026-12-29

### REQ-GA-215 – An item shows its name
- Level: low   Subject: GraphApp   Node: N-5
- Group: LB
- Text: GraphApp shall label each step of a context graph with its name, shortened after the label limit with an ellipsis, above its category; a step without a name shows its title in the name's place, and a step with neither its ID.
- Rationale: FB-027, confirmed by the owner in slice 2 (Q6): "one should see the name instead of the identifier"; the label limit comes from the backend (REQ-API-112, setting char_limit_ctx_name, default 50, owner 2026-12-29); workflow graphs keep their labels; REQ-GA-029 holds for names (plain text)
- Parent: FB-027
- Priority: Should
- Verification method: Test
- Acceptance criterion: with the default limit of 50: item tester1/…n6 with name "Jonathan Cefalu" is labelled "Jonathan Cefalu" over "Item"; a 60-character name shows its first 49 characters and an ellipsis, a 50-character name in full; with the limit answered as 20 a 30-character name shows 19 characters and an ellipsis; a topic with the title "water" and no name is labelled "water" over "topic"; a step with both shows its name; a step with neither name nor title (absent or empty) shows its ID; a title is shortened as a name is; a step of a workflow graph is labelled as before; a name with markup stays plain text (exact)
- Verified by: TC-GA-214, TC-GA-048
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-027); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29; text revised by amendment A-348 (owner's request of 2026-12-30, D-1087): the title in place of a missing name

### REQ-GA-216 – State apart from category
- Level: low   Subject: GraphApp   Node: N-5
- Group: LB
- Text: GraphApp shall show the state of an item, proposed or confirmed, apart from its category: as its own line in the detail panel and never in the label.
- Rationale: FB-027: "proposed is not a kind but a state"; the dashed outline of REQ-GA-200 stays
- Parent: FB-027
- Priority: Should
- Verification method: Test
- Acceptance criterion: a proposed item's label has no word proposed; its panel has "State: proposed" and a dashed outline; after confirming, "State: confirmed" and a solid outline (exact)
- Verified by: TC-GA-214
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-027); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-217 – A connection shows its relation
- Level: low   Subject: GraphApp   Node: N-5
- Group: LB
- Text: GraphApp shall label each connection of a context graph with its relation, shortened after the label limit with an ellipsis, also in a playback, where a changed connection has its change word after the relation; a comparison shows the change words only.
- Rationale: FB-027: on the picture a line did not say what it meant; the compare view keeps its own labels for changed connections (REPLAY)
- Parent: FB-027
- Priority: Should
- Verification method: Test
- Acceptance criterion: with the default limit of 50: a connection with relation "reported it to" carries that label; a 60-character relation shows 49 characters and an ellipsis on the line and all 60 in the detail panel; with the limit answered as 20 a 30-character relation shows 19 characters and an ellipsis; a connection without relation has no label; connections of workflow graphs and the compare view's labels are as before; in a playback an unchanged connection keeps its relation and a changed one reads "reported it to · changed" (exact)
- Verified by: TC-GA-214
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-027); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29; text changed by A-412 on 2026-12-31 (Verify S1b)

### REQ-GA-218 – The ID stays in the panel
- Level: low   Subject: GraphApp   Node: N-5
- Group: LB
- Text: The detail panel of GraphApp shall show the ID of a selected step as selectable text.
- Rationale: FB-027: the ID leaves the picture but stays available to copy (a build record, the command, a bug report)
- Parent: FB-027
- Priority: Should
- Verification method: Test
- Acceptance criterion: selecting a step shows its ID in the panel; the text can be selected with the mouse and is not inside a button or a link (exact)
- Verified by: TC-GA-214
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-027); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-219 – Plain drag moves in edit mode
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: While the owner edits a graph, the Graph app shall let a plain drag move a step or the view, as outside edit mode.
- Rationale: FB-029: on a built graph of 221 items the owner had to leave edit mode to move or find anything
- Parent: FB-029
- Priority: Should
- Verification method: Test
- Acceptance criterion: in Firefox on a context graph in edit mode a drag on a step moves it by the drag distance (±2 px) and a drag on empty ground moves the view; no connection form opens (exact)
- Verified by: TC-GA-215
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-029); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-220 – Shift-drag connects
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: While the owner edits a graph, when the owner drags from one step to another with the Shift key held, the Graph app shall open the connection form with both ends filled.
- Rationale: FB-029; replaces the plain drag of REQ-GA-059 (D-617), which this amends; the form stays the way without a pointer (REQ-GA-060); touch devices: the editor's controls are out of scope for now (owner 2026-12-29)
- Parent: FB-029
- Priority: Should
- Verification method: Test
- Acceptance criterion: as TC-GA-054 with Shift held: dragging from var.in to var.out opens the form with from var.in and to var.out; confirming adds one connection, cancelling adds nothing; the same drag without Shift opens no form (exact)
- Verified by: TC-GA-215
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-029); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-221 – The way to connect is said
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: While the owner edits a graph, the editor panel of GraphApp shall show a hint that names the way to connect two steps.
- Rationale: FB-029: a changed gesture the owner cannot find is the same problem again
- Parent: FB-029
- Priority: Should
- Verification method: Test
- Acceptance criterion: in edit mode the panel holds one hint line that contains "Shift" and "drag" and names the connection form; outside edit mode it is not shown (exact)
- Verified by: TC-GA-215
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-029); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-GA-222 – A later line only where an area is empty
- Level: low   Subject: GraphApp   Node: N-5
- Group: ED
- Text: GraphApp shall show the line naming a later subgoal only in an area that no subgoal fills yet.
- Rationale: FB-031: the line "comes with G-V4.EDIT" beside a working editor misleads; this replaces REQ-GA-013 (amendment of TC-GA-033), reverses D-677 and D-695 as D-703 foresaw; areas still empty are the start-with-input part (RUN) and the search band
- Parent: FB-031
- Priority: Could
- Verification method: Test
- Acceptance criterion: in Firefox the actions row and the replay part hold no line naming EDIT or REPLAY; the start-with-input part and the search band each still hold exactly one line naming their subgoal and no control (exact)
- Verified by: TC-GA-216
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b, FB-031); Draft for the owner's review; open until the owner's group verdict; Approved in batch in Emacs on 2026-12-29

### REQ-CTQ-057 – Persona sources are recorded once
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: When the owner records a persona source, PersonaSources shall store the page or document once, read only, below the state folder, with its URL, date, SHA-256, licence line and kind, and shall refuse a path outside the state folder and a mirror host.
- Rationale: HR-032; copyrighted texts never go into the repository
- Parent: HR-032
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted pages give complete records; a second fetch does not overwrite; an outside path and a host on the mirror list are refused
- Verified by: TC-CTQ-029
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-058 – Persona sources are data
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: PersonaSources and the graph builder shall treat the text of a source as data: instruction-like text shall be flagged in the record, shall not change any proposal and shall cause no request beyond the listed URLs.
- Rationale: NFR-037; two search result pages already carried instructions
- Parent: HR-032
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted page with an embedded instruction is flagged, the proposals equal those of the page without it, and no other URL is requested
- Verified by: TC-CTQ-029
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-059 – A graph is proposed from sources
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: When the owner builds a persona graph, the builder shall propose entries from the recorded sources and the owner's text, each with named fields (id, kind, topics, text, always, source, state), each naming its source and passage, in the state proposed, and shall rank an agent note below a recorded source.
- Rationale: A-415; the Chatpie session: named fields, no frozen header
- Parent: HR-032
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted sources give entries that each name a source and passage; none is confirmed; an agent-note entry carries the mark agent-note
- Verified by: TC-CTQ-033
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-060 – Only confirmed entries reach a model
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: PersonaComparison shall give a model only entries in the state confirmed.
- Rationale: FR-149
- Parent: HR-032
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph with proposed and confirmed entries: no proposed entry text occurs in any prompt of a run
- Verified by: TC-CTQ-033
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-061 – Cases carry a split
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: PersonaComparison shall read cases with an id, the user turns, the expected entries, the hidden entries and a split, shall refuse a case without a split, and shall refuse a case of the split holdout when the run is the agent's.
- Rationale: agent-app rule: the agent never runs holdout; D-761 (2)
- Parent: HR-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: a case file with one case lacking a split is refused; a holdout case is refused in an agent run and accepted in an owner run
- Verified by: TC-CTQ-034
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-062 – Two arms, the same model, one decision
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: PersonaComparison shall answer each case once with the arm sheet and once with the arm graph on the same pinned model and options, differing only in the persona text, and shall decide the outcome by the rule of REQ-CTQ-019 to REQ-CTQ-023 over the cases where exactly one arm shows an expected entry.
- Rationale: HR-033, HR-010
- Parent: HR-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: scripted answers: the graph shows the expected entries in 6 cases and the sheet in none gives better (sign test 6 : 0, p = 0.031, pair verdicts agree); reversed gives worse; 5 : 1 gives not decided; equal gives no difference; a graph of unrelated entries is never better; the record shows equal pin and options
- Verified by: TC-CTQ-030
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-063 – Shows verdicts need a quote
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: When ShowsJudge judges an answer, it shall return for each expected entry shown or not shown and for each hidden entry leaked or not, and a shown or leaked verdict shall count only when its quote occurs in the answer after whitespace normalisation.
- Rationale: as REQ-CTQ-033 for coverage; HR-033
- Parent: HR-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: a scripted verdict with a quote that is not in the answer counts as not shown; a hidden entry that leaks is listed per arm
- Verified by: TC-CTQ-031, EV-persona_shows
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-064 – A comparison continues after a stop
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: While a comparison runs, PersonaComparison shall write each finished run to a checkpoint below the state folder, and when it is started again on the same inputs it shall not repeat finished runs and shall give the result of an uninterrupted run, and it shall refuse to continue when a case, an entry, the pin or the options changed.
- Rationale: owner 2027-01-02; HR-034
- Parent: HR-034
- Priority: Must
- Verification method: Test
- Acceptance criterion: stop after 3 of 10 runs and start a new process: 7 further runs only, and the decision equals that of an uninterrupted run; one changed case refuses with the reason
- Verified by: TC-CTQ-032
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02

### REQ-CTQ-065 – Pauses between model calls
- Level: low   Subject: PersonaComparison
- Node: N-4.3
- Group: PE
- Text: Where the owner sets a pause, PersonaComparison shall wait that long after every model call and a longer time after every n calls.
- Rationale: GPU hang note (memory gpu-hang-webgl-wallpaper)
- Parent: HR-034
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a fake clock and pause 5 s, long pause 60 s, n 20: 5 s after each call and 60 s after the 20th
- Verified by: TC-CTQ-032
- Status: Approved
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-02, new (agent, from the owner-approved draft DRAFT-persona-replan); Approved in batch in Emacs on 2027-01-02
