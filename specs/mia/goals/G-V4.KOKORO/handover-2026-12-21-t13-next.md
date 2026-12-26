# Handover G-V4.KOKORO, start T-13 (context graphs), written 2026-12-21

For a fresh session that continues FOLDER tomorrow. Supersedes the "Next" part of `handover-2026-12-21-t12-done.md` (read that one for the state table, the open owner decisions and the working pattern). Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-folder`, branch `goal/v4.kokoro.folder`, HEAD `f4e525aa` (licence headers). Only the owner pushes (`git push -4`; the goal branches are not pushed yet, `master` is at `fcf2eb40`).

## Done since the T-12 handover
- T-12 committed (`5a3ab4de`); owner decisions: `skill_converter` stays with MIA, error-path changes accepted (log entry "T-12: decisions of the owner").
- Re-licensing, D-1023, done at once instead of T-18: every file of `mia_kokoro/` has the MPL-2.0 header, `mia_kokoro/LICENSE` holds the MPL text, MIA and the root stand-ins stay GPL-3.0-or-later (`f4e525aa`). `tests/test_licence_headers.py` fails when a file of the package lacks its header.

## T-13 to do
- Plan: `plan.md` line 136 and task table row T-13: "context graphs (keep); TC-IF-408 real side stays green". Reuse-map row: `context_builder`, `context_graph` (FR-112, HR-007); the builder runs and `read_context` are seam 1; the IF-408 mock. If a module mixes core and MIA content (as `constants`, `skill_converter`): STOP and ask the owner.
- Method (as T-11/T-12): one `mia-implementer`, brief with absolute paths. STEP 1 move with `git mv` into `mia_kokoro/`, root stand-ins as at `graph_model.py` (same module object; no import statement naming the module), moved-to-moved imports relative without fallback, `from ..x` plus flat fallback only for modules still at the root, extend `tests/test_mia_kokoro_package.py` red first, re-point non-protected tests and `stages.yaml` that read moved files by path. STEP 2 gate cleanup (characterization tests first for restructured functions; constants in `<module>_constants.py`; no exception comments; no change to `ruff.toml`, `pyrightconfig.json`, `tools/quality_gate.sh`).
- NEW in every brief: each file that moves into or is created in `mia_kokoro/` needs the MPL header: run `python3 tools/check_licence_headers.py --fix` and `tests/test_licence_headers.py` must pass.
- Tests that must stay green: `tests/acceptance/contract/test_if_408_context_graphs.py` (real side), OC-1 references `tests/acceptance/kokoro/test_kokoro_references.py` (~30 s), `test_kokoro_scan.py`, `test_kokoro_core_services.py`, `tests/test_storage_postgres.py` (45), the 8 protected A-322 files, the full root suite (11 to 17 min; timeouts of `test_shutdown*`, `test_deploy_current`, `test_smoke_in_stack`, `test_checkout_untouched`, `test_make_voice_lines` under load pass alone; `test_reviewctx_routes` TC-RCX-013 is the known branch-diff failure).
- Check the gate after: `bash tools/quality_gate.sh mia_kokoro`. Expected open lines (not T-13's): lint N999, constants C1 `KINDS`, pyright and ty border findings (shrink as `storage`, `pipeline_model`, `sandbox`, `common_operations` move in T-14/T-16), audit. The status lines of the tool print `pep8` as well; grep with a pattern that allows digits.
- Then the log entry in `implementation-log.md`, the row in `prototype/status.md`, commit with named paths and the trailer `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No model runs are needed. If a model test is wanted, announce it to the other sessions first (`ListAgents`).

## After T-13
T-14 storage backends (TC-IF-411 and IF-102 on PostgreSQL stay green: `MIA_DB_PYTHON=/home/maldun/prog/Python/venvs/mia312/bin/python bash tools/contract_postgres.sh`), then T-15 (needs the TC-KOK-008 amendment installed first, A-359 or the A-360..369 block, owner installs with one `! bash` line), T-16, T-17 (graph web part on IF-410), T-18.

## Owner decisions still open (details in the T-12 handover)
`exec` via `FunctionType` (revert `ca1f8226` if not accepted); delete the root `__init__.py` for `N999` after the acceptance suites passed on a copy without it; gate treatment for the `KINDS` registry; amendment to re-point protected tests that read stand-ins; D numbers for the 2026-12-19 and 2026-12-20 decisions; the owner-side items of the first handover.
