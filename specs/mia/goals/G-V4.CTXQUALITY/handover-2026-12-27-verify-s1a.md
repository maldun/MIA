# Handover G-V4.CTXQUALITY, 2026-12-27: merged with KOKORO, next is Verify S1a

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. This note says what changed since `handover-2026-12-26-after-kokoro.md` and what comes first. The Verify checklist and the measures are in `handover-2026-12-21-s1a-verify.md`.

## Done
| Commit | Branch | What |
|---|---|---|
| `97651698` | `goal/v4.ctxquality` | merge of `goal/v4` (`4e58e122`); the review steps and the paper reader reach the core through `mia_registrations.parts()`; MIA-Kokoro and its pin unchanged |
| `f67be74d` | `goal/v4.ctxquality` | conversion record of `review_core_term`; `test_skill_conversion.py` green |
| `8fb8f9fe` | `goal/v4.ctxquality` | results of the merge in `implementation-log.md` |
| `7d8c7089` | `goal/v4.ctxquality` | draft of amendment A-345 (TC-KOK-017), **not installed** |
| `cc6cdc28` | `goal/v4` | `tests/test_core_characterization.py` restores the core's default folders after its module |
| `12a25dfe` | `goal/v4.ctxquality` | merge of `goal/v4` for `cc6cdc28`; no conflicts, only that test file changed |

Neither branch was pushed when this was written.

## First, before Verify
1. **Owner: install A-345** (`specs/mia/amendments/A-345/proposal.md`). TC-KOK-017 stays red until then: it still expects the `review_keywords` prompt from before REQ-CTQ-054. Dry run, install, then the commit command the script prints:

       cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality
       python3 specs/mia/amendments/A-345/apply.py
       python3 specs/mia/amendments/A-345/apply.py --do --approved-by "<name>"

2. **Owner: push both branches.**

       git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 push -4
       git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4

## Then, in the old order
1. **Verify S1a** in a fresh session on Sonnet (`dev-workflow`, `verify-phase`, `agent-app-verify`), on the merged tree. In the checklist of `handover-2026-12-21-s1a-verify.md`, these points are out of date:
   - `test_skill_conversion.py` is green.
   - Its diff base `6f70e86d` now also shows KOKORO's and DEPS's changes. For this goal's own changes use `git diff goal/v4...HEAD`; protected changes must trace to A-341 to A-345.
   - `test_decide_guard.py` and `test_judge_calibration.py`, listed there as known red, were green in the merged run.
2. **S1:** re-record the review corpus, then the comparison runs (about 7 hours each; `ListAgents` first, and ask running sessions to hold model tests).

## Test state
- **Merged tree `f67be74d`:** 143 acceptance scripts, red only TC-KOK-017. 2822 unit tests: with the isolation fix, red only the browser modules below.
- **This branch at `12a25dfe`:** the characterization alone and 157 unit tests in one process green, TC-KOK-017 red until A-345 is installed. The full unit suite was not repeated: the same change was tested on `f67be74d` in temporary worktrees.
- **`goal/v4` at `cc6cdc28`:** 2772 unit tests in five parts, red only the same four browser modules.
- **A-345 on throw-away copies:** TC-KOK-010, 011 and 017 green; a planted change of the `review_keywords` or the `review_summary` prompt turns TC-KOK-017 red.
- Not run in this session: the JavaScript tests, the PostgreSQL contract suite, any real model or live OpenAlex check.

## What trips a test run
- **Old image:** `localhost/mia:latest` (2026-12-25) holds an older core than the pin `7cf20eb`, so MIA stops at import (`source_trust`). Red for that reason: `test_chat_views_browser`, `test_run_line_browser`, `test_speak_again_browser`, `test_task_files_browser` and, in `tests/acceptance/`, `test_skill_run_view_browser`, `test_skill_run_view_restart`. All six were green with `localhost/mia:dev`. Building a new `latest` is open; the image is shared with other sessions, so ask the owner.
- **`PATH`:** put a stub `tailscale` first (`test_tailscale.py` reaches the real one) and the venv's `bin` before the system Python (`test_skill_path_doc.py` calls plain `python`).
- **Checkout:** several acceptance tests need the real git history, and `test_make_voice_lines` a folder not named `MIA`. Use a `git worktree`, not a `git archive` export.
- **Folder:** run from the repository root, not from `tests/`.
- **Time:** split by file name into five parts, each in its own temporary worktree, the unit suite takes about 5 minutes; in one process it took 13.

## Open for the owner (none blocks Verify)
- `review_core_term` has no scenario in the corpus of TC-KOK-017, while TR-KOKORO-008 asks for one per skill (`A-345/proposal.md`, "Not covered").
- From before: the podman secret for the live stack, `eval-drafts/core_term.json` into a suite, real IDs for `DRAFT-two-graph-comparison`, the check of `reference/check-q1-opus.txt`.
- The container `mia-docling` was not running on 2026-12-27; TC-CTQ-024 and reading PDFs through Docling need it.

## IDs
A-345 is registered. Free in the register on 2026-12-27: A-346 to A-349 and D-1019 (the branch names A-349 and D-1019 as ends of the blocks). Check again with `python3 -I /home/maldun/prog/Python/MIA/id_registry.py check <ID>` before use.

## Where to start
Suggested first message: "Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality/specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-27-verify-s1a.md`, check that A-345 is installed and TC-KOK-017 is green, then start Verify S1a." Use a fresh session on Sonnet for it. If `specs/mia/amendments/A-345/installed.txt` is missing, the install comes first.
