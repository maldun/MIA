# Handover G-V4.KOKORO.FOLDER, Implement done, Verify next, written 2026-12-22

For a **fresh, independent** session on Sonnet (never Haiku): load `dev-workflow`, `verify-phase` and `agent-app-verify`. This file says where to look; it is not evidence. Every result below is the implementing session's own run and counts as feedback only.

## Where
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-folder`, branch `goal/v4.kokoro.folder`. Parent line `goal/v4.kokoro` at `69c8abc5` (merge base; SEAMS accepted there). Code state checked last: `b3f1dd3d`; later commits change only specs, docs and the A-369 text. `master` (`fcf2eb40`) is not the target. Nothing is pushed; only the owner pushes.
- Python: `/home/maldun/prog/Python/venvs/mia312/bin/python`, with `PYTHONDONTWRITEBYTECODE=1`.

## What is verified
Goal `../G-V4.KOKORO.FOLDER/goal.md` (OC-1 to OC-4, supervised; the quality slices T-11 to T-16 ran unsupervised and are accepted at this gate, D-978). Tasks T-11 to T-19 in `plan.md`; requirements `requirements.md` (scope table of the goal); checks `test-spec.md`, `test-requirements.md`. Log with decisions and findings: `implementation-log.md`.

## Last results of the implementing session
| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (about 11 min, run alone) | 3058 tests OK, 7 skipped, 2 expected failures |
| `tests/test_storage_postgres.py` | 45 OK |
| `tests/acceptance/kokoro`, `contract`, `test_*.py` | red: `kokoro/test_kokoro_quality.py` (gate: `audit`, N999) and `test_reviewctx_routes.py` TC-RCX-013 (branch changes program files) |
| `bash tools/quality_gate.sh mia_kokoro` | open: `audit` (Flask 3.1.0, lxml 5.3.0, requests 2.32.3) and `lint` N999 (the worktree's folder name) |
| `bash tools/check_sysml.sh specs/mia/architecture.sysml` | clean |
| `python3 -I tools/check_sysml_model.py .` | one problem, CON-1, open before this goal |
| JavaScript tests | 404 pass (after T-17) |

## Look closely at
1. **OC-3 contradicts A-368.** OC-3 (and the parent's) says "no exception granted". A-368, installed by the owner, grants per-file exceptions (S311, S603, S108/B108, S102/B102, one file each, each covering the whole file) and changes REQ-KOK-046. No outcome criterion was amended: record it and let the owner decide.
2. **`audit` is recorded as open**, not failed by surprise: the owner keeps dependency updates for their own goal (2026-12-19, `A-328-note.md` decision 3). N999 should vanish on a copy in a folder with a module name: check it there.
3. **The constants check passes on a technicality:** the function registries are `OpenTable` objects (a `dict` subclass) declared in constants modules and filled by the code. They are still mutable.
4. **Behaviour changes listed in the log**, among them: error classes renamed to `...Error` with old aliases (`type(e).__name__` differs in logs and broker answers); a graph stored earlier from a skill with only `model.name` runs on the default model until saved again; replacing a trusted transform now writes a `transform_replaced` line.
5. **Changes to protected material** since `69c8abc5`: run `git diff goal/v4.kokoro..HEAD` over `tests/acceptance`, `tests/helpers`, `contracts`, `ruff.toml`, `tools/quality_gate.sh`, `stages.yaml` and match every file to an amendment (`specs/mia/amendments/`, A-359 to A-369).
6. **TC-KOK-014 is yours** (validation: a developer with only `mia_kokoro/README.md` builds an agent and runs six steps). The package ships no `skills/` or `library/`, and no core function stores a skill's pipeline as a graph.
7. **Requirement questions:** REQ-KOK-027 and IF-410 say 401 `not_logged_in`, IF-104 and MIA say `unauthenticated` (translated in `mia_graph_web.in_mias_words`). REQ-WFM-093 is `Draft`; its approval of 2026-11-11 is of the text before A-369. MIA's v1 graph routes let every logged-in account write and the core's v1 routes have no Origin check (as before; no requirement).
8. **Flaky once each, cause not found:** `contract/test_if_101_chat_api.py::test_a_failed_run_has_a_reason_in_the_record_and_the_message_real`; `test_editplus_browser` TC-GA-163.

## By hand, by the owner (2026-12-22)
- The graph page on a test server (`tests/helpers/graph_view_server.py`, throw-away data): works.
- MIA itself: the owner reported being logged in; whether that was a copy of this branch and whether a chat answered was not reported. Ask.
- `python -m MIA` does not serve the graph page; only the container stack does (`/graph/`). The stack was not built or run from this branch.

## Open with the owner (not Verify's to solve)
D numbers for the decisions of 2026-12-19 to 22; DEP-6 (the `my-claude-skills` commit, `plan.md`); status lines of `test-spec.md` and `test-requirements.md`; `decomposition.yaml` entries for IF-406 to 411; the dependency goal. A-359 to A-369: the KOKORO A block is used up, so a new amendment needs a new block from the owner. REPO (T-21 to T-23) starts after the FOLDER gate.

## Rules that still hold
Never edit protected material or a `Status:` line; never run holdout suites; `git add` with named paths; never bare `git stash`; new IDs only from `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`; ask open decisions as a questionnaire.
