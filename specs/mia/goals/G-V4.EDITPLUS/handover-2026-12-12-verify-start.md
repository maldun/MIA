# Handover: G-V4.EDITPLUS, Verify can start (2026-12-12)

Addendum to `handover-2026-12-11-editplus-verify.md` (same folder). Read that one first: everything in it stands, except the items below, which replace its "Before Verify starts" note and its start prompt.

## What changed since the 2026-12-11 handover
| Item | State now |
|---|---|
| Head of `goal/v4.editplus` | `08f2d513` (not pushed); worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus` is clean |
| A-272 and A-273 | approved by the owner 2026-12-12 and committed in `08f2d513`: the approval box of each note ticked, A-272's agreement boxes for CONTEXT and BUILDER ticked, row A-272 added to G-V4's Joint amendments table (`specs/mia/goals/G-V4/goal.md`). The installed protected files were compared byte for byte with the staged copies under `specs/mia/amendments/A-272/` and `A-273/` before the commit: equal. The diff to `d53ee500` in `tests/acceptance/` is the six lines the notes describe |
| Who ran `apply_amendment_a272.sh --do` | still unknown (the open question of the 2026-12-11 note); the files equal the staged copies, and the owner approved them as installed |
| `Status:` lines of `A-272-note.md` and `A-273-note.md` | still say **Proposed … nothing installed**; the owner may change them. Name it in the report if they still disagree with the ticked boxes; do not edit them |
| Commits `e5d9c7af` and `d0831bcd` | outside EDITPLUS's scope: the owner asked another session to note findings F-1 (chat model calls have no timeout) and F-2 (hard-coded `HSA_OVERRIDE_GFX_VERSION` in `speak.py:437`) in `specs/mia/goals/G-V4.CHATPIPE/goal.md`, the only file they change. Not a product change; leave them out of the verification matrix |

## Environment (facts of 2026-12-12)
- The host's Ollama container `ollama` was recreated without `HSA_OVERRIDE_GFX_VERSION` (two GPU hangs with resets, 2026-12-05 and 2026-12-12; master `1302e376` makes the override opt-in). It now runs natively on gfx1101. EDITPLUS's checks use no model, so this matters only if a GPU reset shows up during a browser run: then look at `journalctl -k` for `GPU reset` before calling a red test a product fault.
- Before any real model run, look at `ListAgents` (CLAUDE.md).

## Start prompt (new session, Sonnet)
```
Verify G-V4.EDITPLUS in a fresh session. Load dev-workflow and verify-phase. Read /home/maldun/prog/Python/MIA/CLAUDE.md,
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/handover-2026-12-11-editplus-verify.md
and handover-2026-12-12-verify-start.md in the same folder, then plan.md, requirements.md, test-spec.md and implementation-log.md.
Worktree: /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus (branch goal/v4.editplus, head 08f2d513 or later); git status must be clean.
A-272 and A-273 are approved and installed in 08f2d513.
Re-run all checks in a clean environment (all goals' page and browser suites), confirm protected files unchanged except by approved amendments
(A-270, A-272, A-273), build the verification matrix, check the code against the SysML model and the specification in both directions,
run the T-01 to T-06 defect runs, work through "Things Verify should look at closely" 1 to 7, and draft the verification report.
Do not push, never edit Status lines or sign-off boxes.
```
