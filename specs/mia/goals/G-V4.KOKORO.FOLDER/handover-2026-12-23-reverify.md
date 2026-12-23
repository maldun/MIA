# Handover G-V4.KOKORO.FOLDER: F2 to F5 and F9 fixed, re-verify next, written 2026-12-23

For a **Verify** session (fresh, Sonnet; load `dev-workflow`, `verify-phase`, `agent-app-verify`).

## Where
Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-folder`, branch `goal/v4.kokoro.folder`. Not pushed, not merged into `goal/v4.kokoro` (`69c8abc5`).

## To do
1. Re-run the automated checks of `verification-report.md` (gate in a lowercase folder).
2. Review the fix commits `c79b8677`, `4ffa7f26`, `56a6a751`, `49ae8cb5`, `6d2198e6`. Note the change of the import list in `tests/test_runner_interfaces.py` (REQ-RUN-012).
3. A-370: search for code run from a text (only `sandbox_runner.py` and `toolbox.py`).
4. Update the report, then gate, then Commit into `goal/v4.kokoro`.

What was fixed: `../G-V4.KOKORO/implementation-log.md`, last section. Open for the owner: `handover-2026-12-23.md`, except the approval of REQ-KOK-046: given and recorded on 2026-12-23.

## Second round, 2026-12-23
The first re-verification is done (report). After it: `3ad3395d` (F8), `fce386e7` (README example), `2ae79d32` (F7, F12, F14). These three are not verified. Next: a fresh verifier checks them and re-runs the automated checks, then the gate.
