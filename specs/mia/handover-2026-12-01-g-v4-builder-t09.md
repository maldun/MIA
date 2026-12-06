# Handover: G-V4.BUILDER T-09 under way, MIGRATION Commit, KOKORO proposed (2026-12-01, late)

Replaces `handover-2026-12-01-g-v4-builder-t05-t06.md` (kept as history; its rules still hold). Read `CLAUDE.md`, then `specs/mia/goals/G-V4.BUILDER/plan.md` and `implementation-log.md`.

## Check first: one background agent may still be running
- **MIGRATION, the step "At the merge"** (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`, branch `goal/v4.graphstore.migration`). Commit is done up to the merge request: `goal/v4` merged in (`efdbb310`, one conflict in `architecture.sysml` part `graphRecords`, both doc texts kept), all checks green on the merged branch (unit 2772 OK, JS 333, PostgreSQL 45 + contract 12, SysML 0 errors), merge request and R-3 wording `57b350b9`. The owner chose (2026-12-01) to move the 40 requirements, checks and model block into the node files (N-2.3, N-3.1, N-3.3, N-2.4.1) and stage TR-MIGRATION-001 to 012 and TD-96, 97, 99 behind an owner script **before** the merge, as CONTEXT did (`b75df827`, `f1357d0d`); an agent was doing that when the session ended (uncommitted work possible). Check `git log` / `git status` there; finish it; the trace check should drop by 31 ERROR lines (613 -> 582, goal/v4's level). Then the owner runs the script, merges into `goal/v4` after checking Ollama and asking the sessions on the living MVP.
- Seen during the session: podman containers `mia-livetest-79f565-*` (a model container among them) were running; not started by this session. Before any real model run, `ListAgents` and ask.

## Where
- BUILDER line `goal/v4.builder`, pushed up to `a666b6f8`. Model: Opus for this session's design talk; Sonnet for the rest (CLAUDE.md).
- Done: T-01 to T-08. This session: web_app wiring of the build route `a948bc86` (**wrong, see bug 3**); T-05 `423e0900` (read stage `{event, text, items}`, the event first because the run log keeps 200 characters; `StoredContexts`, `build_read_context`, `read_context` an `APP_BUILT` name, Core binds it; node `code.read_context`); T-08 `418d5744` (editor) and `c10f6e35` (page reads `passages` only); records `f703d9aa`; A-301 `8c3fe49d`, A-302 `72236e78`, A-303 `151edf3e` installed; D-943 `a666b6f8`; the three bugs of D-943 fixed test first `4bc1a53d`; A-304 drafted `653336d0`. Full suite after T-05: 2768 OK; JS 345 of 345 after T-08.
- Numbers: BUILDER's blocks **D-940 to D-959** (next **D-944**), **A-300 to A-309** (next **A-305**; A-304 is the T-09 draft), TD-150 to TD-159 (none used). Check all branches before taking one.

## T-09 (D-943)
1. Done: the three bugs of D-943 fixed test first (`4bc1a53d`: the command sends `Origin`; `saved_version` skips a connection the graph holds; `context_builder.model_for` adapts the app model, pins `MP-light`/`MP-full` to profiles `light`/`full`, wired in `web_app.py`).
2. Done: A-304 drafted (`653336d0`): TC-CGB-049, TC-CGB-051 (through `model_for`), SMOKE-BUILDER-001 (expects `unmeasured` = definitions and facts), REQ-GA-209 (Draft) and TC-GA-209 (`builder_edit_connections.test.mjs`, no helper change), copies of requirements.md, test-spec.md, test-requirements.md. On a scratch install: TC-CGB-049 red only in its REQ-GA-209 sub-test, TC-GA-209 0 of 2, TC-GA-200 to 207 green, 051 skips, the smoke `cannot run: no login`. Open, in the note: the stored workflow's id `context.build@1` in the checks' store vs `context.build` in the run record.
3. Done: A-304 installed `ad55d795`; REQ-GA-209 built `9ce88f74` (`confirmProposed` also unmarks connections whose ends are both confirmed; TC-GA-209 2 of 2, TC-CGB-049 OK, JS 348 of 348). **Owner:** approve REQ-GA-209 (Status line in `goals/G-V4.BUILDER/requirements.md`). Small leftover: `#confirm-all-proposed` is enabled only while an item is marked, so a graph saved before REQ-GA-209 with marked connections only cannot clear them from the page (the function can).
4. Real runs, main session only, after `ListAgents` and a message to running sessions: TC-CGB-051 (`MIA_BUILDER_NETCHECK=1`, `MIA_IMAGE`; open: the throw-away container may not resolve `ollama` on `mia_default`, the owner's `deploy/.env` sets `OLLAMA_URL`) and SMOKE-BUILDER-001 on the stack. Then feedback slice 2, the current state refreshed, `implementation-log.md` T-09 row, `plan.md` status; then Verify (fresh session, Sonnet).

## Other lines
- **MIGRATION:** re-verify done (`f9fbc2f5`), verdict ticked (`5df439db`), Commit up to the merge request (`efdbb310`, `57b350b9`); the node-file move before the merge stopped on an ID collision (REQ-RUN-060, TC-RUN-060 are TINY's, TC-SLY-040 TRANSFER's); the owner chose to renumber MIGRATION's: D-582 and amendment A-246 drafted by an agent (check `git log` there), the owner installs A-246, then the move, then the owner's script and merge. The owner merges into `goal/v4` after checking Ollama (`curl http://127.0.0.1:11434/api/tags`) and asking the sessions on the living MVP; SMOKE-CONTEXT-001 is re-run after MIGRATION's import (D-863).
- **G-V4.KOKORO** proposed (D-756, `goal/v4` `9c26f246`, `specs/mia/goals/G-V4.KOKORO/goal.md`): MIA-kokoro, the core apart from the web interface; after all other subgoals, in one go; stage 1 a folder, stage 2 its own repository; proof = MIA behaves the same. Agreement box empty for the owner. Explore (Opus) later.
- REPLAY: owner's questions 8 to 11, then T-06, T-07. EDITPLUS: merge `goal/v4` in, then T-03. See `handover-2026-11-30-g-v4-lines-evening.md` on `goal/v4`.

## Rules
- Protected files change only by an amendment the owner installs. Name paths in every `git add`. Only the owner pushes (`git push -4`).

## Start prompt
```
Continue Phase 3 (Implement) of G-V4.BUILDER, task T-09, on Sonnet. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-t09.md.
First check MIGRATION's interrupted node-file move (git status / git log in goal-v4-migration) and finish it;
then hand the owner A-304 (bash tools/apply_amendment_a304.sh) and continue T-09 as the handover says. Load dev-workflow, implement-phase, agent-app. Do not push.
```
