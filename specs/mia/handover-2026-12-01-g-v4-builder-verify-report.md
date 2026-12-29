# Handover: G-V4.BUILDER after the Verify draft (2026-12-01, night)

For a fresh session. Read `CLAUDE.md`, then this file, then the report. Replaces nothing; `handover-2026-12-01-g-v4-builder-verify.md` stays as history.

## State
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`, branch `goal/v4.builder`, head `ecfa069c`, plan baseline tag `plan-baseline-builder`.
- Verify (Phase 4) is **drafted, not decided**: `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/goals/G-V4.BUILDER/verification-report.md`. Proposed verdict: **Not verified**. The verdict box is the owner's and is empty.
- Uncommitted in the worktree: the report, `goal.md` (Verify row "in progress"), this handover, and the untracked re-run log `eval/runs/builder_equiv__20261201T191608Z.jsonl`. Nothing pushed (only the owner pushes, `git push -4`).

## The four blocking findings (details in the report)
- **V-1 (high)**: TC-CGB-024 / REQ-CGB-028 fails. The Python `ollama` client sends `"tools": []`, spike C's raw HTTP body has no `tools` key, and that changes the model's reply deterministically (controlled experiment, 2 of 2 each way). Needs the owner's decision: (a) the builder calls the model without `tools` (new interface in the model layer), (b) redo the references with the Python client (NFR-23 marks drawn again), (c) accept different replies and decide quality on a new sample from the shipped path. Then a Plan amendment of REQ-CGB-028/029 and TR-BUILDER-004. Worth checking whether D-882 and D-884 (sample A "not reproduced") mixed the two transports.
- **V-2 (high)**: builds through the route and the command leave no run record; the route calls `context_builder.build()` directly and the stored workflow `context.build@1` runs only in tests. REQ-CGB-003, OC-5, REQ-CGB-037 are not met in the product. Owner decides: run the stored workflow through Core from the route (Implement), or amend (Plan).
- **V-3 (medium)**: protected test TC-WFM-060 (`tests/acceptance/test_skill_conversion.py`) red, 15 expected skills against 16; A-300 missed it. Plan amendment; the owner decides what record `context_build` gets.
- **V-4 (medium)**: protected test TC-GA-066 (`tests/acceptance/test_graph_edit_browser.py`) red, the side panel has an eighth `[data-part]` `proposed`. Plan amendment or Implement.
- Also medium: **V-8**, a build whose relations join already confirmed items leaves marked connections the page cannot clear (`renderProposed` hides the panel and `#confirm-all-proposed` without a marked item). Smaller: V-5 to V-7, V-9 to V-11.

## What to do next (in this order)
1. Ask the owner the open decisions as one questionnaire (AskUserQuestion; memory: decisions as a questionnaire): V-1 route (a/b/c), V-2 route, V-3 record of `context_build`, V-4 route, V-8 route, accepted deviations (V-5, V-6, V-7, V-11), and whether they installed A-294, A-296 to A-304 themselves (git cannot show it).
2. Record the answers as decisions: D numbers only from BUILDER's block in the shared register (`python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve D --owner G-V4.BUILDER --what "..."`; next D-945, next A-305, TD-150 to 159; check all branches before use). `goal/v4.builder` has no register rule in its CLAUDE.md yet.
3. Amendments for V-1 (REQ-CGB-028/029, TR-BUILDER-004), V-3, V-4: draft under `specs/mia/amendments/A-305…` with look-first apply scripts (`mia-drafter`, Sonnet); the owner installs. Protected files change only that way.
4. Implement fixes in a fresh session (`mia-implementer`, test first): V-2 (if "run through Core"), V-8, and V-4 if it is a code fix. Every finding first as a failing test.
5. Re-run the affected checks, then **Verify again** on Sonnet in a fresh session: the full acceptance sweep **per module** (below), TC-CGB-024 on the decided transport, TC-CGB-051, the report updated. Real runs only after `ListAgents` and a message to running sessions; TC-CGB-024 takes about 6.5 min per case (78 cases, about 8 h): run `MIA_BUILDER_EQUIV_SELECT=req:REQ-CGB-028,pin:MP-light` first (26 cases, about 3 h).
6. Verdict by the owner, then Phase 5 (Commit): merge into `goal/v4`; SMOKE-BUILDER-001 after the merge on the living MVP, started by the owner (D-944); feedback slices with the owner (`specs/mia/deployment/feedback/builder-slices-protocol.md`).

## Commands that worked (and traps)
- Acceptance per module (the only way that covers it): `for f in tests/acceptance/test_*.py tests/acceptance/contract/test_*.py; do /home/maldun/prog/Python/venvs/mia312/bin/python $f; done` (104 files, about 15 min). `discover -s tests/acceptance` fails with a module-name clash; `discover -s tests` does not reach `tests/acceptance`. Implement's counts never included these modules.
- Do **not** start the unit suite with `nohup … &`: the shutdown tests send SIGINT and fail (5 false failures). Run it in the foreground or re-run `tests/test_shutdown.py` and `tests/test_shutdown_database.py` afterwards.
- Never `pkill -f` with a pattern that appears in your own command line; it killed my shell. Use the PID.
- TC-CGB-051: `MIA_BUILDER_NETCHECK=1 MIA_IMAGE=localhost/mia:g-v4-builder PODMAN=<wrapper> python tests/acceptance/test_builder_host_only.py`. The wrapper adds `--add-host ollama:host-gateway` to `podman run` (D-944); mine was in the old scratchpad and is gone, write it again (4 lines). Rebuild the image first: `podman build --pull=never -f deploy/Containerfile -t localhost/mia:g-v4-builder .`
- Static tools: `tool_env.sh` refuses without `gitleaks` (not installed); ruff, bandit, vulture, pip-audit did not run. Ask the owner to install it or accept the gap.
- `trace_check.py`, `goal_check.py`, `agent_check.py` show hundreds of errors of the known kind (BUILDER's IDs live in the goal folder until the merge, D-879): not a signal. The report's matrix was built by script from `requirements.md`, `test-spec.md` and the test markers.
- Pre-existing, outside BUILDER (V-9): `tests/acceptance/test_decide_guard.py` and `test_judge_calibration.py` do not start as scripts (`tools/behaviour.py` shadows `behaviour.py`).

## Diagnostics of V-1 (to reuse, not part of the repo)
Scripts in the old session's scratchpad `/tmp/claude-1000/-home-maldun-prog-Python-MIA/eb7ad235-74b9-4d61-94c5-cf033646f0a0/scratchpad/` (`diag_repeat.py`, `diag_body.py`, `diag_tools.py`; may be cleared). The idea in three steps: repeat one request six times per transport (each with the fixed warm-up before it), capture the Python client's body with an httpx request hook, post the oracle's body with and without `"tools": []`. Test document: `arxiv_2005.11401.txt` (one chunk, about 30 s per request).

## Rules (unchanged)
- Verify is independent: the session that fixes does not verify. Verify on Sonnet, never Haiku.
- Protected files (`tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `eval/suites/`, `eval/baselines/`, `test-requirements.md`) change only by an amendment the owner installs.
- Name paths in every `git add`. Only the owner pushes. Sign-off boxes stay empty for the owner.
- Other lines for context: MIGRATION is ready for the owner's merge; KOKORO is proposed (D-756), after all other subgoals.

## Start prompt
```
Continue G-V4.BUILDER after the Verify draft. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-verify-report.md,
then the report specs/mia/goals/G-V4.BUILDER/verification-report.md. Work in
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder. Step 1: ask the owner the open decisions (V-1, V-2, V-3, V-4, V-8,
accepted deviations) as one questionnaire. New IDs only through python3 -I /home/maldun/prog/Python/MIA/id_registry.py.
Do not verify your own fixes; do not push.
```
