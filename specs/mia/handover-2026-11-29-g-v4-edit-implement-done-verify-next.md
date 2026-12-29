# Handover: G-V4.EDIT Implement done, Verify next (2026-11-29)

For the session that verifies G-V4.EDIT. It must be a **fresh, independent** session that never saw the implementation chats (verify-phase). Read `CLAUDE.md` and this file only as a pointer; the evidence comes from the plan package and your own runs.

## State
- Branch `goal/v4.edit`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit`, tasks T-01 to T-07 done (`c3c676ba` .. `f3e022ec`), Implement recorded in `specs/mia/goals/G-V4.EDIT/goal.md`.
- Red tests at tag `plan-baseline-edit` (`dc68a738`); amendments after the gate: A-211 (before Implement), **A-212** (Tab past the last control in the headless browser, D-679, installed `0dc5bc6e`).
- Decisions during Implement: D-676 (viewer `onConnect`), D-677 (`[data-later=EDIT]` line stays), D-678 (REQ-GA-067 corrected, re-approved), D-679 (A-212).
- The implementing sessions' runs (feedback only, not evidence): whole unit suite 2667 tests with one known flake (`test_checkout_untouched` hit by a commit landing mid-run, green alone); JS 276/276; acceptance node 26/26; contract node 39 pass, 29 skipped by design; `test_graph_edit_browser.py` 11/11 in 3 runs; VIEW browser 8/8; IF-104 v1/v2/v3 10/33/15; SMOKE-EDIT-001 green locally; image contains the new modules.
- Open questions for Verify are listed per task in `specs/mia/goals/G-V4.EDIT/implementation-log.md` (T-02 stricter `change_header` check than the mock; T-04/T-05/T-06 unspecified texts and behaviours; T-05 point 3: after a `type` change the old type's values stay in the step, which the closed types will refuse at the next check; T-06: status bar says "read-only" while editing).
- Not pushed yet: the owner pushes `git push -4 origin goal/v4.edit`.

## Next free numbers
EDIT: D-680 (range D-660 to D-689), A-213.

## Start prompt (Verify)
> Verify G-V4.EDIT in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`) as a fresh, independent reviewer. Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-g-v4-edit-implement-done-verify-next.md`, then the plan package in `specs/mia/goals/G-V4.EDIT/` (goal, high-level spec, requirements, test-spec, test-requirements, page-interface-note, plan, implementation-log) and the amendments A-210, A-211, A-212. Load dev-workflow and verify-phase. Check that the protected material equals `plan-baseline-edit` except the approved amendments (TR-EDIT-007), re-run every check as its test requirements demand on the venv `mia312`, build the verification matrix, compare the code with the SysML model and the spec in both directions, and draft `verification-report.md` with an empty sign-off box. No model runs. Do not push.
