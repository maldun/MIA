# Handover: G-V4.GRAPHSTORE.MIGRATION, A-245 installed and approved, re-verify next (2026-11-30)

Replaces `handover-2026-11-30-g-v4-migration-a245-reverify-next.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`. Plan and Implement by delegation (D-560).

## State at the end of 2026-11-30
| Item | Record |
|---|---|
| A-245 draft (R-1) | `d5cf563f`: TC-WFM-203 (d), TC-WFM-204 (A, B, A), TC-WFM-214 (c), TC-RUN-063 (library error); exact cases D-581 in `specs/mia/review-log.md`. No golden, no contract: no joint decision |
| R-2 | `ca8565bd`: `retire` with a report without `fingerprint` → `refused: cannot read the report <path>: no fingerprint`, exit 1 |
| V-7a | `d5cf563f`: the fingerprint line of `goals/G-V4.GRAPHSTORE.MIGRATION/interface.md` follows the built order |
| Evidence | implementation log, section "Second fix round (A-245, D-580, D-581)": the drafts pass on unchanged code (expected), 5 of 5 planted defects of `fix-round/defects-a245.json` caught by their new case only, the four R-1 defects not caught by the tests installed before A-245; regression set 2707 unit tests OK |
| A-245 install | `8aa288f5` (the owner's commit "installed A-245"): `tests/acceptance/test_migration_move.py`, `test_migration_run.py`, `test_migration_snapshots.py` and `goals/G-V4.GRAPHSTORE.MIGRATION/test-requirements.md` (with TR-MIGRATION-009 set to Approved by the owner) |
| Status lines | all A-245 items Approved by the owner in Emacs, 2026-11-30: TR-MIGRATION-009 (`8aa288f5`); REQ-WFM-206 and the A-245 box of `test-spec.md` (`53cb830c`); REQ-WFM-207, REQ-RUN-063, REQ-WFM-225 (`4b4fe26c`); the last two committed by the agent at the owner's request. `3a66143d` restored one word of REQ-WFM-207's History line that setting the status had changed |

## Next (fresh session)
1. **Owner:** `git push -4` if not done yet (the branch has an upstream).
2. **Re-verify (fresh session, verify-phase):** only `d5cf563f` (drafts), `8aa288f5` (the owner's install) and `ca8565bd` (R-2). Check:
   - that `8aa288f5` installs exactly the drafts of `d5cf563f` (byte for byte) and that no other protected file changed since 5dc60cc5;
   - the four cases against D-580 (1) and D-581;
   - `fix-round/defects-a245.json` with `tools/plant_defects.py` (the `tests/acceptance` paths apply as written now);
   - the R-2 refusal;
   - the V-7a text against `graph_migration.fingerprint`.

   Findings continue at R-3.
3. Then the goal's verdict: the first Verify's box in `verification-report.md` is still open. After that, Commit into `goal/v4`.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-582), amendments next A-246, deferrals TD-100 and up (none used). Re-verify findings R-3 and up.

## Start prompt
> Re-verify of the second fix round of G-V4.GRAPHSTORE.MIGRATION (A-245, R-2, V-7a). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-30-g-v4-migration-a245-installed.md`, D-580 and D-581 in `specs/mia/review-log.md`, and the section "Second fix round" of `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/implementation-log.md`; load `dev-workflow`, `verify-phase`, `agent-app`. Do not push; hand the owner `git push -4`.
