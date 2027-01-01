# Handover: CODE Implement, T-01 to T-03 done, next is T-04 (2026-12-30)

The full record is in `implementation-log.md` (section T-03, findings, amendments table); this file says only where things stand and what to do next.

| | Path | Branch | Commit |
|---|---|---|---|
| MIA | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code` | `goal/v4.graphapi.code` | `a0a1ec7b` plus the commit of this file; not pushed |
| Core (MIA-Kokoro) | `/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust` | `goal/v4.graphapi.code` | `52ae1d5`; four commits on `7cf20eb`; never pushed, no upstream |

MIA still pins the core at `7cf20eb`. The tests of T-01 to T-03 are therefore red with the shared venv until the pin moves; see "Running the tests".

## Waiting for the owner
**Update 2027-01-01:** points 1 and 2 are done. A-421 is installed (`a39a5ee4`). The core's `main` (`7203dba`) is merged into the core branch as `6a5d4df` (local; approved by the owner), core tests and quality gate green. Point 3 stays open.

1. **A-421** is proposed, not installed (record side of TC-CODE-016 through `Core`; the answer of `run_check` in IF-203 v6). In the owner's own terminal:
   ```
   cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code
   bash specs/mia/goals/G-V4.GRAPHAPI.CODE/amendments.sh --report
   bash specs/mia/goals/G-V4.GRAPHAPI.CODE/amendments.sh --do --approved-by "maldun"
   bash specs/mia/goals/G-V4.GRAPHAPI.CODE/amendments-commit.sh
   ```
   T-04 does not depend on it. After the install: update the A-421 row in `implementation-log.md`.
2. **Merge of the core's `main` into the core branch** (local): asked on 2026-12-30, not answered. It should come before T-04: `main` is four commits ahead (`b753f19`, route 1 of IF-104 v4 from CTXQUALITY) and changes `web/graph_api_v2.py` and `graph_service.py`, the two files T-04 works on. A trial merge had no conflicts; the tests have not run on the merged state. Afterwards run the core tests and the quality gate.
3. Pushes and the pin move are the owner's (after T-04, `plan.md`).

## Next: T-04, trust route, mark and stored reason
`plan.md` has the task (requirements, tests, files, what not to touch). In addition:
- **F-8 belongs to T-04:** nothing in the app seeds `code.python` or lets the owner trust it, so every code step is refused as `tool_untrusted`. Both must happen on the storage the graphs are read from. `services.toolbox` is the wrong place: with `"store": "database"` it works on the files folder while the graphs are in the database (`web_app.py`, `make_services`).
- How `Core` finds the trust: `converted_run.code_toolbox(tables, sandbox, trusted_code)` on `graph_store.tables`, only when `graph_store.real` (D-746).
- Check whether F-8 needs something the plan does not name (how the owner trusts the tool itself). If so, stop and ask.
- Red now and to turn green: real side of `tests/acceptance/contract/test_if_104_v5_graph_api.py` (6) and its `.test.mjs`, TC-CODE-017, TC-CODE-020.

## Open findings
- **F-6** (for Verify): "no process left" of TC-CODE-012 is not checked, and the five hostile cases are subtests of one test.
- **F-8** (T-04): above.
- **F-9** (not from CODE, question in `high-level-spec.md`): a stored graph with a step of an unknown tool raises out of `Core.run`, and the run record stays unfinished.

## Running the tests
- **Core:** in the core worktree, `MIA_TEST_PYTHON=/home/maldun/prog/Python/venvs/mia312/bin/python bash tools/run_tests.sh`, then the same with `tools/quality_gate.sh`. On `52ae1d5`: 51 of 51 files and the gate green.
- **MIA:** install a copy of the core into a new scratch folder and put that on the path; the shared venv stays as it is:
  ```
  C=/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust; S=<scratch>; mkdir -p $S/src
  (cd $C && git ls-files -z --cached --others --exclude-standard | xargs -0 cp --parents -t $S/src)
  /home/maldun/prog/Python/venvs/mia312/bin/pip install -q --no-deps --no-build-isolation --target $S/core $S/src
  PYTHONPATH=$S/core /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_code_step_run.py
  ```
  Never reinstall into a folder a running test uses; that cost one full regression.
- **Whole regression:** 404 files, split over ten clones of the worktree. Reds that are not from T-03 are listed in the log, section T-03. Six browser and container tests got no answer from their server on either side, so nothing is known about them.
- **After stopping a test run, look for containers** with `podman ps -a`. `test_deploy_current.py` and `test_database_stack.py` clean up only at their end, and their containers have the restart policy `unless-stopped`. A run stopped on 2026-12-30 left some with mounts in `/tmp`, which can make `podman-restart.service` fail at the next boot. They are removed. `mia-test-db-129618_db_1` belongs to the worktree `goal-v4-ctxquality` and was left alone.

## Limits the owner set for T-03
From the task of T-03; ask if the next task does not repeat them:
- core changes in the core worktree, test first; the shared venv unchanged
- `sandbox.py` and its policy unchanged
- no pin move, no push, no protected edits (amendments as patches for the owner)
- before real sandbox runs: `ListAgents`, and tell the running sessions

New IDs come from `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`; the agent picks free numbers itself (D-745). Used last: D-746, A-421.

## Start prompt
> Continue G-V4.GRAPHAPI.CODE in Implement, task T-04. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code`, branch `goal/v4.graphapi.code`. Load dev-workflow, implement-phase, agent-app, agent-app-implement. Read `handover-2026-12-30-t03-done.md`, `plan.md` and `implementation-log.md` (T-03, F-8) in `specs/mia/goals/G-V4.GRAPHAPI.CODE/`, then `contracts/IF-104` (v5) and the red tests of T-04. The core's `main` is already merged into the core branch `goal/v4.graphapi.code` in `/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust` (`6a5d4df`). Do T-04, core changes there, test first. For the MIA tests, install a copy of that worktree into a scratch folder and put it on PYTHONPATH; do not change the shared venv. Check ListAgents and tell the running sessions before real sandbox runs. Do not change sandbox.py or its policy. No pin move, no push, no protected edits.
