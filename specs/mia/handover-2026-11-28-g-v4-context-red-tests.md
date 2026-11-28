# Handover: G-V4.CONTEXT Plan step 4, the red tests (2026-11-28)

For a **session of its own** (plan-phase: the red tests are not written by the session that implements). Read `CLAUDE.md` and this file. The Plan of G-V4.CONTEXT is drafted up to step 5 (`specs/mia/goals/G-V4.CONTEXT/plan.md`, gate open).

Ways of working: decisions as a questionnaire, recommended option first; full absolute paths; the owner signs and ticks; only the owner pushes (`git push -4`); grep the review logs before asking.

## State
- Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`.
- Approved: requirements (29), checks and scenarios (`test-spec.md`), test requirements TR-CONTEXT-001 to 010; HR-001 to 007 (HR-008 waits for the owner's signature).
- Drafts agreed by every consumer: A-225 (IF-301 v6, `specs/mia/amendments/A-225/IF-301-graph-tables.md`, golden 37 to 42) and A-226 (CONTEXT's part of IF-104 v3, inside EDIT's A-210).

## Preconditions (check before writing anything)
- **Part 1 (backend)** needs RUN's merge into `goal/v4` and `goal/v4` merged into this branch, because IF-301 v6 is written on v5. If RUN is not merged yet, stop and report.
- **Part 2 (page and API)** needs EDIT's editor core and IF-104 v3 merged into `goal/v4` and then into this branch. It is a later session.

## Part 1: what to write (staged, not installed)
Protected folders are denied to agents. Stage everything under `specs/mia/amendments/A-225/tests/` in the tree layout of the repository, as A-187 did (`../goal-v4-run/specs/mia/amendments/A-187/tests/`), and write `tools/apply_amendment_a225.sh` after `tools/apply_amendment_a187.sh` (with `tools/amendment_lib.sh`) for the owner to run.
1. The contract suite `tests/acceptance/contract/test_if_301_v6_context.py` (TC-IF-301-41 to 46, golden 37 to 42, real side and mock side) and the mock `tests/helpers/mocks/if_301_graph_tables_v6.py`.
2. The five changed files of TR-CONTEXT-008 (the context rule list of three becomes eight): `tests/acceptance/test_rules_rule_set.py`, `tests/acceptance/contract/test_if_301_v4_rule_set.py`, `tests/helpers/mocks/if_301_graph_tables_v4.py`, `tests/helpers/rules_graphs.py`; `tests/test_graph_rule_set.py` is free and changes in T-02. Plus TC-WFM-174's fixture (REQ-WFM-156's changed criterion).
3. Acceptance tests of TC-GTB-055 to 069 and TC-WFM-189 to 191, each mirroring its scenario (`# Given / # When / # Then`), ID-first docstring with an `Example:` line, `@pytest.mark.req(...)`, values exact (TR-CONTEXT-001).
4. The test helper with `ctx.lookup` and `ctx.other` copied from `proto_checks/cp26_check_fixtures.py` of `prototype/g-v4` at `079eb7e9`, naming that commit (TR-CONTEXT-002).
5. The generator of TR-CONTEXT-003 (seeds 1 to 500 per workflow type) and its counts by answer, recorded **before** any schema change, in the test.
6. Minimal stubs so the tests import (`fields_to_schema`, `category_schemas` raising `NotImplementedError`); run them: they must fail for the right reason (assertion or `NotImplementedError`, not `ImportError`).
7. Recalculate one expected value by hand and show it to the owner (plan-phase step 4).

Use the `local-coder` skill to have the local model type the test files once the fixtures and every assertion are written into its instruction; diff its output against `test-spec.md`.

## Part 2 (later session): TC-API-069, 070, TC-GA-042 to 051, `tests/smoke/smoke_context.py` (SMOKE-CONTEXT-001), against EDIT's page modules and the IF-104 v3 mock (TR-CONTEXT-005, 006, 009, 010).

## Then
Commit the staged files ("test: CONTEXT red tests, backend (staged for A-225)"), hand the owner `bash tools/apply_amendment_a225.sh --do` and the push command. Fill "State at the red commit" in `plan.md`.

## Start prompt
> Write the backend red tests of G-V4.CONTEXT (Plan step 4, part 1) in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context` (branch `goal/v4.context`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-context-red-tests.md`, then `specs/mia/goals/G-V4.CONTEXT/test-spec.md`, `test-requirements.md` and `specs/mia/amendments/A-225/IF-301-graph-tables.md`. Load dev-workflow, plan-phase, local-coder. First check that RUN is merged into `goal/v4` and `goal/v4` into this branch; if not, stop and report. Stage the tests under `specs/mia/amendments/A-225/tests/` and write `tools/apply_amendment_a225.sh`; do not touch protected folders; do not push.
