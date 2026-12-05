# A-307: REQ-WFM-060 and TC-WFM-060 made general (G-V4.BUILDER, 2026-12-01, D-945 (3), Verify finding V-3)

Status: **drafted; for the owner's install.**

- Finding: TC-WFM-060 expects exactly the 15 skills of v0.1.0 and splits them into six and nine; `context_build` is the 16th and is neither. The owner wants no new class of skills (D-945 (3)): the rule must cover any skill.
- Change (in `A-307/`):
  - `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`: **REQ-WFM-060** now says "each skill file of the skills folder": its form (old or converted) and either suite, run, pins and verdict or the reason it has none; the acceptance criterion names no count and no class; a reason that names the user interface also says it is revisited in another goal.
  - same folder, `test-spec.md`: **TC-WFM-060** row and section rewritten (every file of `skills/`; a copy with one more skill that no table knows; the check shown able to fail).
  - `tests/acceptance/test_skill_conversion.py` (protected): `ALL_SKILLS` and `SIX` are gone; the class `RecordOfTheCheck` has three tests built on a new function `record_problems(records)` (names the skills with no form, with neither record nor reason, or with a user-interface reason that lacks the revisit): (1) the records of `skills/` equal its files and `record_problems` is empty; (2) a copy of `skills/` plus a planted `planted_skill.md` must give `["planted_skill"]`; (3) hand-made records show the check fails where it should. Shown with the draft (scratch copy, no model): (1) and (3) green, **(2) red** until Implement changes the code (today `conversion_records` gives every unlisted skill the user-interface reason, so the planted skill passes).
  - No file in `skills/` is drafted: the records are not stored there, `conversion_records` computes them from the folder listing and two tables in `skill_converter.py`.
- Install: `bash tools/apply_amendment_a307.sh` (diff), then `--do` (it runs the three tests; one is red by design); commit as "plan: A-307 installed".
- **Implement afterwards** (code under test must change, `skill_converter.py`, outside the amendment): in `conversion_records`, a skill that is not in `SUITE_OF` gets its reason from a table of reasons (the nine keep `UI_REASON`; `context_build` gets e.g. "new in G-V4.BUILDER, no earlier form to be equivalent to" and form `converted`); a skill in neither table gets `{"form": "old"}` with no reason (not the default `UI_REASON`), so that the check names it. Test 2 above is the red test for it. This is the 16th-skill fix that makes TC-WFM-060 green again.

## Open points for the owner
1. **Where the reason lives.** Drafted: a table in `skill_converter.py` (no skill file changes). Alternative: a line in the skill's front matter (`conversion_reason:`), so a new skill brings its own reason; that needs the loader to accept the key and a version bump of the skill. Proposed: table now, front matter if skills keep being added.
2. **`context_build`'s form**: proposed `converted` (it exists only as the stored graph `context.build@1`, no old form; D-945 (2) makes it run through Core). `old` would be wrong, there is no old runner for it. The exact reason text is the owner's.
3. **UI wording rule** is kept by the reason text ("user interface" implies "another goal" or "later goal"), not by a list of skills; the nine are not named in the test any more.
4. The changed REQ-WFM-060 is still `Approved` in the draft (no Status line touched): it needs the owner's approval again (History says so).
