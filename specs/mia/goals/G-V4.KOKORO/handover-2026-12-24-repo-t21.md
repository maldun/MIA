# Handover G-V4.KOKORO.REPO, T-21 next, written 2026-12-24

For a fresh session: load `dev-workflow`, `implement-phase` and `agent-app-implement`.

## Where
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-repo`, branch `goal/v4.kokoro.repo`, created from `goal/v4.kokoro` at `d6c4e51b` (G-V4.DEPS merged, so D-1035's condition holds). Nothing is pushed; only the owner pushes.
- Python: `/home/maldun/prog/Python/venvs/mia312/bin/python`, with `PYTHONDONTWRITEBYTECODE=1`.
- This file is on `goal/v4.deps`: `git merge goal/v4.deps` brings it in (it is the only commit beyond `goal/v4.kokoro`).

## Task
`plan.md`, "T-21 to T-23: REPO (stage 2)" and "Rules for every task". Start with T-21 (the core installs on its own, still inside MIA). Its note: list every reader of `deploy/db` before the files move. Build backend `setuptools` (D-1036). New IDs only through `/home/maldun/prog/Python/MIA/id_registry.py`.

## What G-V4.DEPS changed that T-21 meets
- `requirements-core.txt` has new pins (Flask 3.1.3, lxml 6.1.1, requests 2.34.2, A-381): the project file's dependencies come from it.
- `requirements.lock` with hashes is what tests and image install; `mia312` follows it. A new dependency or version needs the owner's approval.

## Starting state
Run on `b8d55372`, the merged content before documents-only commits (feedback, not verification):
- Python: 4286 results, 4240 pass, 41 skip, 3 expected failures, 2 failures: `test_reviewctx_routes` "the branch changes no program file" (red before DEPS too), and `test_checkout_untouched` (a file was edited during the run; passed alone).
- JavaScript 404/404 and 133 pass, 33 skipped; PostgreSQL contract exit 0; `tools/quality_gate.sh` clean.

Do not edit files of the worktree while the whole set runs.

## Open for the owner
- T-22 ends with a push command for the owner (MIA-Kokoro).
- A-373: install at the start of T-23 (`bash tools/apply_amendment_a373.sh`, then `--do`). A-375: drafted after T-22. A-374 is installed.
- G-V4.DEPS: Validate is open (from an image of the merged line; listen to the voice, older indirect packages). Requirement statuses REQ-DEPS-001 to 026 still read `Approved`. GitHub alerts stay until `master` has the new versions.
