# Handover G-V4.KOKORO, SEAMS done, 2026-12-20 (third of the day)

For a fresh session. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-seams`, branch `goal/v4.kokoro.seams` (cut from `goal/v4.kokoro`); only the owner pushes (`git push -4`, `-u` if no upstream). This file follows `handover-2026-12-20-plan-2.md`. Read first: `CLAUDE.md`, the memory index, `plan.md`, `implementation-log.md` (T-00 to T-06 and the SEAMS gate summary), the notes `specs/mia/amendments/A-352..A-358-note.md`.

## State
| Item | State |
|---|---|
| SEAMS T-00 to T-06 | done and committed (last product commit `31e461c7`); root suite green except load timeouts (`test_shutdown*`, `test_checkout_untouched`: pass alone) and the known TC-RCX-013 |
| SEAMS gate | owner accepted 2026-12-20 (signs `Accepted by` with `M-x requirement-sign`); merging `goal/v4.kokoro.seams` into `goal/v4.kokoro` is commit-phase work, not done |
| Amendments installed | A-352 (TC-IF-411-03), A-353 (IF-406/407 real sides, corpus registry), A-354 (IF-408), A-355 (IF-409), A-356 (IF-406 v3), A-357 (protected importers, TC-IF-409-02), A-358 (TC-RUN-065) |
| IDs | D block D-1020..1039 (used D-1020, 1021, 1022); A: A-359 free, new block A-360..369; waiting for D numbers: decisions of 2026-12-19 (TC-KOK-012 reading, binding policy, REQ-KOK-005/014 fixed, pip-audit scope, no jscpd, audit stays red) and 2026-12-20 (the cut, living store copy by the agent, hash-only reference, A block) |
| Red on purpose | `test_kokoro_quality` (FOLDER T-11, then only `audit` until the dependency goal moves Flask, lxml, requests), `test_kokoro_web_part` (TC-KOK-003, FOLDER T-17), `test_reviewctx_routes` TC-RCX-013 (branch changes product files) |
| Left for later subgoals (owner) | the bridge in `mia_registrations.py`, Toolbox and Harness built but unused by MIA (to be enriched), two MIA words in the harness (needs an IF-407 hook) |

## Next
1. Owner: sign SEAMS (`M-x requirement-sign`), then commit-phase: merge SEAMS into `goal/v4.kokoro` (agent-app-commit and commit-phase skills; re-run the quick checks on the updated branch).
2. FOLDER (T-11 to T-18, unsupervised): T-11 creates the package `mia_kokoro` with the graph machinery; first write nothing new; checks TC-KOK-008 (before T-15), TC-KOK-009 (before T-18), TC-KOK-013 (during T-18) each as its own amendment from A-359 / A-360..369 (drafts staged in the scratchpad, owner installs with one `! bash` line, see memory "patches as one-line scripts").
3. Working pattern that worked: `mia-implementer` with a full brief per task, main session reviews, commits, drafts amendments (validated on a detached `git worktree add --detach`, never a plain export: the fixtures check "tracked"), hands one `! bash <script>` line that installs, checks (last output line must be a plain `OK`), commits with named paths.

## Facts that bit this session
- `git worktree add` from a nested cwd created the worktree inside another one: always pass the full path.
- Protected deny rules also match `specs/mia/amendments/A-nnn/tests/...`: stage drafts in `$CLAUDE_JOB_DIR/tmp`, the owner copies.
- A script that greps for "skipped" matches its own header: test `tail -1 == OK` instead.
- MIA's records keep plain names only because `record_tables.table_set` passes `namespace=""`.
- Shared Ollama: other sessions announce real runs by message; KOKORO's checks need no model.
