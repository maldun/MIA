# Handover: G-V4 lines CONTEXT, REPLAY, EDITPLUS (and EDIT, LIVE) at the end of the coordinating session (2026-11-30)

For the next coordinating session. Read `CLAUDE.md` and this file. It replaces, for these lines, the coordination parts of `handover-2026-11-29-g-v4-lines-edit-context-replay-code.md`. Each line's own handovers (named below) hold the details.

Ways of working (memory): decisions as a questionnaire, recommended option first, then the steps per answer; full absolute paths; the owner signs and ticks, never the agent; only the owner pushes (`git push -4`); grep the review logs of **all branches** before asking and before taking any number.

## Work that was running when this session ended (check first)
Background agents end with the session. Two were mid-task; their work is **uncommitted in the worktrees**:
- **CONTEXT Commit** (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`): `goal/v4` merged in (`ebe25922`); then step 3 started (node files): uncommitted changes in `architecture.sysml`, CONTEXT's `requirements.md` and `test-spec.md`, EDIT's `high-level-spec.md` and `requirements.md` (V-7, REQ-API-072 superseded), N-2.1's `requirements.md`, possibly more. **Resume** with the start prompt of `handover-2026-11-29-g-v4-context-commit.md`, telling the session: "the merge of goal/v4 is done (ebe25922); step 3 is partly done and uncommitted in the worktree: read `git diff`, finish steps 3 to 7, do not redo the merge". Extra points for it: V-3 (model: `record_refusal`, route 8's `refused`, `contextEditing` built, `graphRecords`, `graph.css`), V-7, TD-120 to done (staged), TR-CONTEXT-001 to 010 staged with correct `- Status:` / `- History:` markers, the merge request listing what the owner does by hand and that other sessions (TINY's Validate, BUILDER) must be asked before the owner's merge into `goal/v4`.
- **REPLAY T-03** (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`): uncommitted changes in `graph_app/playback.js`, `replay.js`, two test files, a new `tests/js/graph-replay-span.test.mjs`, `defects/T-03.json`, the log and `goal.md` (the log already says T-03 done). **Resume** with the start prompt of `handover-2026-11-29-g-v4-replay-t03.md`, telling the session: "T-03's code is written and uncommitted: read `git diff`, run T-03's checks (TC-GA-085 to 092 green, the defect file with the baseline, TC-GA-086 and 089 shown able to fail), the unit suite alone, then commit once as the handover says".

## State per line
| Line | Branch, worktree | State | Next |
|---|---|---|---|
| **EDIT** | `goal/v4.edit` | merged into `goal/v4` (`25bf33b6`); Commit done (`7cd46e15`); Deploy with the next G-V4 build | – |
| **LIVE (G-V4 T-LIVE-01)** | `goal/v4.live` merged (`612695fc`); its worktree is removed | the living MVP runs `goal/v4` on http://127.0.0.1:8686 and https://localhost:8687 (login), refreshed by the post-merge hook on each local merge of a `goal/v4.*` branch (one full-model call at start; the hook commits `current-state.md`); store = a copy of `mia_mia-data`, which holds **one graph** (`verify.single`), D-859; the owner's 25 pipelines are in `library/pipelines/` and come with MIGRATION's import | T-LIVE-01's records in G-V4's `goal.md` (Implement, Deploy) not written yet; its Verify (a short review) was never run: offer it |
| **CONTEXT** | `goal/v4.context`, `…/goal-v4-context`, 56 ahead of origin | T-01 to T-07 done; Verify `8725cd54`, re-verify after A-231 `5abf3970`, **report signed** (`8a3cb349`); Commit **in progress** (see above) | finish Commit; then the owner merges into `goal/v4` (ask TINY/BUILDER first); Deploy: SMOKE-CONTEXT-001 read only on `mia_mia-data` (D-863) |
| **REPLAY** | `goal/v4.replay`, `…/goal-v4-replay`, 12 ahead | plan gate signed (`ebe9d204`), A-250 installed (`251598a5`, tag `plan-baseline-replay`); T-01 `99ac38d4`, T-02 `8ca82e32` done; **T-03 written, uncommitted** (see above) | T-03 commit, then T-04 (after T-03, both change `replay.js`), T-05, T-06, T-07, Verify; handovers `handover-2026-11-29-g-v4-replay-t03.md` to `-t07.md`, `-verify.md` on the branch |
| **EDITPLUS** | `goal/v4.editplus`, `…/goal-v4-editplus` | Plan complete: A-270 installed (`26a396be`, tag `plan-baseline-editplus`), note signed, **plan gate signed** (`17e45bd5`) | push the branch; **T-01** (route 14 `copy-step`) and T-02 first; T-03 to T-06 close only after REPLAY's merge (D-808); handovers on `goal/v4`: `handover-2026-11-29-g-v4-editplus-*.md` (step 5's plan is `specs/mia/goals/G-V4.EDITPLUS/plan.md`) |
| BUILDER | `goal/v4.builder` (the owner's own session) | Plan in progress, own model runs | – |
| TINY | `goal/v4.tiny` (another session) | merged into `goal/v4`; Validate running on the living MVP (D-819) | ask before any merge into `goal/v4` |

## Decision and amendment numbers (checked on every branch, 2026-11-30)
| Line | Decisions | Amendments | Next free |
|---|---|---|---|
| BUILDER | D-520 to D-539, **D-870 to D-889** (its D-881) | A-290 to A-299 | its own |
| G-V4 | D-750 to D-779 | – | D-752 used up to D-755; next D-756 |
| EDITPLUS | D-780 to D-809, **D-900 to D-929** (its D-810 to D-812 renumbered D-900 to D-902, D-903) | A-270 to A-279 | **D-910**, A-271 |
| TINY | D-810 and up | A-280 to A-289 | its own |
| REPLAY | D-690 to D-719 (used up), **D-840 to D-854** | A-250 to A-259 | **D-842**, A-251 |
| CONTEXT | D-630 to D-659 (used up), **D-855 to D-869** | A-225 to A-231 used | **D-865**; amendment: ask (A-232 to A-235 free on 2026-11-30) |
| EDIT | D-660 to D-689 (D-689 left) | A-210 to A-213 (used up) | – |
| free | D-890 to D-898, from D-930 | from A-300 | |
TD: EDIT TD-120 to TD-129 (TD-120 closes at CONTEXT's merge), EDITPLUS TD-130 to TD-139, BUILDER TD-150 to TD-159, MIGRATION TD-100 and up. REQ-GA / TC-GA: REPLAY 091 to 139 / 076 to 139, EDITPLUS from 140; REQ-API: BUILDER up to 095, EDITPLUS 096 to 104.

## Lessons of this session (also in memory)
- **`requirement-approve-drafts` leaves the in-force bracket** ("Draft (proposed change; in force until …)") behind `Approved`, sometimes approves only the first of several such items, and writes no History entry for items that were Draft with a bracket: after every approval, check the Status and History lines and hand the owner a small look-first script (`--do` to write) instead of asking for hand edits. Written up as a defect for requirement-mode in `/home/maldun/Documents/requirement-mode-defect-sign-status.md` (see below).
- **Emacs' markdown mode can renumber `- ` list markers to `11.`, `12.`** while the owner edits: check `- Status:` / `- History:` markers after hand edits in spec files.
- **Before assigning any decision, amendment or TD number, `git grep` all branches** (also the owner's own sessions): EDITPLUS ran past its block into TINY's range (D-810 to D-812, fixed by renumbering, D-903), and a relayed block for BUILDER was wrong (the owner had given it D-870 to D-899 in its session; settled D-870 to D-889).
- The hook of the living MVP fires on every local merge of a `goal/v4.*` branch in the `goal/v4` worktree: **ask the sessions that run on the living MVP (reviews, Validate, smoke checks) before a merge into `goal/v4`.**

## Owner's open items
- Push: `git push -4 origin goal/v4.context goal/v4.replay goal/v4.editplus goal/v4` (the first two have uncommitted agent work: push only what is committed; the next session commits the rest).
- Optional: a short independent review of T-LIVE-01 (`goal/v4.live`, merged) and its records in G-V4's `goal.md`.
- **The requirement-mode defect report** is saved at **`/home/maldun/Documents/requirement-mode-defect-sign-status.md`** (outside every repo; the scratchpad copy may be gone). Three findings: (1) `requirement-sign` does not find document status lines that are bold, another word (`**drafted**`) or in the middle of a header line (`**Status:** Draft` after other fields); (2) `requirement-approve-drafts` leaves the in-force bracket behind `Approved`, sometimes approves only the first such item, and writes no History entry for them; (3) Emacs' markdown mode renumbered `- Status:` / `- History:` to `11.` / `12.`. Not yet handed to the requirement-mode project (`/home/maldun/prog/Lisp/requirement-mode`): hand it to its session, which files it in its own `docs/` or `HANDOVER.md` and turns each finding into a failing test first.

## Start prompt (next coordinating session)
```
Continue coordinating the G-V4 lines. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-30-g-v4-lines-session-end.md.
First check the two interrupted tasks (CONTEXT Commit, REPLAY T-03) in their worktrees with git status / git diff,
then resume them in the background as the handover says. Load dev-workflow. Do not push.
```
