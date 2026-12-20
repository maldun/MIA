# Handover G-V4.CTXQUALITY, 2026-12-21: slice S1a built, search measure pending

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. Phase: Implement (S1a), then Verify of S1a. Earlier handover: `handover-2026-12-20-s1a-planned.md`. Task list and log: `plan.md`, `implementation-log.md`.

## Where S1a stands

| Task | State |
|---|---|
| T-S1a-01 OpenAlex access | done (9b83eb2c) |
| T-S1a-02 search step | done (a3ed8180) |
| T-S1a-03 snowball, order, collect | done (5f5bb2c6) |
| T-S1a-04 reader (docling-serve, pdftotext fallback) | done (b3886dd4); TC-CTQ-024 green on the owner's sample |
| T-S1a-05 core term | done (1182fd32), sharpened to review_keywords 5 (affb0e03) |
| T-S1a-06 library entries and wiring | done (3c4af6d5): step code in `review_steps_core.py`, re-exported by `extensions/review/review_steps.py`; pipelines review.search@1, review.read@1, ctxquality.corpus@1; the review calls the steps directly (owner) |
| T-S1a-07 deploy | done (1459263c): docling in `deploy/compose.yaml` by digest, key overlay `deploy/compose.openalex.yaml` |
| T-S1a-07 TC-CTQ-027 (core term, MP-light) | PASS 12 of 12 with review_keywords 5 (FAIL 0 of 12 with 4: "DevOps capabilities") |
| T-S1a-07 TC-CTQ-028 (≥ 45 of 102 within 800, live OpenAlex) | **scheduled 2026-12-21 17:15 CET** by the previous session, after the OpenAlex budget reset (16:12 UTC); output in `~/.local/state/mia-live/ctxquality/search/tc-ctq-028-2026-12-21.log` |

## First thing tomorrow

1. Read `~/.local/state/mia-live/ctxquality/search/tc-ctq-028-2026-12-21.log` (start, commit, test result, end).
   - `OK`: HR-030 met. The test does not print the count on a pass; if the owner wants the number, it needs one more run (about $0.25).
   - `FAILED … N of 102`: re-run once with fresh conditions is the rule (CLAUDE.md); then stop and report.
   - Empty or no `end` line: the session ended before 17:15; run it by hand (announce nothing: no model use), checking the budget first: `GET https://api.openalex.org/rate-limit` with the key header from `openalex_access.read_key()` (never print the key):
     `MIA_REAL_OPENALEX=1 /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_review_core_term_and_measure.py SearchMeasure`
2. Record the result in `implementation-log.md` (eval runs table) and commit.
3. Then Verify of S1a in a fresh session (Sonnet, `verify-phase` + `agent-app-verify`), or go on to S1's tasks if the owner prefers.

## Open for the owner

- **Podman secret** for the live stack (not made yet; without it the stack runs without a key):
  `secret-tool lookup service openalex user mia | podman secret create openalex_key -` (own terminal if `!` cannot reach the keyring).
- **Core-term cases** `eval-drafts/core_term.json`: labelled from the approval of REQ-CTQ-054 (929a52f2); moving them into a suite (dev or holdout) is the owner's decision.
- **Snowballed works in the per-keyword report** count under the first keyword (T-S1a-06); left as is unless reports show it matters.
- **Pre-existing red, not this goal's:** `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py` crash on import (`module 'behaviour' has no attribute 'FUNCTIONS'`), the same on the base commit 6f70e86d. Worth a finding in the main line.
- Still open from before: the owner's check of `reference/check-q1-opus.txt`; benchmark-per-graph placement; the second-field question; per-skill timing gap in `measure_review_corpus.py`; re-recording the corpus with the new steps (DEP-6); the abstract-screening step (Opus vs 12B).

## Running things

- Container `mia-docling` (docling-serve-cpu, localhost:5001), started by the previous session; stop with `podman stop mia-docling` when not needed.
- Nothing pushed since 930f8158. The owner pushes: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4`.

## Decisions and amendments of this part

- A-343 installed (fbe382c6): TC-RCX-012 pinned to review.keywords@3; TC-RCX-013's branch test retired.
- Owner 2026-12-20: steps at the top level and registered in `common_operations`/`core`; the review calls them directly (no pipeline-run interface).
- Owner 2026-12-21: core term = the field's shortest name (REQ-CTQ-054 change log, approved); eval labels recorded from that approval.
- Lesson: before every red-test commit and task commit, run all other goals' protected acceptance modules (missed once: A-343).
