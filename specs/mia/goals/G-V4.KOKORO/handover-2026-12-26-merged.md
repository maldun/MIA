# Handover: G-V4.KOKORO, merged into `goal/v4` (2026-12-26)

## Where things are
| Thing | State |
|---|---|
| `goal/v4` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`) | holds KOKORO: merge `caa959c8`; `goal.md` shows Verify and Commit done. **Not pushed** (about 300 commits ahead of `origin/goal/v4`) |
| `goal/v4.kokoro` | merged, not pushed; its worktree `.claude/worktrees/goal-v4-kokoro` is still there |
| Core `/home/maldun/prog/Python/MIA-Kokoro`, `main` | 2 commits ahead of GitHub: `a74f310` (copies of the requirements under `specs/`; publishes the owner's name and handle), `8c4ab0a` (two tests, F-16). MIA pins `7cf20eb` |
| Living prototype `mia-live` | refreshed by the post-merge hook to `dev+caa959c8`, smoke rules passed (`specs/mia/deployment/current-state.md`) |
| Verify | `verification-report.md` and `verification-report-t24.md`, the addendum signed by the owner: verified with accepted deviations |
| ID block | G-V4.KOKORO has A-390 to A-399; used up to A-394; decisions up to D-1064 (register: `/home/maldun/prog/Python/MIA/ID-REGISTRY.md`) |

## Waiting for the owner
1. **Install A-394** (one copy of the core's requirements, in node N-7; F-17). Note: `specs/mia/amendments/A-394-note.md`.
   `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 && bash tools/apply_amendment_a394.sh --do` (done when it prints `OK`).
2. **F-8, routed to the owner "before Commit" and not done:** the requirements read `Draft`, none carries `Frozen:`, and `goal_check.py` lists five entries of KOKORO's `Frozen` table that are in no `requirements.md`. After A-394 the requirements are in `specs/mia/nodes/N-7-kokoro-core/requirements.md`.
3. Pushes, when wanted:
   `git -C /home/maldun/prog/Python/MIA-Kokoro push -4 origin main`
   `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 push -4 origin goal/v4`

## Next work
- **Deploy phase of KOKORO** (`deploy-phase`, `agent-app-deploy`). F-14 goes here: a runbook line for moving an existing venv to a new core, because `pip install -r` keeps the old one (version `0` both times): `pip install --force-reinstall --no-deps "<mia-kokoro line of requirements.lock>"`. `localhost/mia:latest` still held the old core on 2026-12-26.
- **Amendment batch** (D-1064): F-2 (planted-defect lists for TR-KOKORO-005, 012, 013, 014), F-6 (no stage step runs TC-IF-411), F-7 (HR-012, HR-017 stricter than the relaxed OC-3), F-9 (TC-KOK-008 misses a second default "MIA"), and the deferral record (`TD`) for F-4 (MIA's functions in the core's process-wide table). F-2 to F-9 are described in `verification-report.md`.
- **Backlog:** F-5, stack tests of the root suite default to the host's Ollama.
- **Validate:** REQ-KOK-048 (TC-KOK-014) needs a person.

## Known and not ours to fix in passing
- `tests/acceptance/test_reviewctx_routes.py` TC-RCX-013 is red since before KOKORO.
- `tools/make_core_fixtures.py --check` reports six differing fixtures, the same as before T-24.
- `tests/test_tailscale.py` (also run by `test_checkout_untouched.py`) reaches the real `tailscale serve` (TD-62) and can hang: put a stub `tailscale` first in `PATH`.
- Full test suites were last run at `362d61b8` (branch `goal/v4.kokoro`); later changes are tests, one tool and documents, and the affected modules were run.

## Commands
- Tests: `/home/maldun/prog/Python/venvs/mia312/bin/python tests/<module>.py`, one module at a time; core: `MIA_TEST_PYTHON=... bash tools/run_tests.sh` and `bash tools/quality_gate.sh` in MIA-Kokoro.
- Checks: `python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia --tests-dir tests` (620 errors), `.../goal_check.py --spec-dir specs/mia` (558), `python3 ~/.claude/skills/decomposition/scripts/decomp_check.py --record specs/mia/decomposition.yaml` (649), `python3 -I tools/check_sysml_model.py .` (OK).
