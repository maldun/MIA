# Handover 2026-12-26: repeat the parent Verify of G-V4.KOKORO for T-24 (fresh session)

Start with: "repeat the parent Verify of G-V4.KOKORO for T-24, read /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro/specs/mia/goals/G-V4.KOKORO/handover-2026-12-26-verify-t24.md"

Load `verify-phase` and `agent-app-verify`. The session that wrote this file implemented T-24, so what it ran below is information, not your evidence.

## Scope
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`, branch `goal/v4.kokoro` at `d4f1a499` or later (docs only after it); not pushed. Core: MIA-Kokoro `7cf20eb` (pushed).
- Since the last Verify (`737f0c51`, `verification-report.md`): F-1 (A-378), F-3 (REQ-KOK-052, 053, TC-KOK-020, T-24; A-379, A-390), D-1060 to D-1062. F-2 and F-4 to F-9 are untouched.
- MIA program changes: `source_trust.py`, the pin (`requirements.txt`, `requirements.lock`, `core-version.md`), 69 files removed. Core changes: `git -C /home/maldun/prog/Python/MIA-Kokoro show 7cf20eb`.
- `skills/` and `library/` moved, so "no eval criterion applies" must be re-judged: the previous report's reason ("unchanged") no longer holds, the files are byte-identical in the core. Check that. No holdout is opened by an agent.

## To judge
- D-1061 (2) accepts four behaviours that no requirement states.
- `tools/check_baselines.py`, the `conv-*` stages (stage 4 was not run for the parent before) and `skill_converter.conversion_records` now meet MIA's folder plus the core's entries, or MIA's folder only: check which, and whether that narrows a check.
- Some protected tests pass but see only MIA's files (A-390 note).
- `pip install -r` keeps an old core in an existing venv, because its version number does not change; `pip install --force-reinstall --no-deps "$(grep '^mia-kokoro' requirements.txt)"` moves it. Runbook or core version number: a finding to route.
- `localhost/mia:latest` still holds the old core. `localhost/mia:pip-cache` was built from this branch.
- `tests/test_tailscale.py`: one case runs the real `tailscale serve` (TD-62), which hangs; keep a stub `tailscale` first in `PATH` or leave that case out, and say so.

## What the implementing session ran (2026-12-26, `mia312`, stub `tailscale` in PATH, each module on its own)
- 262 unit modules (without `test_tailscale.py`) and 139 acceptance modules, sub-folders included: red only `test_reviewctx_routes` TC-RCX-013 (red before this goal). `test_skill_path_doc` failed under the stub PATH (system `python`) and passes with the venv's `bin` in PATH.
- Modules naming `localhost/mia:latest` ran with `MIA_IMAGE` set to `localhost/mia:pip-cache`.
- 15 modules report skips, among them IF-411 (needs `MIA_TEST_DATABASE_URL`, run it by hand as before).
- JavaScript 404/404. MIA-Kokoro at `7cf20eb`: 351 tests, quality gate clean.
- Not run: PostgreSQL contract script, SysML, trace and decomposition checks, gate and audit of the MIA side, clean clone and fresh venv, stage 4.
