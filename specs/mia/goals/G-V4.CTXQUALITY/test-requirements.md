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

### TR-CTQ-019 – Exact values of the S1b checks
- Applies to: TC-API-104, TC-API-105, TC-GA-214, TC-GA-215
- Requirement: REQ-API-105, REQ-API-107, REQ-API-111, REQ-API-112, REQ-GA-215, REQ-GA-217, REQ-GA-219
- Group: unit
- Kind: unit
- Text: The checks shall compare counts, lengths, statuses and error codes exactly, and pixel moves within ±2 px; a shortened label has at most the limit's number of characters, the ellipsis (one character, "…") included, so a 60-character name at limit 50 is 49 characters and the ellipsis.
- Rationale: the expected values are hand counts in the scenarios (49 + 1 = 50; 64 allowed and 65 refused), not read back from the product
- Credibility aspect: reference accuracyy
- Verified by: review of the scenarios, and recomputing three values by hand in Verify
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-020 – The real backend on a throw-away store
- Applies to: TC-API-104, TC-API-105, TC-GA-215, TC-GA-216
- Requirement: REQ-API-105, REQ-API-106, REQ-API-108, REQ-API-110
- Group: setup
- Kind: setup
- Text: These checks shall run the real backend (IF-104 v4) on a throw-away files store that each check builds from the fixture and deletes after it, logged in through `/api/login` with the accounts `owner` and `guest`; they shall never touch the living MVP's store, and the race of REQ-API-106 shall use two requests started together.
- Rationale: a create that overwrites or races must show in a real store; the owner's `tester1` and the MVP volume stay as they are (the lesson of the smoke that wrote into the store directly)
- Credibility aspect: measurement conditions
- Verified by: inspection: the store path is a temporary folder; no check opens the MVP's state folder
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-021 – The page on the IF-104 v4 mock
- Applies to: TC-GA-213, TC-GA-214
- Requirement: REQ-GA-212, REQ-GA-213, REQ-GA-214, REQ-GA-223, REQ-GA-215
- Group: setup
- Kind: setup
- Text: These checks shall run the real page modules of `graph_app/` under `node --test` on the fake DOM against the protected JS mock of IF-104 v4, only through its routes, and shall count only while the v4 contract suite passes on that mock, including golden examples for the create route (200, 409 `graph_exists`, 422 `invalid`, 422 `rules_broken`) and the `limits` key of route 1.
- Rationale: the mock is only as good as its contract suite (decomposition rule); TR-EDIT-004 states it for v3
- Credibility aspect: stand-in fidelity
- Verified by: the IF-104 v4 contract suite on both sides
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-022 – The real page in Firefox
- Applies to: TC-GA-213 (its Firefox case, A-412), TC-GA-215, TC-GA-216
- Requirement: REQ-GA-212, REQ-GA-213, REQ-GA-214, REQ-GA-219, REQ-GA-220, REQ-GA-221, REQ-GA-222
- Group: setup
- Kind: setup
- Text: These checks shall run the product's page in headless Firefox through Playwright 1.64.1 with device scale 1 and locale en-US, TC-GA-215 at 1500 × 900 px as TR-EDIT-005 and TC-GA-213 and TC-GA-216 at 1280 × 800 px as TC-GA-033; the Shift key is held with the keyboard's down and up around the mouse drag, and every wait is on page state, never on a fixed sleep.
- Rationale: the same pages and sizes as the checks these replace (TC-GA-054 at 1500 px, TC-GA-033 at 1280 px), so a change of result comes from the change, not the setup
- Credibility aspect: measurement conditions
- Verified by: inspection: no `wait_for_timeout`; the viewport lines in the files
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-023 – The options on the real path
- Applies to: TC-API-105, TC-CTQ-026
- Requirement: REQ-API-111, REQ-API-112, REQ-CTQ-055, REQ-CTQ-056
- Group: setup
- Kind: setup
- Text: TC-API-105 and TC-CTQ-026 shall give the options only through a `setup_cfg.json` file that the backend's configuration loader reads, and shall not pass them as an argument or a settings dictionary of a function.
- Rationale: FB-025: REQ-CGB-022 held only through a settings dictionary that nothing in the running app fills; a check that sets the value the way the test seam does cannot find that
- Credibility aspect: validity domain
- Verified by: inspection: the test writes a file and starts the backend through its normal entry
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-024 – Each check can fail
- Applies to: TC-API-104, TC-GA-213, TC-GA-214, TC-GA-215, TC-GA-216
- Requirement: REQ-API-106, REQ-GA-215, REQ-GA-216, REQ-GA-220, REQ-GA-222
- Group: setup
- Kind: setup
- Text: Each check shall be shown to fail on a wrong stand-in: a create that saves a new version over an existing graph (TC-API-104), a label that shows the ID (TC-GA-214), a label that joins the state to the category (TC-GA-214), a page that connects on a plain drag (TC-GA-215) and a page that still draws the EDIT line (TC-GA-216).
- Rationale: a check that cannot fail proves nothing (M41); the five are the ways the feedback items went wrong
- Credibility aspect: stand-in fidelity
- Verified by: the negative controls are run once in the red run and listed in the red-test record
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-025 – Protected material and the other goals' checks
- Applies to: TC-GA-215, TC-GA-216
- Requirement: REQ-GA-220, REQ-GA-222
- Group: setup
- Kind: setup
- Text: TC-GA-215 shall replace the drag part of TC-GA-054 and TC-GA-216 the EDIT and REPLAY part of TC-GA-033 only through an approved amendment; the other parts of both checks stay as they are, and the page suites of VIEW, EDIT, EDITPLUS, REPLAY, CONTEXT and BUILDER shall all run in the red run, the ones that go red for a reason other than S1b's unbuilt work listed with their goal.
- Rationale: lesson G-V4.EDITPLUS (2026-12-11): a change in one goal broke another goal's protected check, found only at implementation; hits so far are in `s1b-plan-notes.md`
- Credibility aspect: validity domain
- Verified by: the amendment record and the red-run list in Verify
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (S1b); Draft for the owner's review

### TR-CTQ-026 – The IF-104 v4 contract suite on every side
- Applies to: TC-IF-104-36, TC-IF-104-37, TC-IF-104-38
- Requirement: REQ-API-105, REQ-API-106, REQ-API-107, REQ-API-108, REQ-API-110, REQ-API-112
- Group: setup
- Kind: setup
- Text: Each case shall run on the v4 mock, on the real provider over HTTP on the file store and on a throw-away PostgreSQL 16 database, as TR-EDIT-003 states for v3; the mock counts only while the real variants are green, and the real variants shall fail with the missing route (405) or the missing key before the backend is built.
- Rationale: the mock is only as good as its contract suite (decomposition rule); the page checks of TR-CTQ-021 rest on it
- Credibility aspect: stand-in fidelity
- Verified by: the three variants of each case in the red run and in Verify
- Status: Approved
- History: G-V4.CTXQUALITY Plan, 2026-12-29, new (A-400); Draft for the owner's review

### TR-CTQ-028 – Fake persona model server
- Applies to: TC-CTQ-030, TC-CTQ-031, TC-CTQ-032, EV-persona_shows
- Requirement: REQ-CTQ-062, REQ-CTQ-063, REQ-CTQ-064
- Group: setup
- Kind: setup
- Text: The checks shall use the fake model server of TR-CTQ-001 extended with scripted persona answers per case and arm, and scripted shows and pair verdicts; no check shall reach Ollama.
- Rationale: the decision, the resume and the quote rule are observable on scripted answers; a real model would make them slow and noisy
- Credibility aspect: stand-in fidelity (the scripted replies are valid for the shows and pair schemas)
- Verified by: inspection in Verify against the judge schemas
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-03, new (agent); Draft for the owner's review

### TR-CTQ-029 – Fictional sources and a fake fetch
- Applies to: TC-CTQ-029, TC-CTQ-033
- Requirement: REQ-CTQ-057, REQ-CTQ-058, REQ-CTQ-059
- Group: setup
- Kind: setup
- Text: The checks shall use fictional pages, one with an instruction inside, and a fake fetch function that records every requested address; no check shall reach the web, and no copyrighted text shall be in the repository.
- Rationale: REQ-CTQ-002 and REQ-CTQ-057: the checks decide what the recorder does with a page, not what a site serves
- Credibility aspect: stand-in fidelity (the fake returns status, body and headers as the real fetch does)
- Verified by: inspection in Verify against the recorder's fetch
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-03, new (agent); Draft for the owner's review

### TR-CTQ-030 – Fake clock
- Applies to: TC-CTQ-032
- Requirement: REQ-CTQ-065
- Group: setup
- Kind: setup
- Text: The pause check shall use a fake clock that counts the requested sleeps and waits for none of them.
- Rationale: a real 60 s pause would make the check slow and timing dependent
- Credibility aspect: stand-in fidelity
- Verified by: inspection in Verify
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-03, new (agent); Draft for the owner's review

### TR-CTQ-031 – Isolated state folder
- Applies to: TC-CTQ-029, TC-CTQ-032, TC-CTQ-033
- Requirement: REQ-CTQ-057, REQ-CTQ-064
- Group: setup
- Kind: setup
- Text: Every check shall use a throw-away state folder and shall leave the owner's `~/.local/state/mia-live/` untouched.
- Rationale: the recorder and the checkpoint write files; the owner's recorded sources must not be overwritten (TR-CTQ-003 for S1)
- Credibility aspect: measurement conditions
- Verified by: inspection in Verify: the owner's folder has the same listing and digests before and after the run
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-03, new (agent); Draft for the owner's review

### TR-CTQ-032 – Ability to fail
- Applies to: TC-CTQ-030, TC-CTQ-032, TC-CTQ-033
- Requirement: REQ-CTQ-060, REQ-CTQ-062, REQ-CTQ-064
- Group: setup
- Kind: setup
- Text: Each check shall be shown able to fail with planted defects: an unrelated graph counted as better; a resume that repeats a finished run or ignores a changed case; a proposed entry in a prompt.
- Rationale: a check that cannot fail proves nothing
- Credibility aspect: reviewer independence
- Verified by: tools/plant_defects.py style run in Verify, three planted defects, each caught
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-03, new (agent); Draft for the owner's review

### TR-CTQ-033 – No holdout material in the repository checks
- Applies to: TC-CTQ-034
- Requirement: REQ-CTQ-061
- Group: setup
- Kind: setup
- Text: The case checks shall use fictional cases only and shall not read any folder of `eval/suites/` ending in `.holdout`.
- Rationale: the holdout is the owner's and stays unseen by the agent
- Credibility aspect: measurement conditions
- Verified by: inspection in Verify: no read of a holdout path in the test code
- Status: Draft
- History: G-V4.CTXQUALITY Plan, A-415 / D-1096, 2027-01-03, new (agent); Draft for the owner's review
