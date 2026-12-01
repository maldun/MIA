# Handover: G-V4.TINY, Implement next (2026-11-29)

Plan of G-V4.TINY is done: goal agreed (both agreement rows signed), requirements REQ-RUN-050 to 060 approved, test spec and test requirements approved (D-812), plan signed (`goals/G-V4.TINY/plan.md`, Plan gate). Decisions D-810 to D-812; number blocks of TINY: D-810 to 819, A-280 to 289, TD-140 to 149.

## Before Implement starts (the owner)
1. Install the red tests and the test requirements (protected; the agent cannot write them): `bash tools/apply_amendment_a280.sh --do`, expected last line `FAILED (failures=10, errors=1)`.
2. Commit and tag: `test: acceptance tests of G-V4.TINY (red), A-280`, tag `plan-baseline-tiny`.

## For the implementing session
- Line of work `goal/v4.tiny`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny`. **Unsupervised**: no gates inside; any amendment goes to the owner (Accepted by, at the merge).
- Tasks T-01 to T-03 of `plan.md`, in order. The interface the red tests fix is in `plan.md`, "Interface fixed by the red tests".
- Facts from Plan worth knowing:
  - `pipeline_model.OllamaModel` resolves a skill's profile through `comm._profiles`, so a `tiny` entry there is enough for the lookup; memory_write (`web_app.run_memory_skill`) must use it only while `comm.profile == "tiny"` (REQ-RUN-059, the options with `num_gpu` included, D-811).
  - The expression lines (`web_app.py` around line 204) and the time update already follow `comm.version`; REQ-RUN-058 needs no change there, only the switch.
  - `tests/test_chat_backend.py` fixes the command set (`test_commands_are_listed_once`): update it in T-02 (not protected).
  - `tests/test_config.py` requires every config key in the README.
- T-03 is a real model run (about 30 minutes, MP-light and MP-tiny on the shared Ollama server): `ListAgents` first and tell running sessions. Dev cases only; the holdout lines of `memory_sample.jsonl` stay unread (TR-TINY-005).
- Do not push; hand the owner `git push -4`.

## Start prompt
> Implement G-V4.TINY. Read `CLAUDE.md`, `specs/mia/handover-2026-11-29-tiny-implement-next.md` and `specs/mia/goals/G-V4.TINY/plan.md`; load `dev-workflow`, `implement-phase`, `agent-app`, `agent-app-implement`. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny` on `goal/v4.tiny`. Check that `plan-baseline-tiny` exists and `tests/acceptance/test_tiny_profile.py` is red; then T-01, T-02, T-03, one commit each, findings in `goals/G-V4.TINY/implementation-log.md`.
