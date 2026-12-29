# Handover: G-V4 lines CONTEXT, REPLAY, EDITPLUS at the end of the coordinating session (2026-11-30, evening)

For the next coordinating session. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-30-g-v4-lines-session-end.md` for these lines; each line's own handovers hold the details.

Ways of working (memory): decisions as a questionnaire, recommended option first; full absolute paths; the owner signs, ticks and sets gate statuses, never the agent; only the owner pushes (`git push -4`); `git grep` all branches before taking any decision, amendment or TD number.

## State (all branches pushed, all worktrees clean at the end of the session)
| Line | Branch, worktree, head | State | Next |
|---|---|---|---|
| **CONTEXT** | `goal/v4.context`, `…/worktrees/goal-v4-context`, `f8d0881a` | **merged into `goal/v4`** by the owner: `04781d02` (at `9b34feff`; refresh failed, see below) and `d89d6371` (records `520d4dd0`, Verified marks). All 29 moved items Verified (N-3.2, N-2.3 on the branch `f8d0881a`; N-2.1, N-5 on `goal/v4` `bea82b92`). Commit done (`9f6067b4`); **Deploy done** (`ec3abce9`): SMOKE-CONTEXT-001 green on `mia_mia-data`, read only, **0 graphs** in the store | run SMOKE-CONTEXT-001 again after MIGRATION's import (D-863): `podman run --rm --network none -v mia_mia-data:/data:ro --entrypoint python localhost/mia:<image> MIA/tests/smoke/smoke_context.py --files /data/db`; Validate parked (G-V5, D-386). The worktree can be removed when the owner wants |
| **REPLAY** | `goal/v4.replay`, `…/worktrees/goal-v4-replay`, `8a820e7c` | T-01 to T-05 done: T-03 `907ce639`, D-842 `b02f7875`, T-04 `92bbf7fb`, D-843 `e27e45aa`, T-05 `8a820e7c` | **owner's questions 8 to 11** (implementation-log.md lines 250 to 253, recommended (a) each; 8a and 9a reword the rationale of approved REQ-GA-121 and 122: amendment or History note is the owner's call); then T-06, T-07 (handovers `-t06.md`, `-t07.md` on the branch), Verify (`-verify.md`) |
| **EDITPLUS** | `goal/v4.editplus`, `…/worktrees/goal-v4-editplus`, `8a1abc85` | T-01 `7b481083` (route 14), D-910 `38374d2e`; T-02 `269d7e15` (writes, move into the copy, key `copy`), D-911 `8a1abc85` | merge `goal/v4` into the branch first (CONTEXT is in it now; shared page modules `edit-model.js`, `editor.js`, `edit-panel.js`, `drawing.js`, `viewer.js`; both lines' checks green after the resolution, D-785); then T-03 (owner's look at REQ-GA-158 in Firefox, D-797); T-03 to T-06 close only after REPLAY's merge (D-808). No T-03 handover exists: write the start prompt from plan.md (as done for T-01, T-02) |
| LIVE | `goal/v4` | living MVP runs **dev+d89d6371** on http://127.0.0.1:8686 and https://localhost:8687 (record `376a3e02`) | T-LIVE-01 records and its short review still open (optional) |
| BUILDER, TINY, MIGRATION | own sessions | – | ask before any merge into `goal/v4` (the hook refreshes the living MVP) |

## Numbers (checked on every branch 2026-11-30)
REPLAY next free **D-844**, A-251. EDITPLUS next free **D-912**, A-271. CONTEXT D-865 (block nearly unused, line finished). Others as in the previous handover.

## Points for Verify
- REPLAY T-04: marks from the existing tokens `--ok`, `--danger`, `--warn` (D-843); an untrusted step also has a dashed `--danger` border; check CONTEXT's category colours against the same tokens now that CONTEXT is in `goal/v4`.
- REPLAY T-05: VIEW's TC-GA-037 is 1 px sensitive to the history row's height (finding 18, question 11).
- REPLAY: early greens TC-GA-109, 110 still to be shown able to fail in T-07 (D-719 (2)); the unit-suite count 2708 vs 2712 at T-02 not explained.
- EDITPLUS T-02: `web_app.py` changed one line outside T-02's Touches (log of a failed move); unprotected `tests/test_graph_api_v2.py` expectation changed for REQ-API-066 (changed). The IF-104 v3 error row for an unknown `version` of route 14 is owed to a later joint amendment (D-910 (1)).
- Traceability count differs between branches (587 REPLAY, 594 EDITPLUS) and was never compared with the commit before each task.
- CONTEXT: `contract/test_if_101_chat_api.py` failed once inside `tools/regress.sh` (2 failures), green alone 4 times: watch the next regression run.

## Lessons of this session
- **Ollama is a podman container `ollama` with restart policy `no`**: after a reboot it is down, and the living MVP (old or new) waits 600 s and fails (`~/.local/state/mia-live/post-merge.log`: "waiting for Ollama ... ConnectionError"). Check `curl http://127.0.0.1:11434/api/tags` before a merge into `goal/v4`; `podman start ollama` is the owner's (shared server). Whether to set `--restart=always` is open for the owner.
- **requirement-mode and moved items:** an ID defined twice (goal folder and node file) makes `requirement_set_status` under a delegation resolve the goal copy and refuse; a delegation covers one gate only. The owner marks Verified by hand; check afterwards which items changed (once 34 of EDIT's items were marked instead of CONTEXT's 10) and that History entries exist (missing for REQ-WFM-169 to 171, fixed by a look-first script). Mark on the branch where the commit should land (`goal/v4` after a merge). Findings 4 to 6 added to `/home/maldun/Documents/requirement-mode-defect-sign-status.md` (still to be handed to the requirement-mode project).
- `requirement_open` reports a relative path for files of other worktrees; the owner checks the mode line.
- The harness flagged the CONTEXT Commit agent ("Instruction Poisoning"); its commit was reviewed line by line, nothing harmful; the first merge was the owner's own.

## Start prompt (next coordinating session)
```
Continue coordinating the G-V4 lines. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-30-g-v4-lines-evening.md.
Check git status in the goal-v4, goal-v4-replay and goal-v4-editplus worktrees, then ask the owner for REPLAY's
questions 8 to 11 as a questionnaire. Load dev-workflow. Do not push.
```
