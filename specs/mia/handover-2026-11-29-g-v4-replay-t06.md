# Handover: G-V4.REPLAY T-06, the contract check, the seeded measure, the move (2026-11-29, written ahead)

For the session after REPLAY's T-03 and T-04 (T-06 depends on both, not on T-05; plan.md). Branch `goal/v4.replay`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay`. Supervised; one task per session. Written while T-03 is still running: check the state in `specs/mia/goals/G-V4.REPLAY/implementation-log.md`. T-05 and T-06 may run one after the other in either order; T-06 changes `playback.js`/`comparison.js` only where a difference is found, T-05 changes `replay.js`/`viewer.js`: they can run in parallel only if T-06 finds nothing to change (decide when starting).

## Preconditions (stop if one fails)
1. T-03 (span, jumps, boundary check) and T-04 (comparison, `difference`) done; TC-GA-105 and 106 were run by them as feedback: read their logs (which differences, if any, they saw).
2. postgres:16 present locally (`podman image exists docker.io/library/postgres:16`); **never pulled**.

## T-06 (plan.md)
- **Implements** REQ-GA-128 to REQ-GA-131 (group CC, `specs/mia/goals/G-V4.REPLAY/requirements.md` lines ~546 to ~598):
  - 128 the page's playback equals the backend's `apply_change` (TC-GA-105);
  - 129 the page's difference equals the backend's `derive` (TC-GA-106);
  - 130 every version explained without a gap on the 20 seeded graphs, seeds 1 to 20 with the minimum counts (TC-GA-107; D-699, D-713);
  - 131 the same playback after a move files → postgres:16 → files (TC-GA-108; TR-REPLAY-011).
- **Tests to turn green:** TC-GA-105, 106, 107 (`tests/acceptance/test_replay_contract.py`; the runner `tests/helpers/replay_contract_runner.mjs` runs the page modules under Node), TC-GA-108 (`tests/acceptance/test_replay_move.py`).
- **Touches:** `graph_app/playback.js` and `graph_app/comparison.js` **only** where the contract check finds a difference to the backend; each difference gets a unit test in `tests/js/` first (CLAUDE.md); nothing else.
- **Must not touch:** protected material (the generator `tests/helpers/replay_generator.py`, the golden store, the runner, the sequences, the fault wrapper); **the backend**: a difference is fixed on the page side, never by changing `apply_change` or `derive`. If the backend seems wrong, stop and report (a finding for the owner, not a page workaround).
- **Done when:** the four checks green; **TR-REPLAY-013** (as amended by D-718): `defects/T-06.json` with "the fit check taken out" and "the boundary check always saying identical" → TC-GA-105 caught, "the comparison listing the records in between" → TC-GA-106 caught, run with `plant_defects.py`'s baseline and logged; the seeded measure's counts recorded (A-250 recorded 36 restores, 27 derived saves, 46 `change_header`, 119 with a reason, 112 without on seeds 1 to 20); **a failing TC-GA-107 on a shortfall of the generator's counts is reported, never answered by other seeds** (D-699, D-713; CLAUDE.md: never change seeds or n to make a check pass); IF-104 suites, node suite green except T-05/T-07's REPLAY checks; unit suite alone at the end (`/home/maldun/prog/Python/venvs/mia312/bin/python -m unittest discover -s tests`).

## Notes
- **PostgreSQL:** TC-GA-108 starts its own throw-away postgres:16 under podman (data on tmpfs). Other sessions use podman (CONTEXT's T-07 regress, the MIGRATION session, TINY): on a port or container clash, or a "layer not known" cache error, re-run that test alone once and log both runs.
- No model step. Do not merge into `goal/v4` (a `/review` may run on the living MVP; merges into `goal/v4` refresh it).
- The contract check is REPLAY's guarantee that the page never says something the backend would not (D-691: no backend part); its evidence matters most for Verify: keep the counts and the zero-difference result in the log.
- **Numbers:** REPLAY's block D-840 to D-854 (D-840, D-841 taken); record none yourself, questions to the owner.

## Start prompt
```
Implement G-V4.REPLAY T-06 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-replay.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-replay-t06.md, specs/mia/goals/G-V4.REPLAY/plan.md (T-06),
test-requirements.md (TR-REPLAY-004, 005, 009, 011, 013), D-691, D-699, D-710, D-713, D-718 in specs/mia/review-log.md
and implementation-log.md; load dev-workflow and implement-phase. Check first that T-03 and T-04 are done and
postgres:16 is local; stop if not. Never change the backend or the seeds. Take no decision number. Do not push.
```
