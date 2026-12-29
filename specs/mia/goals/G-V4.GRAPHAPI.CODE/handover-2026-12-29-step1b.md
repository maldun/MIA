# Handover: CODE Plan, step 1b done and reviewed, THR-013 written (2026-12-29)

Line `goal/v4.graphapi.code`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code`. Plan continues on Sonnet. Not pushed. `KOK/` = `/home/maldun/prog/Python/MIA-Kokoro` at pin `7cf20eb`.

## Done this session (commits since the re-check handover)
- `26330c2c` goal/v4 merged in (conflict in `goal.md` resolved: Order line plus detailed Depends on).
- `1f030f07`, `aa1a9435`: `goal.md` and `high-level-spec.md` re-checked against the core (places in `KOK/`, IF-104 v3, IF-203 v5, THR-013 draft-node finding); D-733 to D-735 in `specs/mia/review-log.md`.
- `6706f2e0`: gate 1 (goal and scope) passed by the owner 2026-12-29, agreement box ticked; step 1b draft `requirements.md`, REQ-CODE-001 to 020 (IDs from the shared register, kept when they move).
- `ac7e3ed5`, `7558f702`, `76ccffe4`, `98e4ed12`, `c9fb34f9`: group review ST, RF, CT, MK, TR, all approved by the owner (log: `specs/mia/goals/G-V4.GRAPHAPI.CODE/review-log.md`). Fixes made before verdicts: 007 criterion (contradicted 015), 008 wording, 012 and 014 criteria, 017 refusal clause moved to 002.
- `95ea08d3`: THR-013 and TB-graphcode in `specs/mia/threat-model.md`; RT-035 to RT-040 reserved (deterministic tests, not suite cases).

## Decisions of this session
D-733 requirements live in MIA-Kokoro `specs/requirements.md`; no pin move decided now: plan and implement in a safe worktree, then move changes to core or MIA; each pin move is the owner's. D-734 draft library nodes trusted on the graph path: accepted for now, revisit later. D-735 order CODE before CHATPIPE stands (D-757).

## Open
1. All 20 requirements still `Status: Draft`: Approved is the owner's (`requirement_set_status`, or ask the agent to run it and record who asked). Check afterwards for leftover brackets.
2. Contradiction to settle: D-733 says MIA-Kokoro `specs/requirements.md`, but that file's header says it is a copy of MIA's text, maintained in MIA. The draft lives in the goal folder under REQ-CODE until it is clear which change belongs to the core; ask the owner: keep REQ-CODE or map to REQ-KOK numbers when moving.
3. HLS approval box (`high-level-spec.md`) unticked; owner's tick or word.
4. Amendments A-260 (IF-104, REQ-API-027/028), A-261 (REQ-RUN-017), A-262 (IF-203), A-263 (IF-302 table `step_trust`) not written (`amendments.py`; protected files change only by the owner's install script).
5. `agent_check.py` A8: 12 expected errors for THR-013 (REQ-CODE not in `specs/mia/requirements.md`; RT-035 to 040 not tagged in a suite). They clear when the requirements move and the tests exist.
6. `goal_check.py --spec-dir specs/mia` reports 599 errors, none checked as CODE's.

## Next steps of Plan (owner suggested order: architecture next)
Step 2 architecture and agent view (TB-graphcode `@TrustBoundary`, `step_trust` table, code tool part); `req_graph.py`, `trace_check.py`; step 3 `test-spec.md` with scenarios and `test-requirements.md`; step 4 red tests (cross-goal check against other goals' protected tests, e.g. TC-IF-104-19, REQ-RUN-017 tests); step 5 `plan.md` (deploy command, slices, relax checkpoint). Protected paths (`tests/acceptance/`, `contracts/`, `specs/mia/test-requirements.md` ...) are deny-listed for edits: hand the owner patch plus install script.

## Rules
IDs: D-720 to D-749 (used to D-735), A-260 to A-269, THR-013 done; others from `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`. No model needed. Do not touch `goal/v4.builder` files. Commit with named paths; never push.
