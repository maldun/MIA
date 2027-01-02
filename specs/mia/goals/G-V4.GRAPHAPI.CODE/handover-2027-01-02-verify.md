# Handover: Verify G-V4.GRAPHAPI.CODE (2027-01-02, fresh session)

Start with: "Verify G-V4.GRAPHAPI.CODE, read /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code/specs/mia/goals/G-V4.GRAPHAPI.CODE/handover-2027-01-02-verify.md"

Load `dev-workflow`, `verify-phase`, `agent-app` and `agent-app-verify`. The session that wrote this file implemented the goal: what it ran is information, not your evidence.

## Scope
| | Path | Branch | Commit |
|---|---|---|---|
| MIA | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code` | `goal/v4.graphapi.code` | `f40f5405` or later (docs only after it); contains `goal/v4` at `3025ad2b` |
| Core (MIA-Kokoro) | `/home/maldun/prog/Python/MIA-Kokoro-worktrees/code-step-trust` | `goal/v4.graphapi.code` | `90858f7`, pushed; contains the core's `main` at `ef8d8a7` |

T-01 to T-06 are done, A-420 to A-424 installed by the owner. Plan package: `goal.md`, `high-level-spec.md`, `requirements.md` (REQ-CODE-001 to 024), `test-spec.md`, `test-requirements.md`, `plan.md` in this folder; record: `implementation-log.md`. No model step is involved (HR-006): no eval criterion, no holdout.

## Test environment
- **The shared venv `mia312` has core `ef8d8a7`; leave it.** The other lines pin that core, and the CODE tests are red with it. Make your own from the lock, outside the repository:
  ```
  python3.12 -m venv <scratch>/venv
  <scratch>/venv/bin/pip install --require-hashes -r requirements.lock
  ```
- **Images:** the owner builds `localhost/mia:pip-cache` from this branch and tags it `localhost/mia:latest`. Check first: `podman run --rm localhost/mia:latest python -c 'import mia_kokoro, os; print(os.path.exists(os.path.join(os.path.dirname(mia_kokoro.__file__), "code_steps.py")))'` must print `True`. With the old image six browser and restart files are red (the log names them); `test_delivery_on_stack` is red until this build has put the new lock into the build cache.
- **Core tests** only through its tools: `MIA_TEST_PYTHON=<venv python> bash tools/run_tests.sh`, `bash tools/quality_gate.sh`. Run directly, its files test the installed core.
- Before real sandbox runs: `ListAgents`, and tell the running sessions. After a stopped run look for left containers (`podman ps -a`); remove only your own.

## Not done by the implementing session
- The whole regression with the final pin. It ran on the merged state with the same core by PYTHONPATH (450 Python files, 13 red, each explained in the log); after the pin only 26 files ran again.
- A look at the trust buttons in a real browser.

## To judge
- **F-6:** "no process left" of TC-CODE-012 is not checked; its five hostile cases are subtests of one test (TR-CODE-003).
- **F-9** (not from CODE): a stored graph with a step of an unknown tool raises out of `Core.run`; the run record stays unfinished.
- **F-11, F-12, F-13:** display of a trusted step that became malformed; `KeyError` on a damaged store; the sync does not carry the code tool's trust (display only).
- **F-14:** route 16 takes no version, so a change stored in the short time before the call is trusted unseen. Closing it needs an amendment of IF-104.
- **F-15:** six `agent_check.py` errors for RT-035 to 040 stay by design; proposal: accept them.
- `test_if_101_chat_api` (TC-IF-101-24, real side) was red once under parallel load, green alone and later: timing or a real fault?
- SMOKE-CODE-001 uses a throw-away files store instead of the stack's backend, and its `/etc/passwd` step is stopped by the check of the code text, not by the contained space (A-424, D-741).

## After Verify
Merge into `goal/v4` (Commit phase, list in `plan.md`, 'At the merge'): the requirements move into the node files, TD-95 closes, people set the status of THR-013. The shared venv moves to `90858f7` then, together with `goal/v4`. Next goals: G-V4.GRAPHAPI.SWITCH (Plan), then G-V4.CHATPIPE.

Limits: no push, no protected edits (amendments as patches for the owner), Approved, Verified and Validated are set by people only.
