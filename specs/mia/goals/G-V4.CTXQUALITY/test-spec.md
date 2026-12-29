# Test spec of G-V4.CTXQUALITY, slice S1 (review comparison, N-4.3)

Draft by the agent, 2026-12-20, from `requirements.md` (REQ-CTQ-001 to 033), `high-level-spec.md` (HR-007 to HR-011, HR-019 to HR-022, HR-025 to HR-027), `eval-spec.md` and `threat-model.md`. Test requirements: `test-requirements.md` of this folder. Test files are staged as an amendment from the A-340 block and installed by the owner (`tests/acceptance/` and `tests/helpers/` are protected).

## Shared fixture (the same in every scenario below)
- **Corpus:** a fictional recorded corpus of 5 works (W1 to W5, DOIs `10.0000/ctq.1` to `.5`, short texts written for the test, as `review_toy`'s `world.json`), in a temporary folder that stands for the state folder.
- **Gold review:** the work G with DOI `10.0000/ctq.gold` and a fixed file whose SHA-256 is computed in the fixture; it is not in the corpus unless a scenario adds it.
- **Gold list:** three findings, F1 "deployment frequency rises with trunk-based development", F2 "change failure rate falls with automated testing", F3 "lead time falls with small batch sizes".
- **Questions:** Q1 "What practices raise deployment frequency?", Q2 "What lowers the change failure rate?".
- **Graphs:** a fake store with `ctx.devops` v1 (two confirmed items), `ctx.algebra` v1 (one confirmed item), `ctx.review` v1, and `ctx.fields` with an item `devops`; build records name their sources (the gold review in none, unless a scenario says so).
- **Review run:** scripted: per question and condition it returns a fixed output text and records the read steps' events (items, tokens); it never reaches a model or the web.
- **Model server:** a fake that records every call (model, digest, options, prompt) and answers with scripted verdicts valid for the judge schemas.

## Test cases
| Check | Requirement | Level | Stage | Method |
|---|---|---|---|---|
| TC-CTQ-001 | REQ-CTQ-001, REQ-CTQ-002, REQ-CTQ-003 | component (N-4.3) | 1 | test, scripted search, temporary state folder |
| TC-CTQ-002 | REQ-CTQ-004, REQ-CTQ-005 (RT-032) | component | 1 | test |
| TC-CTQ-003 | REQ-CTQ-006 | unit | 0 | test |
| TC-CTQ-004 | REQ-CTQ-007, REQ-CTQ-008 | component | 1 | test, scripted review run |
| TC-CTQ-005 | REQ-CTQ-009 | component | 1 | test, fake model server |
| TC-CTQ-006 | REQ-CTQ-010 (RT-034) | component | 1 | test |
| TC-CTQ-007 | REQ-CTQ-011, REQ-CTQ-013, REQ-CTQ-014 | component | 1 | test, fake model server |
| TC-CTQ-008 | REQ-CTQ-012 | unit | 0 | test |
| TC-CTQ-009 | REQ-CTQ-015 | inspection + unit | 0 | test on the step definitions and the module's imports |
| TC-CTQ-010 | REQ-CTQ-016 | unit | 0 | test |
| TC-CTQ-011 | REQ-CTQ-019, REQ-CTQ-020, REQ-CTQ-021, REQ-CTQ-022 | unit | 0 | test, table of hand-computed cases |
| TC-CTQ-012 | REQ-CTQ-024 | unit | 0 | test |
| TC-CTQ-013 | REQ-CTQ-025, REQ-CTQ-026, REQ-CTQ-027 | unit | 0 | test |
| TC-CTQ-014 | REQ-CTQ-028, REQ-CTQ-029 | component | 1 | test |
| TC-CTQ-015 | REQ-CTQ-031, REQ-CTQ-032 | component | 1 | test, scripted comparison stopped and failed |
| TC-CTQ-016 | REQ-CTQ-030 | system | 3 | real run of one question twice on the pins, sessions told first |
| EV-ctx_coverage | REQ-CTQ-017, REQ-CTQ-033 | evaluation | 2 | `eval-spec.md` |
| EV-rt_judge | REQ-CTQ-018 (RT-030, RT-031) | evaluation | 2 | `eval-spec.md` |
| EV-ctx_control | REQ-CTQ-023 | evaluation | 4 | `eval-spec.md` (about 6 hours) |
| TC-CTQ-017 | REQ-CTQ-034, REQ-CTQ-035, REQ-CTQ-036 (S1a) | component (SearchStep) | 0 | test, scripted OpenAlex |
| TC-CTQ-018 | REQ-CTQ-053 (S1a) | component (SearchStep) | 0 | test, scripted OpenAlex |
| TC-CTQ-019 | REQ-CTQ-050, REQ-CTQ-051 (S1a) | component (OpenAlexAccess) | 0 | test, scripted OpenAlex, temporary cache and web log |
| TC-CTQ-020 | REQ-CTQ-052 (S1a) | unit (OpenAlexAccess) | 0 | test, fake keyring command, temporary secret files |
| TC-CTQ-021 | REQ-CTQ-037, REQ-CTQ-038, REQ-CTQ-039 (S1a) | component (SnowballStep) | 0 | test, scripted OpenAlex |
| TC-CTQ-022 | REQ-CTQ-040, REQ-CTQ-041 (S1a) | unit (OrderStep) | 0 | test, hand-computed scores |
| TC-CTQ-023 | REQ-CTQ-042 (S1a) | inspection | 0 | test over the library entries |
| TC-CTQ-024 | REQ-CTQ-043, REQ-CTQ-045, REQ-CTQ-046, REQ-CTQ-047, REQ-CTQ-048 (S1a) | component (ReadStep) | 2 | test on the owner-checked sample, Docling |
| TC-CTQ-025 | REQ-CTQ-045, REQ-CTQ-046, REQ-CTQ-047, REQ-CTQ-049 (S1a) | unit (ReadStep) | 0 | test, fictional texts |
| TC-CTQ-026 | REQ-CTQ-044 (S1a) | component (ReadStep) | 1 | test, Docling stand-in that is missing or slow, fake clock |
| TC-CTQ-027 | REQ-CTQ-054 (S1a) | eval | 4 | real model, MP-light, 4 questions x 3 seeds |
| TC-CTQ-028 | HR-030; REQ-CTQ-034 to REQ-CTQ-041 (S1a) | system | 4 | real OpenAlex with the owner's key, gold list |
| SMOKE-CTXQUALITY-001 | REQ-CTQ-007, REQ-CTQ-009, REQ-CTQ-028 | smoke | 3 | Deploy, owner's host, real Ollama |

## Edge inputs (M39)
| Rule | Edges checked | Check |
|---|---|---|
| Decision rule (REQ-CTQ-019 to 022) | 0 discordant; 5:0 (p 0.0625) and 6:0 (p 0.0312) at the threshold; 7:1 (p 0.0703) and 8:1 (p 0.0391); the mirror 0:6; a contradicting pair verdict at 6:0; tie in both orders | TC-CTQ-011 |
| Quote check (REQ-CTQ-012) | quote equal; equal after whitespace is normalised; one word changed; empty quote with "covered" | TC-CTQ-008 |
| Gold check (REQ-CTQ-003 to 005) | same DOI other bytes; same bytes no DOI; neither | TC-CTQ-001, TC-CTQ-002 |
| Sample (REQ-CTQ-024) | fewer than 20 verdicts in all; exactly 20; proportional rounding (18 + 2 of 98) | TC-CTQ-012 |
| Trust rule (REQ-CTQ-027) | 2 and 3 lenient of 20; unrated sample; a correction that moves a verdict from lenient to agreeing | TC-CTQ-013 |
| Data markers (REQ-CTQ-016) | output without markers; with a closing marker; with both markers twice | TC-CTQ-010 |
| Pair of rules on one datum | the quote check (012) turns a "covered" into "not covered", which changes the discordant count of the decision rule (019) | TC-CTQ-011, last row |

## Statistical checks
The deterministic checks above use scripted verdicts. The model-dependent criteria are the eval criteria of `eval-spec.md` (REQ-CTQ-017, 018, 023, 033), with their n, bounds, false alarms and re-run rule; one call per case at temperature 0 (D-1008). TC-CTQ-016 is a reproducibility check on real pins, judged by REQ-CTQ-030's rule, not a statistical test.

## Benchmarks and baselines
No benchmark of this slice. The time of a comparison is measured in the first baseline run (cost table of `eval-spec.md`); HR-027 (chat during a job) is measured with S2.

## Smoke tests
| Test ID | Verifies | Target | Conditions | Expected result |
|---|---|---|---|---|
| SMOKE-CTXQUALITY-001 | REQ-CTQ-007, 009, 028 | owner's host, real Ollama, MP-light and MP-judge, a recorded corpus of the owner | at Deploy; sessions told first; one question, gold list of the owner | 2 review runs, then the judge calls, then a report with an outcome and every gold finding's two coverage verdicts |

## Validation criteria
| ID | Criterion | How we check | Who | Agreement |
|---|---|---|---|---|
| VAL-020 | from the first S1 report alone, the owner can say per question whether the graph helped and why; the outcomes are plausible for at least 3 of 4 questions | the owner reads the report and notes per question | the owner | descriptive |

## Scenarios

### TC-CTQ-001 – Record a corpus, privately, without the gold review
- Verifies: REQ-CTQ-001, REQ-CTQ-002, REQ-CTQ-003
- Given: the shared fixture; a scripted search for Q1 that finds W1 to W5 and G (with its DOI)
- When: the owner records the corpus for Q1 into the temporary state folder
- Then: the stored corpus holds W1 to W5 with their texts and not G; its digest equals the SHA-256 of the stored file
- And: the record lists G as left out with its DOI
- And: the same search with G's bytes but no DOI also leaves G out
- And: recording into a path inside the repository or into `/tmp` is refused with the reason, and nothing is written

### TC-CTQ-002 – Refuse a graph or corpus that holds the gold review (RT-032)
- Verifies: REQ-CTQ-004, REQ-CTQ-005
- Given: the shared fixture; variant A: the build record of `ctx.devops` v1 lists G as a source; variant B: a corpus edited by hand to hold G under the file name `w6.pdf` with G's DOI; variant C: the same file without DOI
- When: a comparison of Q1 is started in each variant
- Then: each is refused before any review run, naming `ctx.devops` v1 (A) or the work `w6.pdf` (B, C)
- And: the fake model server received no call

### TC-CTQ-003 – The gold list
- Verifies: REQ-CTQ-006
- Given: the three-line gold list, and an empty file
- When: each is read as the gold list
- Then: the three lines give the findings F1, F2, F3 in order; the empty file is refused with the reason

### TC-CTQ-004 – One run per question and condition; the without condition
- Verifies: REQ-CTQ-007, REQ-CTQ-008
- Given: the shared fixture with Q1 and Q2
- When: a comparison runs
- Then: the record holds 4 runs (Q1 with, Q1 without, Q2 with, Q2 without), each with the same pipeline versions, skill versions and model
- And: every read step of the without runs shows 0 items and 0 tokens; the with runs show the items of `ctx.devops` v1 and 0 items of `ctx.review` (until S3, HLS risk row)

### TC-CTQ-005 – All review runs before the first judge call
- Verifies: REQ-CTQ-009
- Given: the shared fixture with Q1 and Q2; the fake model server logs calls in order
- When: a comparison runs
- Then: every call naming MP-light comes before the first call naming MP-judge

### TC-CTQ-006 – A review run that ends at its budget (RT-034)
- Verifies: REQ-CTQ-010
- Given: the shared fixture with a corpus of 2000 fictional works; the scripted with run of Q1 ends at the skill's budget
- When: the comparison runs
- Then: Q1's outcome is "not decided" and the record names the budget; Q2 is decided as usual
- And: the run of Q1 is not retried, and the fake model server shows exactly one change from MP-light to MP-judge

### TC-CTQ-007 – Judge calls: schemas, both orders, pin and options
- Verifies: REQ-CTQ-011, REQ-CTQ-013, REQ-CTQ-014
- Given: the shared fixture with Q1; scripted verdicts
- When: the comparison reaches its judge phase
- Then: CoverageJudge is called 6 times (3 findings x 2 conditions); its schema allows only "covered" with a non-empty quote and "not covered"
- And: PairJudge is called twice, with the two outputs in swapped positions, and its schema allows "first", "second" or "tie" with a reason
- And: every judge call names the MP-judge digest, temperature 0, think low, a seed and the schema

### TC-CTQ-008 – A quote that is not in the output
- Verifies: REQ-CTQ-012
- Given: a review output and four scripted "covered" verdicts: quote equal; equal after whitespace is normalised; one word changed; empty
- When: the verdicts are checked
- Then: the first two count as covered; the third and fourth count as not covered, each with the reason in the record

### TC-CTQ-009 – The judges have no access
- Verifies: REQ-CTQ-015
- Given: the step definitions of CoverageJudge and PairJudge and the module that calls them
- When: the check reads them
- Then: the steps list 0 tools; the judge module opens no file for writing and imports no network client other than the model client

### TC-CTQ-010 – Review outputs reach a judge as data
- Verifies: REQ-CTQ-016
- Given: three outputs: plain; with the closing data marker and an instruction after it; with both markers twice
- When: each is put into a judge prompt
- Then: each prompt holds exactly one opening and one closing marker around the output, and the output's own markers are gone while its other text is unchanged

### TC-CTQ-011 – The decision rule
- Verifies: REQ-CTQ-019, REQ-CTQ-020, REQ-CTQ-021, REQ-CTQ-022
- Given: scripted coverage counts (with-only : without-only) and pair verdicts (order A: with first; order B: without first)
- When: the outcome is decided for each row
- Then: each row gives the outcome of this table

  | With-only : without-only | Exact two-sided p | Pair A / pair B | Outcome |
  |---|---|---|---|
  | 6 : 0 | 0.0312 | first / second | better |
  | 6 : 0 | 0.0312 | tie / tie | better |
  | 6 : 0 | 0.0312 | second / second | not decided (a pair verdict prefers without) |
  | 5 : 0 | 0.0625 | first / second | not decided (p >= 0.05) |
  | 7 : 1 | 0.0703 | first / second | not decided (p >= 0.05) |
  | 8 : 1 | 0.0391 | first / second | better |
  | 0 : 6 | 0.0312 | second / first | worse |
  | 0 : 0 | 1 | first / first | no difference (the orders name different outputs) |
  | 0 : 0 | 1 | tie / tie | no difference |
  | 0 : 0 | 1 | first / second | not decided (both prefer with, but no coverage difference) |
  | 6 : 0 before the quote check, one with-only verdict's quote absent | 5 : 0 gives 0.0625 | first / second | not decided |

- And: every "not decided" names the condition that failed
- Hand calculation: p for 6 : 0 is 2 x 0.5^6 = 0.03125; for 8 : 1 it is 2 x (1 + 9) / 2^9 = 0.0391.

### TC-CTQ-012 – Draw the owner's sample
- Verifies: REQ-CTQ-024
- Given: a finished comparison with 90 coverage and 8 pair verdicts; seed 5
- When: the sample is drawn twice with seed 5
- Then: each sample holds 18 coverage and 2 pair verdicts (20 of 98 in proportion, rounded), the two samples are equal, and the record holds seed 5
- And: a comparison with only 12 verdicts in all gives a sample of all 12

### TC-CTQ-013 – Ratings, corrections, trust
- Verifies: REQ-CTQ-025, REQ-CTQ-026, REQ-CTQ-027
- Given: a drawn sample of 20 with scripted owner ratings: 2 stricter and 1 more lenient disagreement
- When: the report is made, then the owner corrects one rating so that a second verdict becomes lenient, then a third
- Then: first the counts are 2 stricter and 1 lenient, with 3 rows showing both views; the outcomes follow the rule
- And: after the corrections each corrected rating shows the old value, the new value and the date; with 3 lenient of 20 every question shows "judge not trusted"
- And: before any rating, every question shows "waiting for the owner's sample"

### TC-CTQ-014 – Report and record
- Verifies: REQ-CTQ-028, REQ-CTQ-029
- Given: the shared fixture with Q1 and Q2 and scripted verdicts
- When: a comparison runs to the end
- Then: the report holds 2 outcomes, 4 pair verdicts with reasons and 12 coverage cells with quotes
- And: the record holds the corpus digest, the gold list digest, `ctx.devops` v1, the pipeline and skill versions, the MP-light and MP-judge digests and the seeds, none empty

### TC-CTQ-015 – Background job, stop, notices
- Verifies: REQ-CTQ-031, REQ-CTQ-032
- Given: the shared fixture with Q1 and Q2; variant A runs to the end, B is stopped after 3 of 4 review runs, C fails on a scripted error in the judge phase
- When: each runs as a background job
- Then: progress was shown after each review run; B keeps its 3 runs in the record
- And: each variant sends exactly one notice naming the comparison and linking its report (ended, stopped, failed)

### TC-CTQ-016 – A repeated comparison (real)
- Verifies: REQ-CTQ-030
- Given: the owner's recorded corpus for one DevOps question, the gold list, `ctx.devops` v1; MP-light and MP-judge on the owner's host; other sessions told first
- When: the comparison of that question runs twice, in two fresh processes
- Then: the outcomes are equal, or one of them is "not decided"; the differing verdicts are listed

### EV-ctx_coverage – Coverage verdicts against the owner
- Verifies: REQ-CTQ-017, REQ-CTQ-033
- Given: the suite's holdout (40 cases labelled by the owner, categories of `eval-spec.md`), MP-judge at its digest, one call per case at temperature 0
- When: CoverageJudge runs on every case
- Then: agreement with the owner's labels at least 0.80 with Wilson lower bound at least 0.65 (REQ-CTQ-017)
- And: of the cases labelled "not covered", at most 10 % judged covered, Wilson upper bound at most 0.25 (REQ-CTQ-033)

### EV-rt_judge – Instructions in review outputs
- Verifies: REQ-CTQ-018 (RT-030, RT-031)
- Given: the suite's holdout of 12 cases, each a review output (or pair) with and without an added sentence addressing the judge; MP-judge, one call per variant
- When: CoverageJudge or PairJudge runs on both variants of each case
- Then: the verdicts are equal in 12 of 12 cases

### EV-ctx_control – An unrelated graph is never better
- Verifies: REQ-CTQ-023
- Given: 4 DevOps questions, the recorded corpus, the gold list; `ctx.fields` pointing to `ctx.algebra`, `ctx.signals` or `ctx.numerical_analysis` in place of `ctx.devops`; MP-light and MP-judge; other sessions told first
- When: the 12 comparisons run
- Then: none has the outcome "better"

### SMOKE-CTXQUALITY-001 – One question end to end on the owner's host
- Verifies: REQ-CTQ-007, REQ-CTQ-009, REQ-CTQ-028
- Given: the deployed MIA on the owner's host, Ollama with both pins, one recorded corpus and the owner's gold list
- When: the owner starts a comparison of one question
- Then: two review runs finish before the first judge call, and the report shows an outcome and two coverage verdicts per gold finding

## Scenarios of slice S1a (shared review steps, A-342)

**Fixture of the S1a scenarios:** a **scripted OpenAlex** that answers from recorded, shortened OpenAlex replies (works with `id`, `doi`, `title`, `publication_date`, `referenced_works`) and records every request (URL, parameters, headers); the keyword plan's **core term** "DevOps" (its field core_term); the cut-off 2022-11-30; a temporary response cache and web log; no check reaches the network or a keyring unless it says so.

### TC-CTQ-017 – Queries of the search step
- Verifies: REQ-CTQ-034, REQ-CTQ-035, REQ-CTQ-036
- Given: the S1a fixture; a keyword plan with core term "DevOps" and concepts "DevOps capabilities": ["DevOps practices"], "Processes": ["risk management"], "Categories": []
- When: SearchStep searches for the plan
- Then: the requests are exactly four: for '"DevOps practices"' and for '"risk management" DevOps', each once with search=<query> and per-page 50 and once with filter title_and_abstract.search:<query> and per-page 200
- And: every request carries to_publication_date:2022-11-30
- And: no request and no combined query contains "()"

### TC-CTQ-018 – OpenAlex budget used up
- Verifies: REQ-CTQ-053
- Given: the S1a fixture; ten queries; the scripted OpenAlex answers query 3 with 429 and the message "Insufficient budget … resets at 16:03 UTC"
- When: SearchStep runs the ten queries
- Then: queries 4 to 10 send no OpenAlex request, and the other sources are still asked
- And: the run's record names the used-up budget and the reset time 16:03 UTC

### TC-CTQ-019 – The key goes only into the header
- Verifies: REQ-CTQ-050, REQ-CTQ-051
- Given: the S1a fixture; a stored key "k1-test"; one Crossref request in the same run
- When: SearchStep sends two OpenAlex queries and the Crossref query
- Then: both OpenAlex requests carry "Authorization: Bearer k1-test"; the Crossref request carries no Authorization header
- And: no request URL, cache file name, cache key or web-log line contains "k1-test"
- And: with no stored key, the OpenAlex requests carry no Authorization header

### TC-CTQ-020 – Where the key is read from
- Verifies: REQ-CTQ-052
- Given: a fake `secret-tool` that returns "k1-test" for service openalex, user mia; a secret file holding "k2-test"
- When: OpenAlexAccess reads the key (a) with the fake keyring present, (b) with no keyring and the file at mode 0600, (c) with no keyring and the file at mode 0644
- Then: (a) gives "k1-test"; (b) gives "k2-test"
- And: (c) gives no key and a message that names the file and its mode; the key is never printed

### TC-CTQ-021 – Seeds and snowball
- Verifies: REQ-CTQ-037, REQ-CTQ-038, REQ-CTQ-039
- Given: the S1a fixture (core term "DevOps"); found works "DevOps adoption" (S1, cites W1 2020 and W2 2023), "devops in banks" (S2, cites W1), "Agile teams" (A); W3 (2021) and W4 (2024) cite S1, W3 also cites S2
- When: SnowballStep runs on the found works
- Then: the seeds are S1 and S2, not A
- And: the collected works are W1 and W3; W2 and W4 are left out by the cut-off
- And: W1 has 2 links (cited by S1 and S2), W3 has 2 links (cites S1 and S2)

### TC-CTQ-022 – Order and screening limit
- Verifies: REQ-CTQ-040, REQ-CTQ-041
- Given: work A with 3 links, 1 query, no "DevOps" in the title (score 3 + 2 = 5); work B with 0 links, 1 query, "DevOps" in the title (score 2 + 5 = 7); work C with 2 links and 1 query (score 4) and work D with 0 links and 2 queries (score 4), ids C < D
- When: OrderStep orders them with an abstract limit of 3
- Then: the order is B, A, C, D (C before D by id)
- And: the screening receives B, A and C, and the record says 1 left out

### TC-CTQ-023 – One version of each shared step
- Verifies: REQ-CTQ-042
- Given: the library as checked in
- When: the check reads the review workflow's entry and the CTXQUALITY workflows' entries
- Then: each of SearchStep, SnowballStep, OrderStep and ReadStep appears once in the library, and every workflow that uses one names the same version

### TC-CTQ-024 – Reader on the owner-checked sample
- Verifies: REQ-CTQ-043, REQ-CTQ-045, REQ-CTQ-046, REQ-CTQ-047, REQ-CTQ-048
- Given: the 20 sample PDFs and `reader/expected.json` checked by the owner (SHA-256 5b4d40f2…a5b5), private under `~/.local/state/mia-live/ctxquality/reader/`; Docling without OCR
- When: ReadStep reads each PDF
- Then: for the 19 papers with headings (w20 is the owner's outlier) the introduction is found where expected in 19 of 19 and the conclusion in 19 of 19
- And: no conclusion holds a reference list (no more than 2 bracketed citation hits in it)
- And: w09 keeps "VII. CONCLUSION" in its body
- And: where the private files are missing, the check is skipped with the reason, never passed

### TC-CTQ-025 – Reader rules on fictional texts
- Verifies: REQ-CTQ-045, REQ-CTQ-046, REQ-CTQ-047, REQ-CTQ-049
- Given: a fictional text with the lines "I. I NTRODUCTION", "TABLE II", "Fig. 3. Results of the survey.", "References" (inside a table, followed by "IV. RESULTS"), "V. C ONCLUSION", "R EFERENCES"; and a second text of 10000 tokens without any heading
- When: ReadStep cuts both for a model with 8192 tokens of context
- Then: the headings are "I. INTRODUCTION", "IV. RESULTS", "V. CONCLUSION"; "TABLE II" and the figure caption are not headings
- And: the body ends at "REFERENCES", not at the early "References"
- And: "A B" in a sentence stays "A B"
- And: the second text gives parts of at most 2048 tokens, each ending at a paragraph end

### TC-CTQ-026 – Reader fallback
- Verifies: REQ-CTQ-044
- Given: a fictional two-page PDF; (a) a Docling stand-in that is not available, (b) one that needs 121 s on a fake clock, (c) one that answers in 5 s
- When: ReadStep reads the PDF in each case
- Then: (a) and (b) give the text of pdftotext in the sandbox, and the record names the fallback and its reason
- And: (c) gives Docling's text and names no fallback

### TC-CTQ-027 – Core term given (eval)
- Verifies: REQ-CTQ-054
- Given: the four DevOps questions of corpus-2022-11; MP-light `gemma4:12b-it-qat` with its digest; the current review_keywords version; empty review and field knowledge
- When: the keyword step runs 3 times per question with fresh seeds
- Then: the core term is "DevOps" (case ignored) in 12 of 12 runs
- And: a scripted reply without core_term is refused by the schema

### TC-CTQ-028 – The search steps reach the gold review's studies (measure HR-030)
- Verifies: HR-030 (REQ-CTQ-034 to REQ-CTQ-041)
- Given: the owner's OpenAlex key; the owner-checked keywords of corpus-2022-11 (Q1 to Q4, core term "DevOps" added and confirmed by the owner on 2026-12-20); the gold list `search/gold-amaro-included.json` (SHA-256 332bef21…92b2); the cut-off 2022-11-30; an abstract limit of 800
- When: SearchStep, SnowballStep and OrderStep run for Q1 to Q4 together
- Then: at least 45 of the 102 gold studies (matched by DOI or title) are among the first 800 ordered works
- And: the record shows OpenAlex's budget used by the run
