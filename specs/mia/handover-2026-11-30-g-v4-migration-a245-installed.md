# Handover: G-V4.GRAPHSTORE.MIGRATION, A-245 installed (not committed), status lines and re-verify next (2026-11-30)

Replaces `handover-2026-11-30-g-v4-migration-a245-reverify-next.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`. Plan and Implement by delegation (D-560).

## State at the end of 2026-11-30
| Item | Record |
|---|---|
| A-245 draft (R-1) | `d5cf563f`: TC-WFM-203 (d), TC-WFM-204 (A, B, A), TC-WFM-214 (c), TC-RUN-063 (library error); exact cases D-581 in `specs/mia/review-log.md`. No golden, no contract: no joint decision |
| R-2 | `ca8565bd`: `retire` with a report without `fingerprint` → `refused: cannot read the report <path>: no fingerprint`, exit 1 |
| V-7a | `d5cf563f`: the fingerprint line of `goals/G-V4.GRAPHSTORE.MIGRATION/interface.md` follows the built order |
| Evidence | implementation log, section "Second fix round (A-245, D-580, D-581)": the drafts pass on unchanged code (expected), 5 of 5 planted defects of `fix-round/defects-a245.json` caught by their new case only, the four R-1 defects not caught by the tests installed before A-245; regression set 2707 unit tests OK |
| **A-245 install** | run by the owner (`tools/apply_amendment_a245.sh --do`), **not committed**: changed in the worktree are `tests/acceptance/test_migration_move.py`, `test_migration_run.py`, `test_migration_snapshots.py` and `goals/G-V4.GRAPHSTORE.MIGRATION/test-requirements.md`. These are the owner's changes; an agent never stages them |
| **Status lines, open (owner)** | `requirements.md`: REQ-WFM-206 (line 138), 207 (151), REQ-RUN-063 (406), REQ-WFM-225 (473), each `Draft (acceptance criterion extended by A-245; Approved before)`; `test-requirements.md`: TR-MIGRATION-009 (`Draft (defect list extended by A-245 …)`); `test-spec.md` line 312: the A-245 box |

## Next (fresh session)
1. **Owner:** commit the install as the owner (`test: MIGRATION A-245 installed`, no agent co-author). Before the commit, check that `git status` shows only the four files above.
2. **Owner:** set the five status lines and tick the A-245 box in Emacs. Commit them yourself, or ask the agent to commit them for you, as in `32820296` ("Committed by the agent at the owner's request").
3. **Owner:** `git push -4` (the branch has an upstream).
4. **Re-verify (fresh session, verify-phase):** only `d5cf563f`, the install commit and `ca8565bd`. Check:
   - the four cases against D-580 (1) and D-581;
   - `fix-round/defects-a245.json` with `tools/plant_defects.py` (after the install, the `tests/acceptance` paths apply as written);
   - the R-2 refusal;
   - the V-7a text against `graph_migration.fingerprint`.

   Findings continue at R-3. Before the verdict, check that the status lines of step 2 are set.
5. Then the goal's verdict: the first Verify's box in `verification-report.md` is still open. After that, Commit into `goal/v4`.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-582), amendments next A-246, deferrals TD-100 and up (none used). Re-verify findings R-3 and up.

## Start prompt
> Re-verify of the second fix round of G-V4.GRAPHSTORE.MIGRATION (A-245, R-2, V-7a). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-30-g-v4-migration-a245-installed.md`, D-580 and D-581 in `specs/mia/review-log.md`, and the section "Second fix round" of `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/implementation-log.md`; load `dev-workflow`, `verify-phase`, `agent-app`. First check that the A-245 install is committed and the status lines are set; if not, stop and ask the owner. Do not push; hand the owner `git push -4`.
