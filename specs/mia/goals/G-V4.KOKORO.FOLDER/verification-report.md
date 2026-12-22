# Verification report: G-V4.KOKORO.FOLDER

**Goal:** G-V4.KOKORO.FOLDER (subgoal of G-V4.KOKORO), supervised (quality slices T-11 to T-16 unsupervised, accepted at this gate, D-978)
**Branch:** goal/v4.kokoro.folder @ `0f9b1b34`   **Parent line of work:** goal/v4.kokoro @ `69c8abc5`   **Plan baseline:** `plan-baseline-kokoro`
**Date:** 2026-12-22   **Reviewers:** – (human), Claude Sonnet 5.6, fresh session (AI verifier; two Sonnet reviewer subagents for the differential review, one for the description dry run)

## Verdict
**Not verified** (proposal).

- OC-1, OC-2 and OC-4 hold as far as their checks go.
- OC-3 is not met as written: A-368 grants exceptions (known), and one further `exec` was rewritten so that the gate no longer sees it (finding F1).
- The goal is structure only (D-964), and four behaviour differences exist that the log does not list (F2 to F5).

Proposed by: Claude Sonnet 5.6, 2026-12-22.   Approved by: –

## Automated checks
No CI: all runs were made by the verifier on this machine, in a fresh clone (folders `MIA` and `lower/mia`), venv `mia312` (existing venv, not rebuilt from a lock file), no model. Logs were in the session scratchpad and are not kept.

| Check | Result |
|---|---|
| `python -m unittest discover -s tests` (11 min, alone) | 3058 run, 1 failure, 7 skipped, 2 expected failures. The failure is from the clone's folder name (`test_make_voice_lines` wants a folder not named `MIA`); in the worktree the module passes |
| `tests/acceptance/kokoro/*.py` | all pass but `test_kokoro_quality` (gate) |
| `tests/acceptance/contract/*.py` | all pass |
| `tests/acceptance/test_*.py` | all pass but `test_reviewctx_routes` TC-RCX-013 (branch changes program files, expected) and, in the clone only, `test_rules_rule_set` (no local `goal/v4`; 9 of 9 in the worktree) |
| `tests/test_storage_postgres.py`; `tools/contract_postgres.sh` | 45 pass; 12 pass |
| JavaScript tests | pass |
| Quality gate, lowercase folder | only `audit` (Flask 3.1.0, lxml 5.3.0, requests 2.32.3) |
| Quality gate, folder `MIA` | `audit` and `lint` N999 (F8) |
| `tools/check_sysml.sh specs/mia/architecture.sysml` | clean |
| `tools/check_sysml_model.py` | CON-1: parent line is OK, this branch is not (F9) |
| `trace_check.py`, `goal_check.py` | output identical to the parent line (old errors, none new) |
| Protected material vs. parent | 17 files; A-362 to A-368 commits equal their drafts byte for byte; A-359 and A-360 have no draft or note (F10) |
| `eval/`, `skills/`, `library/` | unchanged |
| `refactor_check.py --base goal/v4.kokoro` | R1: refactor commits `46b18450`, `558ad63f`, `738d3818` also change unit test files; R3: no `Kind:` line (F11) |
| `agent_config_diff.py` | `ruff.toml`, `stages.yaml` changed (amendments); for a person to read |
| Secrets: gitleaks over `69c8abc5..HEAD` (52 commits) | 6 hits, all false positives (`REQ-API-103` requirement lines in amendment drafts); package scan clean |
| Dependencies | `requirements-core.txt` unchanged; `requirements-dev.txt` adds `types-networkx` with hash (noted there as owner approved 2026-12-20, no D number) |
| Licence | 105 of 105 `.py` files of `mia_kokoro` carry the MPL-2.0 header; `LICENSE` present (D-1023) |
| semgrep | **not run** (not installed) |
| License bill of materials, deployable container build, mutation testing | **not run** |

## Verification matrix
| Requirement | Method | Evidence | Result |
|---|---|---|---|
| REQ-KOK-026 to 028, 030 | test | IF-410 suite (real side), `test_graph_web_access.py` | met |
| REQ-KOK-029 | test | TC-KOK-003, `test_graph_web_access.py` | met |
| REQ-KOK-034, 036 | test | TC-KOK-007, TC-KOK-006 | met |
| REQ-KOK-037, 038 | test | TC-KOK-008 | met (one message now says "ships with the core", F12) |
| REQ-KOK-039 | test | TC-KOK-009 | met |
| REQ-KOK-040, 041, 044 | test | TC-KOK-010, 011, 017 | met on the reference corpus; see F4 for a damaged record |
| REQ-KOK-042, 045 | test, differential review | TC-KOK-012; no security regression found | met |
| REQ-KOK-043, 049 | test | TC-KOK-013 | met |
| REQ-KOK-046 | static analysis | TC-KOK-015 | **not met**: `audit` open (accepted earlier for the dependency goal); F1 |
| REQ-KOK-047 | test | TC-KOK-015 configuration equals A-328 / A-368 | met |
| REQ-KOK-048 | demonstration | TC-KOK-014, a person's | **open**; dry run by an agent did 5 of 6 steps (F6) |

Test requirements (M41): no model, fake fidelity through the contract suites (fake and real sides run), TR-KOKORO references of the cut used as installed. I did not rebuild the table per TR.

## Specification vs. code (M42)
| Direction | Item | Finding | Destination |
|---|---|---|---|
| specified, not done | NFR-034 / REQ-KOK-046 | F1 | owner, then Implement or amendment |
| done, not specified | unknown keywords accepted, usage detection, record overwrite | F2 to F4 | Implement |
| specification contradiction | REQ-KOK-027 / IF-410 `not_logged_in` vs IF-104 `unauthenticated` | built as `not_logged_in`, translated for MIA | owner |

Differential review (old root modules against `mia_kokoro`): toolbox, sandbox, web tools, storage, web routes, runner, library, graph modules, research and check functions, shipped skills on fake models. Not compared: `web_app.py` started, PostgreSQL side by side, stored-graph runs through `Core`, successful save/restore/move through the web routes; `core`, `converted_run`, `harness*`, `graph_service`, `graph_edit` by reading only. I did not review the 52 commits one by one.

## Review findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| F1 | `mia_kokoro/toolbox.py:516` runs trusted transform code with `types.FunctionType(compile(...), ns)()`. Probe: the same code with `exec` gives ruff S102 and bandit B102, this form gives neither. The log (T-11 leftovers) says so; no owner decision is recorded and the handover does not mention it. In effect an exception without an amendment (OC-3, REQ-KOK-046, P9). The `OpenTable` registries passing the constants check are the milder case of the same kind | high | owner: A-368-style listed exception (needs an amendment block), or another design |
| F2 | Unknown or misspelled keywords are silently dropped where signatures became `**options`: `Runner`, `Runner.run`/`Core.run`, `RunLog.start`, `Library.add_case`, `EventStream`, `emit`, `context_builder.build`, `checked`, `node_collect`. The parent raises `TypeError`. A misspelled `should_stop` or `on_event` is lost. No current caller does it | medium | Implement (`keywords.check_keywords`), test first |
| F3 | `mia_kokoro/pipeline.py:1083` uses `isinstance(model, UsageChatModel)` instead of `hasattr`: a model that offers `chat_with_usage` through `__getattr__` is not seen, and its token budget is then estimated. Reproduced: budget 100, 10000 tokens: parent `budget`, branch `done`. MIA unaffected | medium | Implement, test first |
| F4 | `mia_kokoro/storage_files.py:161`: a record file holding a JSON object or string is overwritten instead of refused (`[*old, entry]` unpacks keys). Reproduced: parent `TypeError`, file kept; branch writes `["k", {...}]`, old content gone. Only with a damaged or hand-edited file | medium | Implement, test first |
| F5 | Sandboxed scripts have about 6 fewer recursion frames (runner now started through `runpy` from a zip): `f(995)` works on the parent, `RecursionError` on the branch (reviewer's reproduction, not repeated by me) | low | Implement or accept |
| F6 | From `mia_kokoro/README.md` alone, a context cannot be built: line 397 says `context_build` and `context.build` are not part of the package. TC-KOK-014 asks for exactly that from the description. Also unclear: graph format, `graph_items`/`model` of `build_context`, wire names as keyword arguments, `status` and `inputs.schema` of a pipeline | medium | owner / Implement; before REPO at the latest |
| F7 | `research.anchor_answer` with a non-dict answer and an unhashable passage number answers `unknown` where the parent raised (reviewer's reproduction). Cannot come from `collect_passages` | low | accept |
| F8 | N999 does not vanish in a folder named `MIA` (the main checkout): the gate and TC-KOK-015 will show `lint` there after the merge. A lowercase folder is clean | low | owner (delete the root `__init__.py`, decided for later) |
| F9 | CON-1 check fails since `527b15ae` (D-1023): the high-level spec sentence changed, the `doc` in `architecture.sysml` did not. The handover calls it older than the goal | low | Implement (one doc line) |
| F10 | A-359 and A-360 have no draft or note under `specs/mia/amendments/`; the commits carry the agent's co-author line. Approval rests on the log only, and cannot be compared with a patch. For A-362 to A-369 the drafts match; approval also rests on the log | medium | owner confirms at the gate |
| F11 | Three `refactor:` commits change unit tests (stand-in paths, new characterization tests), no `Kind:` line | low | note |
| F12 | `toolbox` `not_exportable` text changed from "ships with MIA" to "ships with the core", not listed as a change | low | accept |
| F13 | `storage_postgres_constants.SCHEMA_DIR` reads MIA's `deploy/db`: the package alone cannot set up a database | low here, blocks REPO | owner, REPO |

Known and listed in the implementation log, to be accepted with the goal: `...Error` class names (`type(e).__name__` differs), stored graph with only `model.name` runs on the default model until saved, `transform_replaced` run-log line (REQ-WFM-093 is `Draft`), neutral messages, `Runner` without model raises `NodeError`, number gate detail not cut (old defect). v1 graph routes let every logged-in account write and the core's v1 routes have no Origin check (as before, no requirement).

## Quality evidence per characteristic (M32)
Not rebuilt per characteristic; this goal is structure only. Functional suitability: reference and contract suites. Security: differential review, gate `sast`/`secrets`, gitleaks. Maintainability: gate (F1). Flexibility: TC-KOK-006 to 009. Performance: not measured.

## Agent verification
No model step, prompt, skill, pipeline file or suite changed (`eval/`, `skills/`, `library/` unchanged), so no eval run, holdout, red-team, budget or pin check applies. Replay: TC-KOK-011 (reference corpus of the cut) passes.

## Owner decisions on the findings (questionnaire, 2026-12-22)
| Finding | Decision | Applied by |
|---|---|---|
| F1 `FunctionType` | **Accept as is**, recorded openly as an exception to the gate: trusted transform code runs in the MIA process through `types.FunctionType` (SC-09), which ruff S102 and bandit B102 do not see | amendment below; no code change |
| OC-3 wording | **Amend OC-3**: no exception other than those listed by amendment | amendment below |
| F2 to F5 | **Fix all four** before the FOLDER gate (includes the sandbox recursion depth) | Implement, `handover-2026-12-22-verify-fixes.md`; then re-verification |
| F6 README gap | **In REPO**; known limit until then: TC-KOK-014 can pass only with MIA's repository at hand | REPO plan |

**Amendment A-370 (drafted 2026-12-22, installed by the owner 2026-12-23; block A-370..379 from the owner; `specs/mia/amendments/A-370-note.md`, `tools/apply_amendment_a370.sh`).** It has to cover both decisions, or F1 stays in conflict with the text: OC-3 in `G-V4.KOKORO/goal.md` and `G-V4.KOKORO.FOLDER/goal.md`, and REQ-KOK-046 (today "no exception other than the per-file exceptions of amendment A-368") with its mirror in `architecture.sysml`; each names the in-process execution of trusted transforms as a listed exception.

## Accepted deviations
| Deviation | Reason | Accepted by |
|---|---|---|
| `audit` open | dependency goal (owner 2026-12-19) | earlier decision, to be confirmed |
| F1, hidden-form `exec` in `toolbox.py` | SC-09 | owner, 2026-12-22 (questionnaire); text change pending |
| F6, context build not buildable from the README | solved in REPO | owner, 2026-12-22 (questionnaire) |

## Still to be done by a person
- TC-KOK-014: build an agent from the README alone.
- Done, owner 2026-12-22: MIA from this branch (`579b63d9`, second instance through `deploy/deploy-current.sh`, container image built, the script's version and SMOKE-RULES-001 checks included) answered a chat. Through the containers `/graph/` opens with an empty list: the release data holds no graph records (neither files nor database). The graphs the owner saw before were the test graphs of a throwaway server (`tests/helpers/graph_view_server.py` on this branch, before the Verify handover, account `anna`); the owner then reported that graphs seem to work. **Saving a graph through the container stack is not checked.**
- Read `ruff.toml`, `tools/quality_gate.sh`, `stages.yaml` changes.
- `Status:` lines, D numbers, DEP-6, `decomposition.yaml` entries for IF-406 to 411 (open, as in the handover).
