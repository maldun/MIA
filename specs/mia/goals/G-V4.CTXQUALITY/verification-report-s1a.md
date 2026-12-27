# Verification report: G-V4.CTXQUALITY, slice S1a (shared review steps)

**Goal:** G-V4.CTXQUALITY (subgoal of G-V4), supervised
**Branch:** goal/v4.ctxquality @ `1875f58f`   **Parent line of work:** goal/v4 (`cc6cdc28`)   **Plan baseline:** no tag for this goal; diff base `goal/v4...HEAD`
**Date:** 2026-12-27   **Reviewers:** Claude Sonnet 5.6 (AI, fresh session; signs this report as the verifier)
**Status:** Draft (date 2026-12-27)

## Verdict
**Not verified.** The protected tests are green, but the code has defects that the tests do not reach (F-01 to F-05), and two checks are not done (TC-CTQ-027, transcript review).

Proposed by: Claude Sonnet 5.6, 2026-12-27.

Approved by: –

## Automated checks
Local runs in a detached checkout of `1875f58f`, venv mia312. There is no CI and no stage log.

| Check | Result |
|---|---|
| Acceptance, 143 modules one by one | 141 OK, 39 skips in 11 modules. `test_skill_run_view_browser`, `test_skill_run_view_restart` red with `localhost/mia:latest`, OK with `localhost/mia:dev` |
| Unit, `unittest discover` | 2818 run, 4 setUpClass errors (the four browser modules), 8 skips, 2 expected failures; the four modules OK with `:dev` (18 tests) |
| JavaScript | 404 / 404 |
| PostgreSQL | contract suite 3 OK; storage 45 OK |
| TC-CTQ-024 (Docling at the DEP-4 digest, private sample) | passed, not skipped (19 of 19 and 19 of 19 asserted) |
| TC-CTQ-028 (live OpenAlex) | passed (599 s): at least 45 of 102; the test prints no count on a pass |
| TC-CTQ-027 (MP-light) | **not run**: the `ollama` container is dead (podman shows "running", its process 4542 is gone, port 11434 refuses). The implementer's 12 of 12 stays a claim |
| Statistical checks, benchmarks | none in this slice besides TC-CTQ-027 |
| Protected material | every change traces to an amendment or the red-test commit: `3d68a6da` (new tests and helpers), A-341 (`decomposition.yaml`), A-343, A-344, A-345. See F-07 |
| SysML syntax and model consistency | 5 files, 0 errors, 0 warnings; consistency OK |
| Trace check | goal level: TC-CTQ-023 has no test requirement (F-08). "Not in architecture.sysml" errors come from the model living in `specs/mia` |
| Goal check | new against goal/v4: GL10 and GL3 (the checker reads `specs/mia/top-level-spec.md`, this goal's TLS is goal-local) and one GL4 on the agreement row of G-V4 (the row has a suffix in the subgoal column) |
| Agent check | goal level: A1 REQ-CTQ-054 (F-06); A3 and A8 items belong to S1, not built yet |
| Static and security | bandit, ruff, pyright, semgrep **not run** (`gitleaks` missing, so `tool_env.sh` stops; no linter configured in the repository). Grep of the changed product files for `shell=True`, `eval`, `exec`, `verify=False`, `pickle`: no hit. No change of `requirements*.txt` |
| Secrets | pattern grep of the branch history: no hit; no gitleaks scan |
| Current-state deployment | at `caa959c8`, not the verified commit: not used |

## Verification matrix (S1a)

| Requirement | Method | Evidence | Result |
|---|---|---|---|
| REQ-CTQ-034 to 036 | test | TC-CTQ-017, inspection | met |
| REQ-CTQ-037 to 039 | test | TC-CTQ-021 | met for OpenAlex works; see F-01 |
| REQ-CTQ-040 | test, inspection | TC-CTQ-022 | met in `collect()`; venue term missing in the library path (F-04) and lost in live use (F-01) |
| REQ-CTQ-041 | test | TC-CTQ-022 | met; see F-05 |
| REQ-CTQ-042 | inspection | TC-CTQ-023 | **not met in substance** (F-04) |
| REQ-CTQ-043, 045 to 048 | test | TC-CTQ-024, 025 | met |
| REQ-CTQ-044 | test | TC-CTQ-026 | fallback works; **not named in the review's record** (F-03) |
| REQ-CTQ-049 | test | TC-CTQ-025 | unit met; the review path does not use it (F-09) |
| REQ-CTQ-050 to 052 | test, inspection | TC-CTQ-019, 020 | met in the review flow |
| REQ-CTQ-053 | test | TC-CTQ-018 | met |
| REQ-CTQ-054 | evaluation | schema part green; real part not run | **not decided** (F-06) |
| HR-030 | test | TC-CTQ-028 | met |

## Findings

| ID | Severity | Finding | Evidence | Destination |
|---|---|---|---|---|
| F-01 | major | Works from the other sources get their DOI or title as id and go into `openalex_id:` (VenueStep) and, when seeds, `cites:` filters. OpenAlex answers 400. A rejected venue batch (up to 100 works) loses all its values, a seed's citing works are not fetched, and the errors are not shown | reproduced with a second source: requests `openalex_id:10.1000/x1\|W1` and `cites:10.1000/x1`; live API: HTTP 400 "not a valid OpenAlex ID". `review_steps_core.py` `VenueStep.run`, `SnowballStep.run`. TC-CTQ-028 runs without other sources, TC-CTQ-021 has none | Implement: failing test first |
| F-02 | major, security | Docling parses untrusted PDFs outside the sandbox: a normal container with outbound network and no memory limit. NFR-3 and REQ-BE-065 want hostile documents only in an isolating sandbox; THR-007 names that mitigation. No threat entry covers Docling (the goal's threat model is S1 only) | `deploy/compose.yaml` service `docling`; `paper_reader.read_pdf` tries Docling first | owner decides: harden (no egress, limits) and amend the threat model, or accept |
| F-03 | major | The reader's fallback is set as `cut["fallback"]` and never read: no record or report of a review names it | `extensions/review/fulltext.py:136`; no other reader of the key | Implement |
| F-04 | major | The review orders with the venue value (`collect()`); `code.review_order`, used by the recording workflow, does not. The same candidates can be ordered differently in the review and the comparison (OC-15, REQ-CTQ-042). The implementer noted it as no defect (owner, 2026-12-20); the venue term came on 2026-12-21 | `review_steps_core.review_order` | owner: wire the venue value in before the S1 baseline, or accept |
| F-05 | medium | A request's `since` date no longer reaches the search; older works use screening places and are dropped only afterwards. The same work from two sources can also take two places (merged only after the limit) | `review_chat.search_shared`, `review_steps_core.SearchStep` (by reading, not reproduced) | Implement: test first |
| F-06 | medium | REQ-CTQ-054 is verified by evaluation but has no `Eval criterion:` line, no suite and no holdout; the four cases in `eval-drafts/core_term.json` are labelled ("DevOps", owner 2026-12-21, confirmed 2026-12-27) but in no suite. TC-CTQ-027 did not run here (corrected 2026-12-27: the report first called the cases unlabelled, which was wrong) | agent check A1 | owner decides dev or holdout suite; Plan |
| F-07 | medium | A-345's `installed.txt` says `approved by YOUR NAME` (placeholder). A-341 has no `installed.txt`, only its commit message. The commits are the owner's account | `specs/mia/amendments/A-345/installed.txt`, `50226563` | owner confirms in writing |
| F-08 | minor | TC-CTQ-023 has no test requirement (M41). TR-CTQ-018 asks the record to name date, budget used and step versions; the run keeps only the used-up flag | trace check | Plan |
| F-09 | minor | `paper_reader.split_parts` is used only by tests. The review cuts a text without headings with `cut_sections` at a fixed 6000 characters (about 2000 tokens), not from the model's context, and may cut inside a paragraph | `fulltext._from_reader` | Implement or remove |
| F-10 | minor | The second-look check accepts any substring of the question, not a phrase of its words ("Op" passes for "DevOps") | `review_models.checked_core_term` | Implement |
| F-11 | medium | Behaviour in no requirement: (a) `_check_age` overrides the model's screening decision from the dates; (b) a "Review date" line is added to the screening input, without a new skill version; (c) works found only by snowballing are counted as hits of the first keyword, which changes the report's table | `review_models.py`, `review_chat.search_shared` | Plan: specify or remove |

## Not checked
- Transcript review by a person (agent addition F).
- TC-CTQ-027, VRAM and time budgets on the models.
- `refactor_check.py`, `agent_config_diff.py`, license check, documentation walkthrough, mutation testing.
- Usability with bad inputs. Note for it: the owner approves the keywords but never sees the core term that is added to every query.

## Environment notes (not findings of this goal)
- `localhost/mia:latest` holds an older core; six browser modules hardcode it.
- The `ollama` container needs a restart by the owner.
- Two stale worktree entries of this session remain under the withdrawn scratch folder (`git worktree list`: `.../126015301013/scratchpad/vhead`, `vbase`).

## Notes for Phase 7
- Whether the found studies lead to better reviews is the measure of S1, not of this slice.
- TC-CTQ-028 rests on one field and one gold review.

Logs: `/home/maldun/prog/Python/MIA/.claude/worktrees/tmp-verify-s1a-logs/`.
