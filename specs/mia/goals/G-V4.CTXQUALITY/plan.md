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
| T-S1b-01 | Named constants of the search and reading steps in `review_constants.py` (structure only, own commit); no behaviour change | owner's rule of 2026-12-29 | the review's and reader's existing tests green, unchanged | `extensions/review/review_constants.py` (new), `review_steps_core.py`, `paper_reader.py` | – |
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
