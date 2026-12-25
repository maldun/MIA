# Verification report: G-V4.KOKORO.REPO (MIA-kokoro in a repository of its own)

Sign with: M-x requirement-sign

**Status:** Approved (date 2026-12-25, written by the agent as verifier)
**Goal:** G-V4.KOKORO.REPO (subgoal of G-V4.KOKORO), supervised
**Branch:** goal/v4.kokoro.repo @ `e2680ae7` (last program change `e3d1e675`)   **Parent line of work:** goal/v4.kokoro @ `d6c4e51b`   **Core:** MIA-Kokoro `f818738` (pinned), `main` `aa38613` (adds one test file)
**Date:** 2026-12-25   **Reviewers:** (human review pending), Claude Sonnet 5.6 (AI; fresh session, did not see the implementation; signs this report as the verifier)
**Reference host:** the owner's host. Clean clones of the worktree and of MIA-Kokoro from GitHub; a new venv installed from `requirements.lock` with `--require-hashes`; image built by the verifier from the clean clone (`localhost/mia:verify-kokoro`, `latest` for the run, then put back to `9206eeb93719`; the image is removed).

## Verdict
**[ ] Verified   [X] Verified with accepted deviations   [ ] Not verified**   (the owner ticks one; not pre-filled)

Proposed by Claude Sonnet 5.6, 2026-12-25: **Verified with accepted deviations**. OC-1 to OC-3 hold on the checks named for them. Open: the stage 4 runs (F-1, skipped by the owner), a requirement text that lags its relaxation (F-2), unapproved interface requirements (F-3) and bookkeeping (F-4 to F-7).

Approved by: Mal'Dun Finsterschreck, 2026-12-25

## Automated checks (local runs; MIA has no CI, so there is no CI stage log)
| Check | Result |
|---|---|
| Root suite, clean clone, new venv | 2796 run, 4 skipped, 2 expected failures, 1 failure caused by the verifier's clone being named `MIA`; `test_make_voice_lines` 4/4 OK in a clone with another name |
| Acceptance, 138 files one by one | 2 red. `test_rules_rule_set` only because the clone had no local `goal/v4` branch: 9/9 OK with it. `test_reviewctx_routes` TC-RCX-013 (branch diff against an old commit; reported red before this goal) |
| JavaScript | 404/404 |
| PostgreSQL | `contract_postgres.sh` exit 0; `test_storage_postgres.py` 12 OK |
| Container | image builds from the clean clone and reports core commit `f818738`; `test_delivery_on_stack` 5/5 (run again on its own); the browser tests of the root and acceptance runs used this image |
| MIA-Kokoro, fresh clone | `tools/run_tests.sh`: 47 files, 340 tests pass; `quality_gate.sh` clean (all 12 lines, `audit` included); TC-KOK-015 2/2 |
| Pin | sha256 of the downloaded archive of `f818738` equals the lock; `core_commit()` reports it; `check_core_version.py` ok; dependencies of `pyproject.toml` equal `requirements-core.txt` |
| Protected material vs parent | every changed file equals its amendment draft byte for byte (A-373 test, A-374, A-375 part 2, A-376; A-373's `stages.yaml` is superseded by A-375's). `ruff.toml`, `pyrightconfig.json`, `quality_gate.sh` moved to the core; the first two byte equal, the gate differs only in where it finds the package. `eval/`, `benchmarks/`, `contracts/` unchanged; no skill, prompt or pin changed. Approvals: D-1036 to D-1038 and the owner's installs |
| Traceability and goals | `trace_check.py`: same errors as on the parent (620 lines each). `goal_check.py`: 3 new errors (F-3) |
| Model and decomposition | `check_sysml.sh` 5 files, 0 errors; `check_sysml_model.py` OK; `decomp_check.py` 541 errors (543 on the parent), none new; `binding_check.py` no error |
| Secrets, static, dependencies, licence | gitleaks over `d6c4e51b..HEAD` (8 commits): none; gate `secrets` on the core ok; `pip-audit` on the installed venv: no known vulnerability (`mia-kokoro` itself is not on PyPI); `check_licence_headers.py` ok; bandit on the six touched files: B113 (medium) and B201 (high) reported, both on lines this goal did not change (diff of those files is the `root` argument only) |
| Not run | stage 4 (F-1); semgrep; `node_boundary_check.py` (N-7 has no `code:`); no current-state deployment inspected |

## Outcomes and verification matrix
| Outcome / requirement | Evidence | Result |
|---|---|---|
| OC-1; REQ-KOK-050, 051 | TC-KOK-016 (`test_kokoro_version`), stage step `core-version`, archive hash | met |
| OC-2; REQ-KOK-040, 041, 044, HR-015 | TC-KOK-010, 011, 017 in the acceptance run on the pinned core | met |
| OC-3; REQ-KOK-046, 047 | TC-KOK-015 and the gate in MIA-Kokoro | met |
| OC-3; HR-020 (TC-KOK-019) | rebuild run, below | met in round 2 (F-5) |

**TC-KOK-019 (module `graph_order.py`, the owner's choice).** A fresh agent got a specification package only (REQ-RUN-035, REQ-WFM-058, D-246, D-251, the interface, IF-301) and reported that it read nothing else.
- Round 1 failed: the graph had no header fields. The package lacked the stored form (IF-104) and the accepted cases, both of which TR-KOKORO-016 requires. This was the verifier's omission.
- Round 2, with those two texts: AC-042 (hello agent, all steps), AC-043 (`identical`) and the HR-015 corpus test pass.
- With the rebuilt module, three other test files still differ: run-order oracle, migration import, core characterization. With the original node and edge ids put into the rebuilt module, the first and third pass; migration import still compares the whole stored graph (F-5). The step order of the converted skills compared equal in every case the oracle test compares.

**Moved tests (independent check).** 45 test files left MIA for MIA-Kokoro (plus `test_kokoro_quality`, rewritten there). Test functions: 324 before, 324 after. Differences other than imports and headers: paths, `realpath` in two places, and re-recorded digests (harness signatures, sandbox constants, `SCHEMA_DIR`). The old digests were not reproduced by the verifier.

**Core behaviour change.** Against the parent's `mia_kokoro/`, the program differences are: the root folder is handed in (default: working folder), the schema files moved into the package, the commit is reported. MIA passes `root` in `web_app.py`, `tools/eval.py` and `mia_registrations.py`. `migrate.py` and `run_explain.py` build a `Core` without a conversion folder, so they read no relative path.

## Test requirements
| Test requirement | Met? |
|---|---|
| TR-KOKORO-016 (rebuild: fresh agent, specification only) | independence yes; package complete only in round 2; done for one module (F-6) |
| TR-KOKORO-013 (gate and configuration as installed) | yes |

## Review findings
| # | Finding | Severity | Destination |
|---|---|---|---|
| F-1 | Since A-375 the five `conv-*` stage 4 runs start on a change of `requirements.txt`; T-23 changed it. Not run | accepted deviation | owner's decision 2026-12-25 (questionnaire) |
| F-2 | REQ-DEPS-006 (Binding: fixed, `name==version` for every entry) and 007 are relaxed by D-1038 and A-375, but their text is unchanged | medium | Plan: amendment |
| F-3 | IF-406 to 411 and N-7 are `Draft`, parents mapped by the agent. `goal_check.py` now reports GL5 twice for IF-408 and GL8 for IF-409 (unsupervised G-V4.TINY) | medium | owner: approve or re-map |
| F-4 | Phases table of `goal.md` still reads Plan "in progress", Implement "open" | low | before Commit |
| F-5 | Node ids, edge ids, order-node names and list order of the converted graphs are observable (tests compare them) and stated in no requirement | low | Plan: binding map |
| F-6 | TR-KOKORO-016 asks for a rebuild of each module a FOLDER slice moved; HR-020 asks for one module of the owner's choice | low | Plan: amendment |
| F-7 | In MIA-Kokoro, `checks`, `core_characterization`, `extraction`, `harness`, `library`, `research`, `verification`, `number_gate` have little or no direct test; their tests stay in MIA | low | backlog |

Known and unchanged: N-2.3, N-2.4, N-3, N-4.1, N-6 are not re-cut; `tests/integration/N-0/step_07` does not exist. After the merge an old checkout keeps a `mia_kokoro/` with only `__pycache__`; `mia312` is shared and holds the pinned core, which a worktree of another branch may import.

## Goal acceptance
| Item | Result |
|---|---|
| Requirements in scope | REQ-KOK-040, 041, 044, 046, 050, 051 verified (6/6) |
| Nothing outside the goal's parts touched | as far as the diff shows; test and spec changes follow A-373 to A-376 |
| Stop conditions | logged in the implementation log (REPO T-21 to T-23) |
| Exit criterion | OC-1 to OC-3 met, with F-1 open |

## Accepted deviations
| Deviation | Reason | Accepted by |
|---|---|---|
| F-1: stage 4 not run | owner's choice in this session: skip; the core's program changes are path handling, schema folder and version report | owner (chat, 2026-12-25) |

## Notes for Phase 7
- A change of the core now reaches MIA only as a new commit in `requirements.txt`; watch whether that is practical in daily work.
