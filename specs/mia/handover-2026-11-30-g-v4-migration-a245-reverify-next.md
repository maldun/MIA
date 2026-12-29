# Handover: G-V4.GRAPHSTORE.MIGRATION, second fix round done, A-245 install and re-verify next (2026-11-30)

Replaces `handover-2026-11-29-g-v4-migration-a245-next.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`. Plan and Implement by delegation (D-560).

## State
| Item | Record |
|---|---|
| A-245 draft (R-1) | `d5cf563f`: TC-WFM-203 (d), TC-WFM-204 (A, B, A), TC-WFM-214 (c), TC-RUN-063 (library error) in `goals/G-V4.GRAPHSTORE.MIGRATION/red-tests/acceptance/`; `specs/mia/amendments/A-245/test-requirements.md` (TR-MIGRATION-009 defect list); exact cases D-581. No golden, no contract: no joint decision |
| R-2 | `ca8565bd`: `retire` with a report without `fingerprint` → `refused: cannot read the report <path>: no fingerprint`, exit 1 |
| V-7a | `d5cf563f`: `interface.md` fingerprint line follows the built order (`json.dumps(row, sort_keys=True)`) |
| Evidence | implementation log, section "Second fix round (A-245, D-580, D-581)": drafts green on unchanged code (expected), 5 of 5 planted defects of `fix-round/defects-a245.json` caught by their new case only, the four R-1 defects NOT CAUGHT by the installed tests; `fix-round/defects.json` 10 of 10; regression set 2707 unit tests OK |
| Owner, open | install A-245; Status lines REQ-WFM-206, 207, 225, REQ-RUN-063, TR-MIGRATION-009; the A-245 box in `test-spec.md` |

## Next
1. **Owner:** `bash tools/apply_amendment_a245.sh` (look), then `bash tools/apply_amendment_a245.sh --do` (installs 3 acceptance files and the goal's `test-requirements.md`, runs them: expected OK, then the planted defects: none NOT CAUGHT); commit `test: MIGRATION A-245 installed` (the owner's commit, no agent co-author).
2. **Re-verify (fresh session):** only `d5cf563f`, the install commit and `ca8565bd`; see "Open questions for Phase 4" of the implementation log. Re-verify findings continue at R-3.
3. Then the goal's verdict (the first Verify's box in `verification-report.md` is still open) and Commit into `goal/v4`.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-582), amendments next A-246, deferrals TD-100 and up (none used). Re-verify findings R-3 and up.

## Start prompt
> Re-verify of the second fix round of G-V4.GRAPHSTORE.MIGRATION (A-245, R-2, V-7a). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-30-g-v4-migration-a245-reverify-next.md`, D-580 and D-581 in `specs/mia/review-log.md`, the section "Second fix round" of `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/implementation-log.md`; load `dev-workflow`, `verify-phase`, `agent-app`. Do not push; hand the owner `git push -4`.
