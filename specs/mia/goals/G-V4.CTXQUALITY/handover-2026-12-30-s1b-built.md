# Handover G-V4.CTXQUALITY, 2026-12-30 (Implement: slice S1b built, Verify of S1b next)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. The commits of 2026-12-30 from `b4cf301a` on are local (the owner pushes with `push -4`). Supersedes `handover-2026-12-30-s1b-backend.md`; its "Facts and traps" still hold. Details of every task: `implementation-log.md`, section "Slice S1b, page tasks".

## Done
- T-S1b-04 (`b4cf301a`) New graph form, T-S1b-06 (`cc7afe57`) Shift-drag, T-S1b-05 (`2cb603c9`) labels, T-S1b-07 (`f39c1cce`) later lines, T-S1b-08 regression; regression fix `e3cb751a`; model `53216aed`.
- Amendments: A-348 (title in place of a missing name; installed and agreed by the owner), A-410 (fake DOM; approved by the owner, executed by the agent). Decision D-1087. Feedback FB-032 (label field per category, later).
- Numbers: block A-410 to A-419 given by the owner on 2026-12-30, A-411 next; D-1088 next.

## Before Verify
1. **Core README** (owner): `bash /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality/tools/apply_core_readme_limits.sh` (look), `--do`, commit and push in the core. TC-KOK-013 is green only after a pin move of MIA; the CODE goal changes the core too (`2e2f5e3` on its core branch), so one pin move for both is worth considering.
2. **Image with the pinned core:** six container browser modules use `localhost/mia:latest` (older core).
3. **Not run yet:** `test_delivery_on_stack.py` (loads a model: `ListAgents`, message to the sessions; the unload fix `76a2ef78` is only on master), `test_smoke_in_stack.py`, `test_deploy_current.py`, `tools/contract_postgres.sh`.
4. Verify in a fresh session on Sonnet (`verify-phase`, `agent-app-verify`); no eval criterion belongs to S1b.

## For the verifier
- Behaviour no requirement names is listed per task in the log (Escape closes the form, "relation: none", no relation labels in a playback, selection box of a Shift-drag from empty ground).
- TC-GA-163 failed twice in early runs of T-S1b-06 and never again (23 passes); suspected timing weakness of its helper, not proven.
- `tests/js/graph-new-form.test.mjs` was red first only as a whole module; TR-CTQ-024 asks that each protected check can fail.

## Open for the owner
- A look at the page at 1280 x 800: a connection's relation line needs scrolling in the selection box; long names (limit 50) make the whole picture small; a new graph can be below the visible part of the list.
- Carried over: the Status of REQ-API-107 after A-408 (and now of REQ-GA-215 after A-348); the "waiting" State text of rows A-400 to A-409 in `goals/G-V4/goal.md`; FR-153 against FR-152 and the scope of FR-153; a deferral for "two server processes create one ID" (TD-180 to 189); the note "editor plus `from_version` 0" with the next amendment of IF-302 or IF-104.
