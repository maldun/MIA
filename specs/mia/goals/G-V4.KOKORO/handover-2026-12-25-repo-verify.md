# Handover G-V4.KOKORO.REPO, Verify next, written 2026-12-25

For a **fresh session** on Sonnet that has not seen the implementation: load `dev-workflow`, `verify-phase` and `agent-app-verify`.

## Where
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-repo`, branch `goal/v4.kokoro.repo`, parent `goal/v4.kokoro` (`d6c4e51b`, already contained). Nothing of MIA is pushed; only the owner pushes.
- MIA-Kokoro: https://github.com/maldun/MIA-Kokoro, `main` at `aa38613`; local clone `/home/maldun/prog/Python/MIA-Kokoro`. MIA pins **`f818738`** (`requirements.txt`, `requirements.lock`, `specs/mia/core-version.md`, D-1038). `aa38613` adds only a test file.
- Python: `/home/maldun/prog/Python/venvs/mia312/bin/python` (holds the pinned core). Verify's clean environment installs from `requirements.lock`.

## What to verify
- Goal and outcome criteria: `../G-V4.KOKORO.REPO/goal.md` (OC-1 to OC-3). Tasks T-21 to T-23: `plan.md`. Tests: `test-spec.md` (TC-KOK-010, 011, 015, 016, 017, 019). Log: `implementation-log.md`, "REPO T-21" to "REPO T-23".
- Commits: T-21 `c48f1fc2`; T-22 `a08085c8`, `ad833a22`, `8da6e9a4`; A-373 `320ad71e`; T-23 `e3d1e675`.
- **TC-KOK-019 is Verify's:** a fresh agent rebuilds a core module from the specification, without the code; MIA's accepted cases must keep their results.
- **TC-KOK-015** now runs in MIA-Kokoro (A-375), not in MIA.

## Protected files changed, each by an amendment the owner installed
| Amendment | Content | Commit |
|---|---|---|
| A-373 | TC-KOK-016, stage step `core-version` | `320ad71e` |
| A-374 | tests find the core through the import system | before T-21 |
| A-375 | the gate and checks move to the core (part 1 in MIA-Kokoro, part 2 in MIA) | part 2 in `e3d1e675`, together with the code |
| A-376 | `decomposition.yaml`: node N-7, IF-406 to 411 | `e3d1e675`, together with the code |

Compare the protected files of `e3d1e675` with the drafts under `specs/mia/amendments/`, as A-375 and A-376 have no commit of their own.

## State after T-23 (implementer's feedback, not verification)
- Root suite 2796 OK (skipped 4, expected failures 2); JavaScript 404/404; PostgreSQL contract exit 0; SysML, model and core-version checks clean.
- Acceptance: 138 files one by one, red only `test_reviewctx_routes` TC-RCX-013 ("the branch changes no program file", red before).
- `test_deploy_current` 3/3 on `e3d1e675`. It builds the last commit, not the working tree.
- The browser modules need `localhost/mia:latest` to hold the core. It is an old image without it, so they error unless an image of this line is tagged `latest` for the run (put the old id back afterwards). `localhost/mia:t23` is left from T-23.
- No model run, eval or suite run. No prompt, skill, schema or model pin changed.

## Look at closely
- **Stage 4 is triggered:** since A-375 the path of the five `conv-*` stages is `requirements.txt`, which T-23 changed. Running them needs the model server for hours; decide with the owner, and call `ListAgents` first.
- **Relaxations (D-1038):** REQ-DEPS-006 and 007 for the core's lock entry (the requirement text is **not yet amended**); TC-KOK-009 keeps 9 test files and relies on MIA-Kokoro's checkout holding no MIA module.
- **Core modules with little or no direct test in MIA-Kokoro** (T-22 finding): `checks`, `core_characterization`, `extraction`, `harness`, `library`, `research`, `verification`, `number_gate`; their tests stay in MIA.
- **Moved tests:** 45 removed from MIA; the implementer reports equal test counts and only import differences. Check independently.
- **Kept on purpose:** `tests/test_graph_rules.py` (a protected test imports it), the 45 stand-in modules at the root, the copy `deploy/db/001_records.sql` (held equal to the core's by a test).
- **Behaviour change found and fixed at T-23:** the flat and `MIA.` stand-ins of `graph_api_v2` now share one core module (`tests/test_mia_kokoro_package.py`).
- `architecture.sysml` names core files as `MIA-Kokoro:<file>`; `tools/check_sysml_model.py` looks them up in the installed package.

## Open for the owner
- IF-406 to 411 are `Draft` requirements (`nodes/N-7-kokoro-core/requirements.md`, IF-410 in N-2): approve them. Their parents were chosen by the agent (A-376 note).
- A-376 did not re-cut N-2.3, N-2.4, N-3, N-4.1 and N-6; `tests/integration/N-0/step_07` does not exist. `decomp_check.py` has 541 errors (543 before T-23).
- Amendment for the text of REQ-DEPS-006 and 007. KOKORO's decision block is used up (D-1038 was the last): ask for a new one before any new decision.
- The phase table in `../G-V4.KOKORO.REPO/goal.md` still reads "Plan: in progress".

## Side effects to know
- `mia312` is shared: a worktree on another branch can import the installed core instead of its own `mia_kokoro/`.
- After the merge an old checkout keeps a `mia_kokoro/` with only `__pycache__`: delete it.
