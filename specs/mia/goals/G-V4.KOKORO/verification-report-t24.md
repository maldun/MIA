# Verification report, addendum: G-V4.KOKORO after T-24 (the core brings its own files)

Sign with: M-x requirement-sign

**Status:** Draft (date 2026-12-26)
**Adds to:** `verification-report.md` (Verify at `737f0c51`), which stays as it is
**Branch:** goal/v4.kokoro @ `362d61b8`   **Since the last Verify:** `737f0c51..362d61b8` (A-378, A-379, A-390, D-1060 to D-1062, `6cd9475a`)
**Core:** MIA-Kokoro `7cf20eb` (pinned)
**Reviewers:** – (human), Claude Sonnet 5.6 (AI verifier; fresh subagent, saw no implementation chat)
**Reference host:** the owner's host. Fresh clone (folder `mia`, local `goal/v4`), fresh clone of MIA-Kokoro from GitHub, new Python 3.12 venv from `requirements.lock` with `--require-hashes` plus `requirements-dev.txt`; image built from the clone under an own tag.

## Verdict
**[ ] Verified   [ ] Verified with accepted deviations   [ ] Not verified**

Proposed by Claude Sonnet 5.6, 2026-12-26: **Not verified, for one reason (F-10): a stage-0 check that passed at `737f0c51` is red because of T-24.** The behaviour of T-24 is verified: REQ-KOK-052 and 053 are met, the moved files are byte-identical, the previous F-1 and F-3 are closed. F-10 is two module paths in the architecture model; once it is fixed and `tools/check_sysml_model.py` and `tools/check_sysml.sh` are green, the proposal is **verified with accepted deviations** without repeating the rest.

## Eval criteria: re-judged, none applies
`skills/` and `library/` changed by moving, so "unchanged" no longer holds as a reason. Compared file by file: 172 files at `737f0c51` = 103 in MIA + 69 in the installed core, no file missing, added, changed or present twice. TC-KOK-017 (same model requests on a scripted model) and TC-KOK-011 (replay) pass; the digests of `test_core_characterization.py` are unchanged. No prompt, schema, budget, pin, suite or baseline changed (`eval/` untouched since `plan-baseline-kokoro`). So no eval run, holdout, red-team, budget or transcript check. No holdout was opened.

## Checks run
| Check | Result |
|---|---|
| Root suite, 263 modules one by one | 2795 tests; 4 skipped, 1 expected failure. One module red only under my environment override (`test_ollama_remote`, I had set `MIA_OLLAMA_HOST`); 9/9 without it |
| Acceptance, 139 modules one by one | 1 red: `test_reviewctx_routes` TC-RCX-013 (red before this goal). The six Playwright modules then run with `requirements-browser.txt` added: all pass |
| Image tests (TC-VPB, TC-OPR, browser modules) | pass on the image of this clone; stack tests against the IF-103 stand-in |
| IF-411; IF-102 on PostgreSQL; `test_storage_postgres.py` | 3/3; 12 OK; 45 OK |
| TC-IF-409-03, 20 runs | 20/20 |
| JavaScript; integration steps | 404/404; 23 Python and 4 JavaScript steps, 0 failed |
| TC-DEPS-006, 008 on the image | **006 red** (F-13) |
| MIA-Kokoro fresh clone | 48 test files, 351 tests; TC-KOK-015 2/2; quality gate clean on all 12 lines |
| `check_sysml.sh` | 5 files, 0 errors |
| `check_sysml_model.py` | **PROBLEMS** (OK at `737f0c51`), F-10 |
| `check_core_version.py`; licence headers | ok; ok |
| `trace_check.py` | 622 errors, 620 at `737f0c51`; the 2 new ones in F-11 |
| `goal_check.py`, `agent_check.py`, `decomp_check.py`, `quality_check.py` | 507, 35, 543 errors and ok: the same before and after |
| `tools/check_baselines.py` | names 5 workflows without a registry entry, `extract.rules` and `verify.computable` of the core among them: not narrowed (no `library/baselines.json`, not from T-24) |
| gitleaks `737f0c51..HEAD`; `pip-audit` of the lock; bandit on `source_trust.py` | no leaks; no known vulnerabilities (`mia-kokoro` cannot be audited); clean |

## Protected material
The three commits that touch protected files since `737f0c51` are A-378, A-379 and A-390, committed under the owner's name; the changed lines equal their patches. No `skip` or expected failure added. A-390 changes where files are read from, no expected value. `eval/` unchanged. `stages.yaml` changed (three `conv-*` trigger lists; a new core still triggers them through `requirements.txt`): a person reads this.

## The new and changed checks can fail (planted in my venv and clone, then removed)
| Plant | Caught by |
|---|---|
| core skill `verify_claim` removed | TC-KOK-020, 2 of 3 |
| a moved file copied back into MIA | TC-KOK-020, "MIA holds none" |
| `Storage.get` returns another document (previous F-1) | TC-KOK-010, now red: **F-1 closed** |

## Requirements added
| Requirement | Evidence | Result |
|---|---|---|
| REQ-KOK-052 | TC-KOK-020; image and venv hold 6 skills, 10 pipelines, 40 nodes, `source_trust.json`; byte comparison | met: **F-3 closed** (its smaller description gaps were not re-checked) |
| REQ-KOK-053 | TC-KOK-020; own probe of the loaders | met |

OC-1 to OC-5 hold on the same checks as before; OC-5 now names `7cf20eb` (TC-KOK-016, image and venv).

## Points of the brief
- **D-1061 (2), four unstated behaviours.** All four behave as described (probed). The owner accepted them without a requirement. Two have no test in either repository: a broken own library entry leaves the default in use; a higher core version wins an unversioned reference. See F-16.
- **Checks that now meet MIA's folder only.** `check_baselines.py` and the `conv-*` runs see MIA and core. `conversion_records` sees MIA only (F-12).
- **Old core in an existing venv.** Confirmed with the plain and the hashed requirement (F-14).
- **`localhost/mia:latest`** still holds the old core; not retagged. To rebuild in Deploy.

## Findings (numbering continues the previous report)
| # | Finding | Severity | Proposed destination |
|---|---|---|---|
| F-10 | **The model check is red since T-24.** `specs/mia/architecture.sysml` lines 834 and 858 name `skills/extract_claims.md` and `library/source_trust.json` as modules of MIA; both moved. `model-ids` is stage 0 of `stages.yaml` and `sysml-parse` needs it, so the stage ladder cannot pass | **blocker** (small fix) | Plan: amendment of the two entries (`MIA-Kokoro:...`, as the entry beside them) |
| F-11 | REQ-KOK-052 and 053 are not among the generated requirements of the model (it ends at KOK-051): 2 new `trace_check` errors, and no part satisfies them. Beside it, not from T-24: no `TR-KOKORO-…` is in the protected `specs/mia/test-requirements.md`, although the goal's file says they go there | medium | Plan: same amendment as F-10 (`tools/gen_node_requirements_model.py`); owner for the second |
| F-12 | **Narrowed checks.** `skill_converter.conversion_records` and TC-WFM-060 list MIA's `skills/` only, so `verify_claim`, `verify_computable`, `extract_claims`, `extract_claims_rules` and the two builder skills, which MIA runs, have no form-and-verdict record checked. The same for TC-WFM-056 (nodes of the checkout), TC-RUN-001 (no triggers on internet skills), TC-RUN-013 (names no skill) and `tools/make_core_fixtures.py` (would now write fewer fixtures). I repeated TC-WFM-060's records, TC-RUN-001 and TC-RUN-013 over MIA and core: they hold today | medium | Plan: amendment (count MIA plus core, as D-1061 (3) did), or accept |
| F-13 | TC-DEPS-006 fails on the image: `pip list` gives `mia-kokoro` as `0`, the check expects the lock's archive URL. The only difference. Red since the URL pin (REPO T-23), not from T-24; the previous Verify skipped it (no `MIA_DEPS_IMAGE`) | medium | Plan: amendment of the protected check |
| F-14 | `pip install -r` keeps the old core in an existing venv (version `0` both times). MIA then stops at import (`source_trust.py` needs a name the old core lacks), so it is not silent; no runbook line says how to move | low | core: raise the version with every pinned commit; else runbook |
| F-15 | `deploy/README.md` line 44 tells the user that their trust file is laid over `library/source_trust.json`, which MIA no longer holds; `ui/README.md` line 407 likewise names `library/nodes/check.*` | low | Implement |
| F-16 | D-1061 (2): behaviour in the code that no requirement states, two of the four untested | low | accept (owner's decision stands); a test in MIA-Kokoro would keep them |

F-2 and F-4 to F-9 of the previous report: not touched by T-24, not re-checked, still open.

## Not run
| Check | Why |
|---|---|
| Stage 4 (`conv-*`, `test_builder_equivalence`), `test_builder_host_only` network check | real models excluded |
| Real sides of IF-103, 404, 405 (skipped by the suites); IF-101, 106, 107 skips | real server or network; skips as written in the tests |
| `tests/smoke/`, current-state deployment, `run_stages.py`, `merge_gate.py` | Deploy phase; MIA has no CI |
| The fresh developer agent run of the previous report | not repeated; TC-KOK-020 covers F-3 |
| TC-KOK-014 (a person), TC-KOK-019 rebuild, semgrep, mutation tests, licence bill of materials | as in the previous report |

## Deviations of this verification
- Modules with a hard-coded `localhost/mia:latest` were run through a wrapper that sets the module's constant to my image; no file of the repository changed.
- A model-server stand-in listened on `0.0.0.0:18434` during the run, so that the stack test's containers could reach it.
- A stub `tailscale` was first in `PATH`. `test_tailscale.py` was run without its TD-62 case, but `test_checkout_untouched.py` runs that module as a whole: the case reached the real `tailscale serve`, and the process outlived the test. I stopped that one.
- The Ollama log shows three `POST /api/chat` from the container network, 17:00:05 to 17:00:24 CET, during my root suite. Every address I set pointed at a stand-in or at nothing, and the live stacks were in use by others; the source is not established. No result here depends on a model's answer.
- The chat stage of the tests removed a container `mia-test-chat-on-stub` that existed, stopped, before the run.

## Goal acceptance (changes to the previous report)
52 of 53 requirements verified; the one for a person (TC-KOK-014) is open. No frozen requirement changed by T-24. F-1 and F-3 closed.
