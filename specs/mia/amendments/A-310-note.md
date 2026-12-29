# A-310: the skill counts of four protected tests (G-V4.BUILDER, 2026-12-05, D-948, Verify finding V-12)

Status: **drafted; for the owner's install.**

- Finding (verification round two): the second skill file `skills/context_build_full.md` (D-947; one file per profile) makes 17 skills; four protected tests know fewer. TC-RUN-040 (`SKILL_COUNT = 16`) got 17; TC-GTB-052 and TC-WFM-186 compare every converted skill with an oracle recorded at `goal/v4`, and `ADDED_SINCE_ORACLE` names only `context_build.md`; TC-WFM-216 expects 15 (MIGRATION's test, merged in; it was already red with the first builder skill). All four are green on `goal/v4`. A-300 and A-307 covered the first skill only.
- Change (copies in `A-310/tests/`; no requirement or test-spec text changes):
  - `tests/helpers/rules_graphs.py`: `SKILL_COUNT` 17; `ADDED_SINCE_ORACLE` = `("context_build.md", "context_build_full.md")`, comment says why.
  - `tests/acceptance/test_migration_writers.py` (TC-WFM-216): the assert counts the `*.md` files of `skills/` instead of the fixed 15; docstring and comment follow. The test's purpose (no workflows row after `sync_skills`, no writer of the document form) is unchanged.
- Install: `bash tools/apply_amendment_a310.sh` (diff), then `--do` (copies, runs the four tests); commit as "plan: A-310 installed". No code change; no Implement task.
- Checked before drafting: the drafts, run in the real repository, give OK for all four tests (see the report of the drafting session).

## Open points for the owner
1. TC-WFM-216 counts the skills of the folder (so a later skill needs no amendment of this test). Alternative: a fixed 17, which asks for an amendment with every new skill (as TC-RUN-040 does, by design: it states the number).
2. TC-RUN-040's own docstring still says "each of the 15 converted skill graphs" (its assert uses `SKILL_COUNT`); not changed here, as the file is not touched.
3. TC-WFM-216 belongs to MIGRATION's goal; its test file is changed in BUILDER's line of work because the second skill file arrives here (as A-300 did for TC-RUN-040).
