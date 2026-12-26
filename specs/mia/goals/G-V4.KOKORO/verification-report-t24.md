# Verification report, addendum: G-V4.KOKORO after T-24 (the core brings its own files)

Sign with: M-x requirement-sign

**Status:** Draft (date 2026-12-26)
**Adds to:** `verification-report.md` (Verify at `737f0c51`), which stays as it is
**Branch:** goal/v4.kokoro @ `d8180c4e` (checks below from the first round at `362d61b8`, updated in a second round)   **Since the last Verify:** `737f0c51..d8180c4e` (A-378, A-379, A-390, A-391, D-1060 to D-1062, `6cd9475a`, `089905fb`)
**Core:** MIA-Kokoro `7cf20eb` (pinned); `a74f310` adds copies of the goal's specification under `specs/` (not pushed; the pin does not move)
**Reviewers:** – (human), Claude Sonnet 5.6 (AI verifier; fresh subagent, saw no implementation chat)
**Reference host:** the owner's host. Fresh clone (folder `mia`, local `goal/v4`), fresh clone of MIA-Kokoro from GitHub, new Python 3.12 venv from `requirements.lock` with `--require-hashes` plus `requirements-dev.txt`; image built from the clone under an own tag.

## Verdict
**[ ] Verified   [ ] Verified with accepted deviations   [ ] Not verified**

Proposed by Claude Sonnet 5.6, 2026-12-26 (second round): **Verified with accepted deviations.** The first round proposed *not verified* because of F-10; A-391 is installed and F-10, F-11 and F-15 are closed. **A-392 is not installed** (the patch still applies; TC-DEPS-006 is red on the image of `d8180c4e`), so F-13 stays open. To accept or route: F-12, F-13 (until A-392 is installed), F-14, F-16, F-17, and F-2 and F-4 to F-9 of the previous report.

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
| TC-DEPS-006, 008 on the image | **006 red**, also at `d8180c4e` (F-13) |
| MIA-Kokoro fresh clone, at `7cf20eb` and again at `a74f310` | 48 test files, 351 tests; TC-KOK-015 2/2 (first round); quality gate clean on all 12 lines |
| `check_sysml.sh` (both rounds) | 5 files, 0 errors |
| `check_sysml_model.py` | first round: problems (F-10); at `d8180c4e`: OK, also with the installed core to look up the `MIA-Kokoro:` paths |
| `check_core_version.py`; licence headers | ok; ok |
| `trace_check.py` | 620 errors at `d8180c4e`, the same lines as at `737f0c51` |
| `agent_check.py`, `quality_check.py` | 35 errors and ok, unchanged |
| `decomp_check.py`; `goal_check.py` | 543 to **649**; 507 to **558** (F-17) |
| `tools/check_baselines.py` | names 5 workflows without a registry entry, `extract.rules` and `verify.computable` of the core among them: not narrowed (no `library/baselines.json`, not from T-24) |
| gitleaks `737f0c51..HEAD`; `pip-audit` of the lock; bandit on `source_trust.py` | no leaks; no known vulnerabilities (`mia-kokoro` cannot be audited); clean |

## Protected material
The commits that touch protected files since `737f0c51` are A-378, A-379, A-390 and A-391, committed under the owner's name; the changed lines equal their patches. No `skip` or expected failure added. A-390 changes where files are read from, no expected value. `eval/` unchanged. `stages.yaml` changed (three `conv-*` trigger lists; a new core still triggers them through `requirements.txt`): a person reads this.

**A-391, second round.** Applying the patch to its parent gives the installed files byte for byte. Of the protected files it changes `specs/mia/test-requirements.md` only: the sixteen test requirements of the goal, each equal to the goal's text, and their IDs appended to the groups EX, DA, EP, CR; no other row changed. `architecture.sysml`: the two module entries, and the two new KOKORO requirements in the generated block; no other requirement definition added, removed or changed. N-7: 53 requirements and 20 test cases, equal to the goal's apart from History lines. The three files of `a74f310` equal the goal's files at `ebf45063` apart from a header line. No test, helper, program file, `stages.yaml`, `eval/` or requirement lock changed since the first round.

**A-392, judged as a draft** (scratch clone): TC-DEPS-006 passes on an image of `d8180c4e`, fails when the lock names another commit of the core, `test_deps_files.py` 10 OK, both model checks OK. It tightens the check where the old one could not pass and leaves every other package compared as before. Fit to install.

## The new and changed checks can fail (planted in my venv and clone, then removed)
| Plant | Caught by |
|---|---|
| core skill `verify_claim` removed | TC-KOK-020, 2 of 3 |
| a moved file copied back into MIA | TC-KOK-020, "MIA holds none" |
| `Storage.get` returns another document (previous F-1) | TC-KOK-010, now red: **F-1 closed** |

## What T-24 added
| Behaviour | Evidence | Result |
|---|---|---|
| The core brings its files | requirements KOK 052; TC-KOK-020; image and venv hold 6 skills, 10 pipelines, 40 nodes, `source_trust.json`; byte comparison | met: **F-3 closed** (its smaller description gaps were not re-checked) |
| Own entries beside them | requirements KOK 053; TC-KOK-020; own probe of the loaders | met |

OC-1 to OC-5 hold on the same checks as before; OC-5 now names `7cf20eb` (TC-KOK-016, image and venv).

## Points of the brief
- **D-1061 (2), four unstated behaviours.** All four behave as described (probed). The owner accepted them without a requirement. Two have no test in either repository: a broken own library entry leaves the default in use; a higher core version wins an unversioned reference. See F-16.
- **Checks that now meet MIA's folder only.** `check_baselines.py` and the `conv-*` runs see MIA and core. `conversion_records` sees MIA only (F-12).
- **Old core in an existing venv.** Confirmed with the plain and the hashed requirement (F-14).
- **`localhost/mia:latest`** still holds the old core; not retagged. To rebuild in Deploy.

## Findings (numbering continues the previous report)
| # | Finding | Severity | Proposed destination |
|---|---|---|---|
| F-10 | **Closed (A-391).** Was: the model check, stage 0, red since T-24 because `architecture.sysml` named two moved files as MIA's modules | was blocker | – |
| F-11 | **Closed (A-391).** Was: the two new KOKORO requirements not in the model; no `TR-KOKORO-…` in the protected test requirements | was medium | – |
| F-12 | **Narrowed checks.** `skill_converter.conversion_records` and TC-WFM-060 list MIA's `skills/` only, so `verify_claim`, `verify_computable`, `extract_claims`, `extract_claims_rules` and the two builder skills, which MIA runs, have no form-and-verdict record checked. The same for TC-WFM-056 (nodes of the checkout), TC-RUN-001 (no triggers on internet skills), TC-RUN-013 (names no skill) and `tools/make_core_fixtures.py` (would now write fewer fixtures). I repeated TC-WFM-060's records, TC-RUN-001 and TC-RUN-013 over MIA and core: they hold today | medium | Plan: amendment (count MIA plus core, as D-1061 (3) did), or accept |
| F-13 | TC-DEPS-006 fails on the image: `pip list` gives `mia-kokoro` as `0`, the check expects the lock's archive URL. The only difference. Red since the URL pin (REPO T-23), not from T-24. **Still open: A-392 is drafted and judged fit, not installed** | medium | owner: `bash tools/apply_amendment_a392.sh`, then `--do`; only TC-DEPS-006 needs a re-run |
| F-14 | `pip install -r` keeps the old core in an existing venv (version `0` both times). MIA then stops at import (`source_trust.py` needs a name the old core lacks), so it is not silent; no runbook line says how to move | low | core: raise the version with every pinned commit; else runbook |
| F-15 | **Closed (`089905fb`).** Both READMEs now name the files as the core's | was low | – |
| F-16 | D-1061 (2): behaviour in the code that no requirement states, two of the four untested | low | accept (owner's decision stands); a test in MIA-Kokoro would keep them |
| F-17 | **What A-391's copy into N-7 costs.** `decomp_check` +106, exactly as its note says: for each of the 53, "Level low but node N-7 is high" and "no parent one level up". `goal_check` +71 −20, **not in the note**: 53 "not derived from a top-level item" for G-V4 and 18 "not in the scope of G-V4.KOKORO" for the subgoals. The `requirement-mode` form check now also reports the N-7 file's IDs as defined twice (2 such lines before, 19 or more after; its output is capped). Nothing keeps the copies in step (they are equal today); the N-7 test specification's header still says 001 to 051. No requirement's content changed, and `decomp_check` was red before, so no check flips. The owner's request reads as "not absent of Kokoro": the copy in MIA-Kokoro (`a74f310`) may serve that alone | medium | owner: accept, or an amendment that takes the low-level copy out of N-7 |

F-2 and F-4 to F-9 of the previous report: not touched by T-24, not re-checked, still open.

## Not run
| Check | Why |
|---|---|
| Stage 4 (`conv-*`, `test_builder_equivalence`), `test_builder_host_only` network check | real models excluded |
| Real sides of IF-103, 404, 405 (skipped by the suites); IF-101, 106, 107 skips | real server or network; skips as written in the tests |
| `tests/smoke/`, current-state deployment, `run_stages.py`, `merge_gate.py` | Deploy phase; MIA has no CI |
| The fresh developer agent run of the previous report | not repeated; TC-KOK-020 covers F-3 |
| Second round: the full suites, JavaScript, PostgreSQL | not repeated: no test, program file or lock changed. 43 modules that read the changed files were run (337 tests, all OK) and TC-DEPS-006; `test_deploy_current.py` and `test_character_stack.py` among the matches were left out |
| TC-KOK-014 (a person), TC-KOK-019 rebuild, semgrep, mutation tests, licence bill of materials | as in the previous report |

## Deviations of this verification
- Modules with a hard-coded `localhost/mia:latest` were run through a wrapper that sets the module's constant to my image; no file of the repository changed.
- A model-server stand-in listened on `0.0.0.0:18434` during the run, so that the stack test's containers could reach it.
- A stub `tailscale` was first in `PATH`. `test_tailscale.py` was run without its TD-62 case, but `test_checkout_untouched.py` runs that module as a whole: the case reached the real `tailscale serve`, and the process outlived the test. I stopped that one.
- The Ollama log shows three `POST /api/chat` from the container network, 17:00:05 to 17:00:24 CET, during my root suite. Every address I set pointed at a stand-in or at nothing, and the live stacks were in use by others; the source is not established. No result here depends on a model's answer.
- The chat stage of the tests removed a container `mia-test-chat-on-stub` that existed, stopped, before the run.

## Goal acceptance (changes to the previous report)
52 of 53 requirements verified; the one for a person (TC-KOK-014) is open. No frozen requirement changed by T-24 or A-391 (its copies have the goal's text). F-1, F-3, F-10, F-11 and F-15 closed.

## After the second round (2026-12-26, main session, not the reviewer)
This session implemented T-24 and wrote the two tests below, so this section is not independent review.

| Finding | Owner's decision (D-1063) | State |
|---|---|---|
| F-12 | plan amendment: the narrowed checks count MIA plus core | open until installed: `specs/mia/amendments/A-393-note.md` drafted and tried in a scratch clone (`bash tools/apply_amendment_a393.sh --do`) |
| F-13 | closes with A-392 | **closed**: A-392 installed (`637b49f5`); TC-DEPS-006 and 008 pass on an image built from that commit (`localhost/mia:deps-a392`) |
| F-14 | runbook line in Deploy | open |
| F-16 | add the two tests | **closed**: MIA-Kokoro `8c4ab0a` (not pushed; the pin stays `7cf20eb`), `tests/test_default_files.py` 12 OK, both new tests fail on a planted fault, quality gate clean |
| F-17 | accepted until the merge into `goal/v4`, then one copy stays | open until then |
| F-2, F-6, F-7, F-9 | one amendment batch after the merge into `goal/v4` (D-1064) | open |
| F-4 | accepted with a deferral record (D-1064) | open: the `TD` is not yet written |
| F-5 | backlog: stack tests default to the stand-in (D-1064) | open |
| F-8 | the owner, before the Commit phase (D-1064) | open |

