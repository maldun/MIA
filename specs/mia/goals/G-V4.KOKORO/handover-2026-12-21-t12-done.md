# Handover G-V4.KOKORO, FOLDER T-11 and T-12 done, 2026-12-21

For a fresh session. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-folder`, branch `goal/v4.kokoro.folder` (cut from `goal/v4.kokoro` after SEAMS was merged). Only the owner pushes (`git push -4`, `-u` if no upstream). Read first: `CLAUDE.md`, the memory index, `plan.md` (T-11..T-18), `implementation-log.md` (entries T-11 step 1, step 2, leftovers, T-12, decisions), `decision-D-1023-core-licence.md`, the previous handover `handover-2026-12-20-seams-done.md`.

## State
| Item | State |
|---|---|
| SEAMS | accepted and signed 2026-12-20, merged into `goal/v4.kokoro` (`69c8abc5`) |
| FOLDER T-11 | graph machinery (11 modules) in `mia_kokoro/`, constants split (core names in `mia_kokoro/constants.py`), root stand-ins keep the old names (same module object) |
| FOLDER T-12 | `pipeline`, `pipeline_graph`, `skill_store`, `snapshot_store`, `library`, `run_log` moved; `skill_converter` STAYS with MIA (owner) |
| Next | T-13 context graphs, T-14 storage backends, T-15 generic tools (TC-KOK-008 first), T-16 plan and research code + sandbox, T-17 graph web part, T-18 description and closing checks |
| Quality gate over `mia_kokoro` | ok: pep8, format, nesting, cognitive, sast, secrets, exceptions. Open: lint (N999 only), constants (C1 `KINDS`), types (14 pyright at the border to modules not moved yet and networkx), types-ty (5, the `..x` fallbacks), audit (dependency goal) |
| Licence | D-1023: core files MPL-2.0 per file, MIA GPL-3.0-or-later; header pass DONE 2026-12-21 (`mia_kokoro/LICENSE`, SPDX header in every file, `tools/check_licence_headers.py --fix` for each module that moves in later; `tests/test_licence_headers.py` fails when one lacks it); `.gitignore` for VitaminC results on master (`fcf2eb40`) and this branch |
| Pushed | `master` only (`fcf2eb40`). The goal branches are local only |

## Owner decisions still open
1. `exec` in the toolbox: `Toolbox._code_namespace` now runs a compiled code object through `types.FunctionType` (commit `ca1f8226`). That passes the checkers but is not a different sandbox; the owner decides whether it counts as "another mechanism" (revert that one commit to restore `exec` and S102/B102).
2. N999: owner chose to delete the root `__init__.py`. Not done: study says `import MIA`, `python -m MIA` work as a namespace package in a trial copy, `ruff check mia_kokoro` passes there. TO DO: run all acceptance and kokoro suites on a copy without the root `__init__.py` before deleting it (51 files import MIA, 92 use `MIA.<module>`).
3. `KINDS` registry (constants check C1): protected tests patch `graph_rule_set.KINDS` at run time; needs a gate treatment (amendment) or a design change. Not answered.
4. Protected tests: several read root stand-ins instead of the code (T-11 list: TC-RUN-043/049, TC-GTB-051, TC-GTB-012, IF-301 v4/v5/v6 loaders, `tests/helpers/contract.py`); re-point to `mia_kokoro/...` in an amendment (A-359 free, A-360..369 block). TC-GTB-051 passes only through a docstring word in a stand-in.
5. Border findings (pyright 14, ty 5) go as `storage`, `pipeline_model`, `sandbox`, `common_operations` move (T-14, T-16) or get annotated.
6. Checks still owed as amendments: TC-KOK-008 (before T-15), TC-KOK-009 (before T-18), TC-KOK-013 (during T-18), TC-KOK-016 (at REPO).
7. Still owed from SEAMS: D numbers for the 2026-12-19 and 2026-12-20 decisions; owner-side items of the first handover (DEP-6, status lines of `test-spec.md` and `test-requirements.md`, A-328 files into the protected set, `decomposition.yaml` entries, the dependency goal for Flask/lxml/requests before Verify).

## Working pattern
- One `mia-implementer` per slice with a full brief (two runs: STEP 1 structure with root stand-ins, STEP 2 gate cleanup), main session reviews with the gate and the OC-1 references (`tests/acceptance/kokoro/test_kokoro_references.py`, ~30 s), commits with named paths and the Co-Authored-By trailer.
- A module that mixes core and MIA content: stop, ask the owner (constants: split; skill_converter: stays). No goal needed for such a split; correct `plan.md` and `reuse-map.md`.
- Protected paths are never edited by the agent: amendment drafts go to `$CLAUDE_JOB_DIR/tmp/A-nnn/`, validated on a detached worktree, installed by the owner with one `! bash <script>` line.
- Other sessions announce real model runs; KOKORO's checks use no model. Full root suite 11 to 17 min; timeouts of `test_shutdown*`, `test_deploy_current`, `test_smoke_in_stack`, `test_checkout_untouched`, `test_make_voice_lines` under load pass alone; `test_reviewctx_routes` TC-RCX-013 is the known branch-diff failure.
