# Handover: G-V4.GRAPHSTORE.MIGRATION, re-verify done, A-245 round next (2026-11-29)

Replaces `handover-2026-11-29-g-v4-migration-reverify-next.md` (kept as history). Line of work `goal/v4.graphstore.migration`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration`. Plan and Implement by delegation (D-560).

## State
| Item | Record |
|---|---|
| Re-verify of the A-244 round | `goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md`, section "Re-verify of the fix round (A-244)": the fixes of V-1 to V-4, V-6, V-7b, V-8, V-9 verified; findings R-1, R-2, V-7a (still open) |
| Owner's answers | D-580 in `specs/mia/review-log.md`: R-1 → acceptance cases by amendment A-245; R-2 → fixed in the same round; V-7a → interface text to the built order |
| Owner, still open | Status lines of A-244 (REQ-WFM-206, 207, 211, 225, 234, REQ-RUN-063, REQ-RTB-040, TR-MIGRATION-001, 009, 010, the A-244 box of `test-spec.md`); the tick of the re-verify box in the report |
| Re-verify scratch | `/home/maldun/.claude-work/jobs/0c1f13f9/tmp/rv/` (clean clones, `my-defects.json`, `my-defects2.json`, `scripts/repro_reverify.py`, regression logs); scratch, not kept |

## Next round (fresh session: Plan step for A-245, then Implement)
1. **A-245 draft** (Plan, by delegation; one commit `plan: MIGRATION A-245 drafted (R-1)`; installed by the owner with `tools/apply_amendment_a245.sh --do`). Four cases, each red when its wrong variant is planted. Write these planted defects in `fix-round/defects-a245.json`:
   - TC-WFM-204: old versions A, B, A moved twice give stored A, B, A (wrong variant: compared with the first old version).
   - TC-WFM-203: a record refused only in version 2 of a graph (empty author there) saves nothing and names that graph `schema source_author` (wrong variant: records checked for version 1 only).
   - TC-WFM-214: `migrate` entries for old versions 1 and 2, and a snapshot item for old version 3 (not kept), restore the stored version made from old 2 (wrong variant: `min` instead of `max`). Add an IF-203 v4 golden only if needed; that would make A-245 a joint decision through the owner's install, as with A-244.
   - TC-RUN-063: an error of the library's `resolve` still raises and is not taken for `store_error` (wrong variant: the catch moved around the library lookup).
   - REQ-WFM-203/204/207, REQ-WFM-206, REQ-WFM-225, REQ-RUN-063: acceptance criteria extended (Draft until the owner approves); TR-MIGRATION-009 Applies to extended.
   - Expected on the current code: all four cases **green**, because the code is right (R-1 is a gap of the checks only). The drafts are shown able to fail by their planted defects, not by a red run.
2. **R-2** (Implement): `migrate._readable_report` also refuses a JSON object without `fingerprint`: `refused: cannot read the report <path>: no fingerprint`, exit 1. Failing unit case first in `tests/test_migrate_documents.py`.
3. **V-7a** (Plan text, same commit as the draft): in `goals/G-V4.GRAPHSTORE.MIGRATION/interface.md`, the `fingerprint` line says the rows are sorted by `json.dumps(row, sort_keys=True)`, not by `[table, id, version]`.
4. Regression set, `plant_defects.py` for `fix-round/defects.json` and `defects-a245.json`, implementation log section "Second fix round (A-245, D-580)", handover for the re-verify of this round only.

## Numbers
MIGRATION's block: decisions D-561 to D-599 (next D-581), amendments next A-245 (then A-246), deferrals TD-100 and up (none used). Re-verify findings R-3 and up.

## Start prompt
> Second fix round of G-V4.GRAPHSTORE.MIGRATION (A-245 draft by delegation, then Implement). Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-migration` (branch `goal/v4.graphstore.migration`). Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-g-v4-migration-a245-next.md`, D-579 and D-580 in `specs/mia/review-log.md`, and the section "Re-verify of the fix round (A-244)" in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md`; load `dev-workflow`, `plan-phase`, `implement-phase`, `agent-app`. Hand the owner the install command of A-245; do not push; hand the owner `git push -4`.
