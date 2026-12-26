# Handover G-V4.KOKORO, Verify next, written 2026-12-25

For a **fresh session** on Sonnet that has not seen any of the implementation: load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify` and `decomposition`.

## Where
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`, branch `goal/v4.kokoro`, all three subgoals merged. Its target is `goal/v4` (`6f70e86d`), which has not moved since: `goal/v4.kokoro` is only ahead of it.
- Baseline tag `plan-baseline-kokoro`. Only the owner pushes.
- MIA-Kokoro: https://github.com/maldun/MIA-Kokoro, clone `/home/maldun/prog/Python/MIA-Kokoro`. MIA pins `f818738` (`requirements.txt`, `requirements.lock`, `specs/mia/core-version.md`); `main` `aa38613` adds only a test file.
- Python: `/home/maldun/prog/Python/venvs/mia312/bin/python`; the clean environment installs from `requirements.lock` with `--require-hashes`.

## What to verify
- `goal.md` here: OC-1 to OC-5, frozen requirements, scope. `high-level-spec.md` (HR-015 to HR-020 are the measures), `requirements.md`, `test-spec.md`, `test-requirements.md`, `binding-map.md`, `accepted-cases.md`.
- Decomposed product: node N-7 and IF-406 to 411 (`specs/mia/decomposition.yaml`, A-376).
- Write `verification-report.md` in this folder; the verdict boxes stay empty for the owner.

## Already verified, to reuse or re-run as `verify-phase` allows
| Subgoal | Record |
|---|---|
| SEAMS | **no verification report**: only the owner's gate on the implementer's gate summary (D-1027). Verify it here |
| FOLDER | `../G-V4.KOKORO.FOLDER/verification-report.md`, verified with accepted deviations (2026-12-23) |
| REPO | `../G-V4.KOKORO.REPO/verification-report.md`, verified with accepted deviations (2026-12-25) |

## Known open before you start
- HR-016 asks for a fresh agent that builds a second agent from the description (stage 2); no such run was found. TC-KOK-014 by a person is open. The MIA-Kokoro README does not describe building a context graph from a document.
- REPO F-1: the five `conv-*` stage 4 runs were not run (accepted for REPO only; decide again for the parent).
- REPO F-5 to F-7: graph ids and order in no requirement; the rebuild (HR-020) ran for one module; several core modules have little direct test in MIA-Kokoro.
- F-2 and F-3 of REPO are resolved (A-377; IF-406 to 411 approved, IF-408 under NFR-8). The header of the N-7 requirements file still says `Draft`.
- No VAL criteria exist although the exit criterion says so (`validation-preparation.md`, draft, unrated).
- `goal_check.py`, `trace_check.py` and `decomp_check.py` were far from clean before KOKORO: compare with `goal/v4`, do not count totals.

## Traps met in REPO's Verify
- A clean clone must not be a folder named `MIA` (one voice test fails), and needs a local branch `goal/v4` (`test_rules_rule_set`).
- TC-KOK-015 runs in MIA-Kokoro and needs `MIA_TEST_PYTHON` set to an interpreter with the gate's tools.
- `decomp_check.py` needs `--record specs/mia/decomposition.yaml --model specs/mia/architecture.sysml`.
- TC-KOK-019's package needs the stored form (IF-104) and the accepted cases.
- The root unit suite takes about 13 minutes: run it in the background.
- `test_reviewctx_routes` TC-RCX-013 is red on any branch that changes program files.

## Machine state
- `localhost/mia:latest` was rebuilt 2026-12-25 from `5fa73a49` (holds the core); the previous one is `localhost/mia:pip-cache`.
- Side stack `mia-kokoro-repo` runs on 8786 and 8787 for the owner's validation tasks (`../G-V4.KOKORO.REPO/deployment-record.md`); `mia-live` (8686, 8687) is the owner's. Stop neither.
- ID blocks of KOKORO: A-378 and A-379 free; the D block is used up (ask the owner before a new decision). Reserve through `/home/maldun/prog/Python/MIA/id_registry.py`.
