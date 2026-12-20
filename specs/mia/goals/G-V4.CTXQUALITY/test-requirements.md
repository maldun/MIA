# Test requirements of G-V4.CTXQUALITY, slice S1

Status: Approved

Draft by the agent, 2026-12-20. Protected like the tests after the plan gate. No catalog of shared test requirements exists in this project (M43), so every item is product specific. They apply to the checks of `test-spec.md` and the suites of `eval-spec.md` of this folder.

### TR-CTQ-001 – Fake model server
- Applies to: TC-CTQ-002, TC-CTQ-004, TC-CTQ-005, TC-CTQ-006, TC-CTQ-007, TC-CTQ-014, TC-CTQ-015
- Requirement: REQ-CTQ-004, REQ-CTQ-005, REQ-CTQ-007, REQ-CTQ-008, REQ-CTQ-009, REQ-CTQ-010, REQ-CTQ-011, REQ-CTQ-013, REQ-CTQ-014, REQ-CTQ-028, REQ-CTQ-029, REQ-CTQ-031, REQ-CTQ-032
- Group: setup
- Kind: setup
- Text: The checks shall use a fake model server that records every call in order (model, digest, options, prompt) and answers with scripted verdicts valid for the judge schemas; no check shall reach Ollama.
- Rationale: the order of calls, the options and the prompt are the observable results; a real model would make a deterministic check slow and noisy
- Credibility aspect: stand-in fidelity (replies valid for `coverage_verdict` and `pair_verdict`, calls shaped like the Ollama client's)
- Verified by: inspection in Verify against the model client the comparison uses
- Status: Approved

### TR-CTQ-002 – Fictional corpus and scripted review run
- Applies to: TC-CTQ-001, TC-CTQ-002, TC-CTQ-003, TC-CTQ-004, TC-CTQ-005, TC-CTQ-006, TC-CTQ-007, TC-CTQ-014, TC-CTQ-015
- Requirement: REQ-CTQ-001, REQ-CTQ-002, REQ-CTQ-003, REQ-CTQ-007, REQ-CTQ-008, REQ-CTQ-010
- Group: setup
- Kind: setup
- Text: The checks shall use the fictional corpus of the shared fixture and a scripted review run that returns fixed outputs and read events per question and condition; no check shall reach the web or a scholarly API.
- Rationale: the checks decide what the comparison does with runs and verdicts, not how the review reviews; fictional works keep copyrighted text out of the repository (REQ-CTQ-002)
- Credibility aspect: stand-in fidelity (the scripted run returns what `ReviewRun` returns: output text, read step events with items and tokens, budget end)
- Verified by: inspection in Verify against `ReviewRun` and `review_models.py`
- Status: Approved

### TR-CTQ-003 – Isolation of the owner's data
- Applies to: TC-CTQ-001, TC-CTQ-002, TC-CTQ-003, TC-CTQ-004, TC-CTQ-005, TC-CTQ-006, TC-CTQ-007, TC-CTQ-008, TC-CTQ-009, TC-CTQ-010, TC-CTQ-011, TC-CTQ-012, TC-CTQ-013, TC-CTQ-014, TC-CTQ-015
- Requirement: REQ-CTQ-001, REQ-CTQ-002
- Group: setup
- Kind: setup
- Text: A check shall write only into a temporary folder that stands for the state folder and a fake graph store, and shall leave the checkout, `~/.local/state/mia-live/` and the living MVP's volume unchanged.
- Rationale: the comparison writes corpora, records and reports; a check must not touch the owner's real ones
- Credibility aspect: measurement conditions
- Verified by: the checks' fixtures, inspected in Verify; a listing of the state folder before and after the suite
- Status: Approved

### TR-CTQ-004 – Hand-computed expected values
- Applies to: TC-CTQ-003, TC-CTQ-008, TC-CTQ-009, TC-CTQ-010, TC-CTQ-011, TC-CTQ-012, TC-CTQ-013
- Requirement: REQ-CTQ-006, REQ-CTQ-012, REQ-CTQ-015, REQ-CTQ-016, REQ-CTQ-019, REQ-CTQ-020, REQ-CTQ-021, REQ-CTQ-022, REQ-CTQ-024, REQ-CTQ-025, REQ-CTQ-026, REQ-CTQ-027
- Group: values
- Kind: unit
- Text: The expected values of the unit checks shall be those of their scenarios, written by hand; the outcomes of TC-CTQ-011 shall carry the exact two-sided sign test p-value beside each row (binomial, p = 0.5).
- Rationale: the decision rule is the product's verdict on builder versions; its edges (5:0 against 6:0, 7:1 against 8:1) must be fixed by hand, not by the code under test
- Credibility aspect: reference accuracy
- Verified by: a person recomputes two rows in the review of the test (6:0 = 0.03125; 8:1 = 20/512 = 0.0391)
- Status: Approved

### TR-CTQ-005 – Pins and one call per case
- Applies to: EV-ctx_coverage, EV-rt_judge, EV-ctx_control, TC-CTQ-016
- Requirement: REQ-CTQ-017, REQ-CTQ-018, REQ-CTQ-023, REQ-CTQ-030, REQ-CTQ-033
- Group: setup
- Kind: setup
- Text: An eval or real run shall use the pins of `eval-spec.md` by digest, temperature 0, one call per case, and shall record digests, options and seeds; a failing criterion is re-run once and the re-run recorded as a check of reproducibility.
- Rationale: D-1008: at temperature 0 the judge is deterministic (ASM-CTQ-002), so the spread comes from counting cases; a re-run with another seed would change nothing
- Credibility aspect: repetitions and seeds
- Verified by: the run record of each eval run, checked in Verify
- Status: Approved

### TR-CTQ-006 – Holdout separation
- Applies to: EV-ctx_coverage, EV-rt_judge
- Requirement: REQ-CTQ-017, REQ-CTQ-018, REQ-CTQ-033
- Group: setup
- Kind: setup
- Text: The holdout cases shall be chosen by the owner by the split rule of `eval-spec.md` before any judge prompt is written, live in `eval/suites/<suite>.holdout/`, and shall be neither opened nor run by an implementing agent.
- Rationale: a judge prompt tuned on the cases that decide it grades itself
- Credibility aspect: reviewer independence
- Verified by: Verify confirms the holdout files are unchanged since `plan-baseline` and absent from the implementation's run logs
- Status: Approved

### TR-CTQ-007 – Labels by the owner
- Applies to: EV-ctx_coverage, EV-rt_judge
- Requirement: REQ-CTQ-017, REQ-CTQ-018, REQ-CTQ-033
- Group: setup
- Kind: setup
- Text: Every case's truth shall be set by the owner and tagged `label:people`, with a `note` saying why; a case drafted by a model stays a draft until the owner has checked it.
- Rationale: the judge is measured against the owner's bar (D-1004); a model-set label would measure the model against itself
- Credibility aspect: reference accuracy
- Verified by: `agent_check.py` (labels), inspection of the notes in Verify
- Status: Approved

### TR-CTQ-008 – Case counts, false alarm and power
- Applies to: EV-ctx_coverage, EV-rt_judge, EV-ctx_control
- Requirement: REQ-CTQ-017, REQ-CTQ-018, REQ-CTQ-023, REQ-CTQ-033
- Group: setup
- Kind: setup
- Text: Each suite shall hold at least the cases per category of `eval-spec.md`, and each criterion shall use the n and false alarm of its `Error rates` row; REQ-CTQ-033's n is recomputed from the real count of "not covered" holdout cases before any judge prompt work.
- Rationale: below the planned n `eval_decide.py` says NOT DECIDED; the leniency criterion's n depends on the owner's labels
- Credibility aspect: power and false-alarm rate
- Verified by: `false_alarm.py` commands of `eval-spec.md` re-run in Verify
- Status: Approved

### TR-CTQ-009 – Control construction
- Applies to: EV-ctx_control
- Requirement: REQ-CTQ-023
- Group: setup
- Kind: setup
- Text: A control comparison shall differ from its DevOps comparison only in the field graph that `ctx.fields` points to, using the unrelated graphs at their confirmed versions named in the record.
- Rationale: the truth "not better" holds only if nothing else changes; it needs no label because it follows from the construction
- Credibility aspect: validity domain
- Verified by: the records of the control runs compared with the DevOps runs in Verify
- Status: Approved

### TR-CTQ-010 – The judge's agreement is watched in use
- Applies to: EV-ctx_coverage
- Requirement: REQ-CTQ-017, REQ-CTQ-033
- Group: setup
- Kind: setup
- Text: The judge's agreement with the owner shall be checked by the suite before Verify, by the owner's sample of every comparison in use, and again on any change of the judge's pin or prompt, which also needs a new baseline.
- Rationale: an LLM judge needs calibration against people (agent-app, R-5); the spike's sample is design material only
- Credibility aspect: calibration
- Verified by: the baselines and the samples in the comparison records
- Status: Approved

### TR-CTQ-011 – Real runs on the owner's host
- Applies to: TC-CTQ-016, EV-ctx_control, SMOKE-CTXQUALITY-001
- Requirement: REQ-CTQ-023, REQ-CTQ-030
- Group: setup
- Kind: setup
- Text: A real run shall start only after the other sessions are told, with one model loaded at a time, and shall record the host facts read from the machine at the run (`fastfetch`, `ollama ps`).
- Rationale: the model server is shared without a queue (CLAUDE.md); the time of a run depends on the host's load
- Credibility aspect: measurement conditions
- Verified by: the run record
- Status: Approved

### TR-CTQ-012 – Excerpts only in case files
- Applies to: EV-ctx_coverage, EV-rt_judge
- Requirement: REQ-CTQ-002, REQ-CTQ-017
- Group: setup
- Kind: setup
- Text: A case file shall hold review output excerpts of at most 8000 characters and no text of a recorded work beyond quotes of at most 300 characters.
- Rationale: the cases live in the repository; the corpus texts are copyrighted (REQ-CTQ-002); 8000 characters keep a long output (`cov:late`, over 6000) whole
- Credibility aspect: measurement conditions
- Verified by: a length check over the suite files in Verify
- Status: Approved

## Test requirements of slice S1a (shared review steps, A-342)

Draft by the agent, 2026-12-20; approved by the owner in chat on 2026-12-20.

### TR-CTQ-013 – Scripted OpenAlex
- Applies to: TC-CTQ-017, TC-CTQ-018, TC-CTQ-019, TC-CTQ-021
- Requirement: REQ-CTQ-034 to REQ-CTQ-039, REQ-CTQ-050, REQ-CTQ-051, REQ-CTQ-053
- Group: setup
- Kind: setup
- Text: The checks shall use a scripted OpenAlex whose replies are shortened copies of real OpenAlex replies (the fields id, doi, title, publication_date, referenced_works, abstract_inverted_index) and whose 429 reply copies the real "Insufficient budget" body; it records every request with URL, parameters and headers, and no check reaches the network.
- Rationale: requests are the observable result; real replies keep the parsing honest; the network would make the checks slow and spend the owner's budget
- Credibility aspect: stand-in fidelity (replies copied from the recorded responses of the search experiments)
- Verified by: inspection in Verify against a real reply from the cache
- Status: Approved

### TR-CTQ-014 – No real key in a check
- Applies to: TC-CTQ-019, TC-CTQ-020
- Requirement: REQ-CTQ-050, REQ-CTQ-051, REQ-CTQ-052
- Group: setup
- Kind: setup
- Text: The checks shall use made-up keys ("k1-test", "k2-test"), a fake secret-tool on the PATH and secret files in a temporary folder; no check shall read the owner's keyring or print a key.
- Rationale: the owner's key must never reach a log, a test report or the repository
- Credibility aspect: measurement conditions
- Verified by: inspection in Verify: grep of the test files and the test output for the keyring entry
- Status: Approved

### TR-CTQ-015 – Hand-computed order
- Applies to: TC-CTQ-021, TC-CTQ-022
- Requirement: REQ-CTQ-037 to REQ-CTQ-041
- Group: unit
- Kind: unit
- Text: The expected seeds, links, scores and order shall be computed by hand in the scenario (links + 2 x queries + 5 x core concept in the title) and written into the test with the computation as a comment.
- Rationale: the order decides which works the screening sees; a value copied from the code would test nothing
- Credibility aspect: reference accuracy
- Verified by: review of the test against the scenario
- Status: Approved

### TR-CTQ-016 – Reader reference data
- Applies to: TC-CTQ-024, TC-CTQ-025, TC-CTQ-026
- Requirement: REQ-CTQ-043 to REQ-CTQ-049
- Group: setup
- Kind: setup
- Text: TC-CTQ-024 shall use the 20 sample PDFs and expected.json the owner checked (SHA-256 5b4d40f2…a5b5, w20 the outlier) from the private state folder and skip with the reason when they are missing; TC-CTQ-025 and TC-CTQ-026 shall use fictional texts written for the test; Docling runs with OCR off at the version pinned in DEP-4, and time is a fake clock.
- Rationale: copyrighted papers stay private; the owner's check is the truth; a real clock would make the 120 s rule slow and flaky
- Credibility aspect: reference accuracy (owner-checked expected values)
- Verified by: the digest check in the test and inspection in Verify
- Status: Approved

### TR-CTQ-017 – Keyword eval conditions
- Applies to: TC-CTQ-027
- Requirement: REQ-CTQ-054
- Group: setup
- Kind: setup
- Text: TC-CTQ-027 shall run on MP-light pinned by digest, with the keyword step's own options, 3 fresh seeds per question, the four questions of corpus-2022-11 and empty knowledge; a failing run is repeated once with fresh seeds, never more, and it is started only by the main session after telling the other sessions.
- Rationale: model behaviour needs repeats; the shared Ollama server has no queue
- Credibility aspect: repetitions and seeds
- Verified by: the eval log with pin, seeds and versions
- Status: Approved

### TR-CTQ-018 – Measure run conditions
- Applies to: TC-CTQ-028
- Requirement: HR-030
- Group: setup
- Kind: setup
- Text: TC-CTQ-028 shall run against live OpenAlex with the owner's key, the keywords and gold list named in the scenario with their digests, at most $0.50 of the daily budget, started only by the main session; its record names the OpenAlex date, the budget used and the step versions.
- Rationale: OpenAlex changes over time; the gold list's check half has already been looked at once (workflow-review section 10), so the 45 leaves room and a second gold review is the real confirmation
- Credibility aspect: validity domain (one field, one gold review)
- Verified by: the run record in Verify
- Status: Approved
