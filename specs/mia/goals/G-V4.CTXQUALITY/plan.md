# Plan of G-V4.CTXQUALITY

Line of work: branch `goal/v4.ctxquality`, worktree `.claude/worktrees/goal-v4-ctxquality`. Slices: S1a (shared review steps, A-342, D-1017), then S1 (review comparison), S2, S3. This file holds S1a; S1's tasks follow when S1a is merged into the line of work.

Draft by the agent, 2026-12-20; S1a approved by the owner (Stefan Reiterer) in chat on 2026-12-20.

## Slice S1a: shared review steps

Requirements REQ-CTQ-034 to REQ-CTQ-054 (approved, open: D-1018), measure HR-030, red tests `tests/acceptance/test_review_search_steps.py`, `test_read_step.py`, `test_review_core_term_and_measure.py` (commit 3d68a6da). Each task is test first, implemented by `mia-implementer` (Sonnet) with a full brief, reviewed and committed by the main session. Model runs and live OpenAlex only by the main session after `ListAgents`.

| Task | What | Requirements | Green when | Files it may touch | Depends on |
|---|---|---|---|---|---|
| T-S1a-01 | OpenAlex access: key from the keyring or a 0600 secret file; sent as a header on OpenAlex requests only; never in URLs, cache keys or the web log; no retry on a used-up daily budget, the reset time kept for the record | REQ-CTQ-050, 051, 052, 053 (budget detection part) | TC-CTQ-020 green; own unit tests of the header, the log and the budget answer green; `tests/test_scholar*.py` still green (TC-CTQ-019 turns green with T-S1a-02, it runs through SearchStep) | `openalex_access.py`, `scholar.py` (ApiHttp, OpenAlexClient) | – |
| T-S1a-02 | Search step: queries with the core term, two OpenAlex searches per query, empty concepts left out (also in `review_stages.build_queries`), stop at a used-up budget | REQ-CTQ-034, 035, 036, 053 | TC-CTQ-017, TC-CTQ-018, TC-CTQ-019 green; the review's existing tests green | `extensions/review/review_steps.py`, `extensions/review/review_stages.py` | T-S1a-01 |
| T-S1a-03 | Snowball and order: seeds by the core term, references and citing works by the cut-off, links; the score order and the abstract limit; `collect` = search + snowball + order | REQ-CTQ-037 to 041 | TC-CTQ-021, TC-CTQ-022 green | `extensions/review/review_steps.py` | T-S1a-02 |
| T-S1a-04 | Reader: Docling (OCR off) through the docling-serve container of DEP-4, pdftotext in the wall as fallback (missing or over 120 s), reader B's rules (small caps, headings, body end with the guard, conclusion), parts of a quarter of the context | REQ-CTQ-043 to 049 | TC-CTQ-025, TC-CTQ-026 green; TC-CTQ-024 green on the owner's host with Docling (19 of 19, 19 of 19) | `paper_reader.py`, `pdf_text.py` (only to reuse the wall), `fulltext.py` (call the reader) | – (Docling image: the owner pulls it) |
| T-S1a-05 | Core term in the keyword step: schema field `core_term` (required), prompt line, `review_models.plan_keyword_plan`; bump review_keywords and its pipeline | REQ-CTQ-054 | TC-CTQ-027 (schema) green; real part run by the main session afterwards | `library/nodes/view.review_keywords/4.json`, `library/pipelines/review.keywords/4.json`, `skills/review_keywords.md`, `extensions/review/review_models.py` | – |
| T-S1a-06 | Library entries and wiring: `code.review_search`, `code.review_snowball`, `code.review_order`, `code.read_paper` as library nodes; the review workflow and the CTXQUALITY corpus recording use them with one version; REQ-WFM-018's report names the new flow (TC-WFM-018 re-verified) | REQ-CTQ-042, REQ-WFM-018 | TC-CTQ-023 green; the review's tests and TC-WFM-018 green | `library/nodes/code.*`, `library/pipelines/review.*`, `library/pipelines/ctxquality.*`, `extensions/review/*`, a new top-level step module (the step code moves there; `extensions/review/review_steps.py` re-exports it), `paper_reader.py`, one merge entry each in `common_operations.py` and `core.py` (owner, 2026-12-20: steps at top level, the review calls them directly) | T-S1a-03, 04, 05 |
| T-S1a-07 | Deploy and measure: the key as a podman secret (`/run/secrets/openalex_key`) and the docling-serve image in the setup; then the main session runs TC-CTQ-027 (MP-light) and TC-CTQ-028 (live OpenAlex, at most $0.50) | HR-030, REQ-CTQ-052, 054 | TC-CTQ-027 12 of 12; TC-CTQ-028 at least 45 of 102 | setup scripts, `setup_cfg.example.json` (no secret in it) | T-S1a-06 |

Order: 01 → 02 → 03; 04 and 05 in parallel with them; 06 after 03, 04, 05; 07 last.

**Demonstrator after S1a:** a live review on a DevOps question finds and orders the field's studies (about half of amaro's within the screening limit instead of about one in ten), reads their PDFs with correct introduction and conclusion, and names a used-up OpenAlex budget in its report.

**Needs from the owner:** approval of this task cut; pulling the docling-serve image pinned in DEP-4 (podman, before T-S1a-04's host check); the podman secret with the OpenAlex key (T-S1a-07).

## Slice S1b: app and API (FB-024, FB-027, FB-029, FB-031; draft by the agent, 2026-12-29)

Requirements REQ-API-105 to 112, REQ-GA-212 to 223, REQ-CTQ-055, 056 (reviewed, Status for the owner); checks TC-API-104, 105, TC-GA-213 to 216, TC-IF-104-36 to 38; test requirements TR-CTQ-019 to 026. Decisions D-1080 to D-1083; notes `s1b-plan-notes.md`. Each task is test first by `mia-implementer` with a full brief, reviewed and committed by the main session; no model runs.

**Amendments first (the owner installs; nothing is installed yet):** A-400 (IF-104 v4, mocks, contract suites), A-401 (Shift-drag, REQ-GA-059 superseded), A-402 (later lines, REQ-GA-013 superseded), A-403 (labels, TC-GA-048), A-404 (TLS: creating a graph), A-405 (TLS: FR-153 source layer, built in S3), A-406 (red tests of S1b), A-407 (Docling time option, `test_read_step.py`; to draft). A-400 to A-403 are joint at G-V4 (IF-104 frozen, D-368).

| Task | What | Requirements | Green when | Files it may touch | Depends on |
|---|---|---|---|---|---|
| T-S1b-01 | Named constants of the search and reading steps in `review_constants.py` (structure only, own commit); no behaviour change | owner's rule of 2026-12-29 | the review's and reader's existing tests green, unchanged | `review_constants.py` (new, repo root), `review_steps_core.py`, `paper_reader.py` | – |
| T-S1b-02 | Option `reader_docling_seconds` (default 120) read at start; a bad value stops the start | REQ-CTQ-055, 056 | TC-CTQ-026 (as changed by A-407) green | `paper_reader.py`, `setup_cfg.example.json`, `deploy/setup_cfg.compose.json` | T-S1b-01, A-407 |
| T-S1b-03 | Create route: empty graph of an editable kind, refusals in order, record of changes, rules of the kind; options `graph_id_max_chars` (64) and `char_limit_ctx_name` (50), `limits.label_chars` in route 1; the core's ID rule checked in MIA-Kokoro first (stop and report if it differs) | REQ-API-105 to 112 | TC-API-104, 105 and TC-IF-104-36 to 38 green on the real store | `graph_api_v2.py`, `setup_cfg*.json` | A-400, A-406 |
| T-S1b-04 | Page: New graph button and form, the new graph opens, a refusal is said in the form | REQ-GA-212, 213, 214, 223 | TC-GA-213 green on the v4 mock | `graph_app/app.js`, `api.js`, `list-filter.js`, `index.html`, `graph.css` | A-400, A-406 |
| T-S1b-05 | Labels: name, state apart from category, relation on a connection, ID in the panel; limit from route 1 | REQ-GA-215 to 218 | TC-GA-214 green; A-403's TC-GA-048 green | `graph_app/drawing.js`, `adapter.js`, `panel.js`, `theme.js` | A-403, A-406, T-S1b-03 for the limit |
| T-S1b-06 | Edit gesture: plain drag moves, Shift-drag connects, hint in the editor panel | REQ-GA-219 to 221 | TC-GA-215 and A-401's TC-GA-054 green | `graph_app/drawing.js`, `edit-panel.js` | A-401, A-406 |
| T-S1b-07 | Later lines only in areas still empty (EDIT and REPLAY lines removed) | REQ-GA-222 | TC-GA-216 and A-402's TC-GA-033, TC-GA-097 green | `graph_app/viewer.js`, `history.js`, `replay.js`, `index.html` | A-402, A-406 |
| T-S1b-08 | Regression and real page: VIEW, EDIT, EDITPLUS, REPLAY, CONTEXT page suites; real Firefox on the real backend; options on the real path | TR-CTQ-020 to 023 | all of them green; Firefox part on the owner's host | none (runs only) | T-S1b-03 to 07 |

Order: 01 → 02; 03; then 04, 05, 06, 07 (they share `drawing.js` and `app.js`: one after another); 08 last. Files are the expected ones; the brief names the exact ones after a search.

**Demonstrator after S1b:** in the page the owner makes a new graph of a chosen kind, sees names, states and relations on the picture, connects with Shift-drag, and no longer sees the "later" lines of EDIT and REPLAY.

**Needs from the owner:** install A-400 to A-406 (A-407 after it is drafted) and tick G-V4's Joint amendments table; Status lines in Emacs; approval of this task cut; the answers to the open questions in `s1b-plan-notes.md`.

## Slice S1: review comparison (N-4.3; draft by the agent, 2027-01-01)

Requirements REQ-CTQ-001 to 033 (approved), measure HR-019 to HR-022, eval-spec `eval-spec.md`. Red tests staged in `red-tests/` (17 checks in `acceptance/test_review_comparison_runs.py`, `_judges.py`, `_decide.py`, helper `helpers/comparison_fixture.py`; the owner installs them with `red-tests/install-s1.sh`). They were checked against a throwaway reference implementation (all 17 pass; it is not in the repo), so they are satisfiable. Each task is test first by `mia-implementer` with a full brief, reviewed and committed by the main session. Real model runs only by the main session after `ListAgents`.

Modules fixed by the red tests: `review_judges.py` (the judge steps; no file written, no network client, HR-011) and `review_comparison.py` (corpus, gold, runs, decision, sample, agreement, job), both at the repo root. Interfaces are in the docstrings of the test files.

| Task | What | Requirements | Green when | Files it may touch | Depends on |
|---|---|---|---|---|---|
| T-S1-01 | Corpus and gold: `record_corpus`, `load_corpus`, `read_gold`, `Refused`, refusal of a graph or corpus holding the gold review | REQ-CTQ-001 to 006 | TC-CTQ-001 to 003 (`test_review_comparison_runs.py`, classes Corpus) | `review_comparison.py` | – |
| T-S1-02 | Review runs: `Comparison` up to the review runs: one run per question and condition, the without condition, all runs before the first judge call, budget end | REQ-CTQ-007 to 010 | TC-CTQ-004 to 006 | `review_comparison.py` | T-S1-01, T-S1-03 (judge calls) |
| T-S1-03 | Judge steps: schemas `coverage_verdict`, `pair_verdict` (library files), pin and options, quote check, data markers, no access | REQ-CTQ-011 to 016, 018 | TC-CTQ-007 to 010 (`test_review_comparison_judges.py`) | `review_judges.py`, schema files and skills of the two steps (version 1), `library/` entries | – |
| T-S1-04 | Decision rule: `sign_test_p`, `decide`, the outcome per question in the record | REQ-CTQ-019 to 022 | TC-CTQ-011 | `review_comparison.py` | T-S1-02, 03 |
| T-S1-05 | Owner's sample and agreement: `draw_sample`, `Agreement` (ratings, corrections with date, trust) | REQ-CTQ-024 to 027 | TC-CTQ-012, 013 | `review_comparison.py` | T-S1-04 |
| T-S1-06 | Report and record of inputs, background job with progress, stop and one notice; the route or command that starts it (decided in the brief after a search of `tools/eval.py` and the job code) | REQ-CTQ-028 to 032 | TC-CTQ-014, 015; TC-CTQ-016 is a real run (T-S1-08) | `review_comparison.py`, the start entry | T-S1-05 |
| T-S1-07 | Eval suites EV-ctx_coverage, EV-rt_judge, EV-ctx_control: the harness target for the judge steps; cases drafted from the first comparison's outputs, **labelled by the owner**; baselines placed by the owner | REQ-CTQ-017, 018, 023, 033 | dev runs of the suites with MP-judge; thresholds of `eval-spec.md` | `tools/eval.py` target, `eval/` (protected: the owner places suites and baselines) | T-S1-03; labels |
| T-S1-08 | Real runs: re-record the corpus with the S1a steps (DEP-6, digest), first comparison (about 7 h per D-1015), TC-CTQ-016, the judge's agreement on the owner's sample, VAL-020 | HR-019, REQ-CTQ-030 | the owner's rating of the sample; both runs give the same outcomes | none (runs only) | T-S1-06, 07 |

Order: 01 and 03 in parallel; 02 after both; 04 → 05 → 06; 07 after 03, in parallel with 04 to 06; 08 last.

**Demonstrator after S1:** for one DevOps question the owner starts a comparison, gets a report with an outcome and a quote per gold finding, and rates a sample of 20 verdicts.

**Needs from the owner:** run `M-x requirement-approve-drafts` on `threat-model.md` (THR-018 to 023); install the red tests with `red-tests/install-s1.sh` and commit; label the suite cases (later, for T-S1-07); approve this task cut.

### S1 progress and decisions (2027-01-01)
T-S1-01 to T-S1-06 are built and committed on `goal/v4.ctxquality` (4b48d0e1, 809b36d9, 5406f761, e231d4a9, e335a48e, 05e38f88); all 17 red tests are green. Decisions of the owner the same day:
- **Invalid pair reply:** the question is "not decided", with the reason naming the invalid reply.
- **Library entries of the judges:** wait (T-S1-07).
- **Entry point:** CLI `tools/review_comparison.py` (`run`, `sample`, `rate`, `report`), no route and no chat command in S1.
- **Partly rated sample:** trust is judged on the ratings so far.
- **Pair verdicts in the sample:** the owner rates first, second or tie; a difference is listed with both views and counts as neither stricter nor lenient (REQ-CTQ-025, 027 stay coverage only).
- **For T-S1-08:** the module `review_comparison_live` provides `build_comparison(name, corpus, gold, questions, graph)` returning a `Comparison`; `gold` from the CLI holds findings only, so the live module must add the gold review's DOI and SHA-256 (from DEP-7's copy), otherwise REQ-CTQ-004 and 005 would check nothing.

## Persona comparison (A-415, D-1096; draft by the agent, 2027-01-03)
Slices P-S1 (sources, graph proposal) and P-S2 (cases, shows judge, resume, pauses) do not wait for CHATPIPE; P-S3 (the real run) does. Requirement group PE (REQ-CTQ-057 to 065) is Draft until the owner signs it. Red tests staged in `red-tests/` (`acceptance/test_persona_sources.py`, `_comparison.py`, `_resume.py`, `helpers/persona_fixture.py`, `install-persona.sh`); interfaces are in their docstrings, validated against a throw-away reference (24 of 24 green, five planted defects caught).

| Task | Module | Tests | Requirements |
|---|---|---|---|
| T-P-01 | `persona_sources.py`: `record_sources`, `flag_instructions`, `MIRROR_HOSTS` | `test_persona_sources.py` (Recorder) | REQ-CTQ-057, 058 |
| T-P-02 | `persona_graph.py`: `propose`, `confirmed_only` | `test_persona_sources.py` (Graph) | REQ-CTQ-058, 059 |
| T-P-03 | `persona_judges.py`: `shows_verdict`, `pair_verdict` (persona wording) | `test_persona_comparison.py` (Shows) | REQ-CTQ-063 |
| T-P-04 | `persona_comparison.py`: `load_cases`, `PersonaComparison` (arms, decision, leaks) | `test_persona_comparison.py` | REQ-CTQ-060, 061, 062, 063 |
| T-P-05 | checkpoint, resume, pauses in `PersonaComparison` | `test_persona_resume.py` | REQ-CTQ-064, 065 |
| T-P-06 | CLI `tools/persona_comparison.py` (run, stop, resume; reads confirmed entries and cases) | own unit tests | REQ-CTQ-062, 064 |
| T-P-07 | graph proposal from the recorded sources and the owner's 11 points; owner confirms by group | owner | REQ-CTQ-059 |
| T-P-08 | EV-persona_shows suite; the owner labels; harness target | owner | REQ-CTQ-063 |
| T-P-09 | real run after CHATPIPE's prototype: graph lookup against whole sheet; judge agreement sample | owner | OC-16 |

