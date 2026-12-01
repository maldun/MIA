# Handover: G-V4.BUILDER T-09 under way, MIGRATION Commit, KOKORO proposed (2026-12-01, late)

Replaces `handover-2026-12-01-g-v4-builder-t05-t06.md` (kept as history; its rules still hold). Read `CLAUDE.md`, then `specs/mia/goals/G-V4.BUILDER/plan.md` and `implementation-log.md`.

## Check first: two background agents were running when this session ended
Background agents end with the session. Their work is **uncommitted** in the worktrees:
- **BUILDER, T-09 step 1** (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`). The agent had (a) drafted A-304 (untracked: `specs/mia/amendments/A-304/`, `A-304-note.md`, `tools/apply_amendment_a304.sh`) and (b) started on D-943: the three bug fixes test first (it had touched `tests/test_context_builder.py`), then the A-304 revision and REQ-GA-209. Check with `git status` / `git diff` what is done; finish what is missing (list under "T-09"), review, commit the code fixes on their own, leave A-304 for the owner.
- **MIGRATION Commit** (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`, branch `goal/v4.graphstore.migration`, head `5df439db` at the start). Brief: merge `goal/v4` into the branch (253 commits behind), re-run all checks (no model runs), fix R-3's wording in the goal's implementation log, draft `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/merge-request.md` in the style of CONTEXT's, commit (merge commit + one docs commit), no push, no merge into `goal/v4`. Check `git log` / `git status` there and resume from where it stopped.
- Seen during the session: podman containers `mia-livetest-79f565-*` (a model container among them) were running; not started by this session. Before any real model run, `ListAgents` and ask.

## Where
- BUILDER line `goal/v4.builder`, pushed up to `a666b6f8`. Model: Opus for this session's design talk; Sonnet for the rest (CLAUDE.md).
- Done: T-01 to T-08. This session: web_app wiring of the build route `a948bc86` (**wrong, see bug 3**); T-05 `423e0900` (read stage `{event, text, items}`, the event first because the run log keeps 200 characters; `StoredContexts`, `build_read_context`, `read_context` an `APP_BUILT` name, Core binds it; node `code.read_context`); T-08 `418d5744` (editor) and `c10f6e35` (page reads `passages` only); records `f703d9aa`; A-301 `8c3fe49d`, A-302 `72236e78`, A-303 `151edf3e` installed; D-943 `a666b6f8`. Full suite after T-05: 2768 OK; JS 345 of 345 after T-08.
- Numbers: BUILDER's blocks **D-940 to D-959** (next **D-944**), **A-300 to A-309** (next **A-305**; A-304 is the T-09 draft), TD-150 to TD-159 (none used). Check all branches before taking one.

## T-09 (D-943)
1. Three bugs, test first (unprotected tests): (1) `tools/build_context.py` sends no `Origin`, the real route answers 403 `bad_origin`; (2) `context_builder.saved_version` adds the same connections again on a rebuild, the save is refused `duplicate_connection`; (3) the `web_app.py` build seam (~line 798) passes the method `pipeline_model.chat` where `build` calls `chat.chat()`, and would send `MP-light` as a model name: an adapter in `context_builder` (pin `MP-light`/`MP-full` to profile `light`/`full`, reply text read as JSON) and a wiring test.
2. A-304 revised: TC-CGB-049 green on the fixed code except the connections part (REQ-GA-209); TC-CGB-051 builds through the app's own wiring; SMOKE-BUILDER-001 expects `unmeasured` = definitions and facts (D-882), test-spec text corrected; **REQ-GA-209** (draft, owner approves): when the owner confirms items, the editor removes the proposed mark of every connection whose both ends are confirmed; TC-GA-209 as a new protected test (a changed copy of `tests/helpers/builder_editor_page.mjs` if its fixture has no connections; TC-GA-200 to 207 must stay green).
3. Owner installs A-304 (`bash tools/apply_amendment_a304.sh`, then `--do`), approves REQ-GA-209; then build REQ-GA-209 in `graph_app/edit-model.js` `confirmProposed`.
4. Real runs, main session only, after `ListAgents` and a message to running sessions: TC-CGB-051 (`MIA_BUILDER_NETCHECK=1`, `MIA_IMAGE`; open: the throw-away container may not resolve `ollama` on `mia_default`, the owner's `deploy/.env` sets `OLLAMA_URL`) and SMOKE-BUILDER-001 on the stack. Then feedback slice 2, the current state refreshed, `implementation-log.md` T-09 row, `plan.md` status; then Verify (fresh session, Sonnet).

## Other lines
- **MIGRATION:** re-verify done (`f9fbc2f5`, all six checks pass, R-3 low), owner's verdict ticked (`5df439db`); Commit in progress (above). The owner merges into `goal/v4` after checking Ollama (`curl http://127.0.0.1:11434/api/tags`) and asking the sessions on the living MVP; SMOKE-CONTEXT-001 is re-run after MIGRATION's import (D-863).
- **G-V4.KOKORO** proposed (D-756, `goal/v4` `9c26f246`, `specs/mia/goals/G-V4.KOKORO/goal.md`): MIA-kokoro, the core apart from the web interface; after all other subgoals, in one go; stage 1 a folder, stage 2 its own repository; proof = MIA behaves the same. Agreement box empty for the owner. Explore (Opus) later.
- REPLAY: owner's questions 8 to 11, then T-06, T-07. EDITPLUS: merge `goal/v4` in, then T-03. See `handover-2026-11-30-g-v4-lines-evening.md` on `goal/v4`.

## Rules
- Protected files change only by an amendment the owner installs. Name paths in every `git add`. Only the owner pushes (`git push -4`).

## Start prompt
```
Continue Phase 3 (Implement) of G-V4.BUILDER, task T-09, on Sonnet. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-t09.md.
First check the two interrupted background tasks (BUILDER T-09 step 1, MIGRATION Commit) with git status / git diff / git log
in their worktrees and finish them as the handover says. Load dev-workflow, implement-phase, agent-app. Do not push.
```
