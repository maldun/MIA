# Verification report: G-V4.DEPS (dependencies without known flaws)

Sign with: M-x requirement-sign

**Status:** Approved (2026-12-24, written by the agent as verifier)
**Goal:** G-V4.DEPS (subgoal of G-V4), supervised
**Branch:** goal/v4.deps @ `0350ea3e` (first run: `d54051f7`)   **Parent line of work:** goal/v4.kokoro   **Plan baseline:** tag `plan-baseline-deps` (`d170646e`)
**Date:** 2026-12-24   **Reviewers:** (human review pending), Claude Sonnet 5.6 (AI; fresh session, did not see the implementation; signs this report as the verifier)
**Reference host:** the owner's host; venv `mia312` (not changed); image `localhost/mia:deps-verify`, built by the verifier with `--no-cache` from `d54051f7` (`MIA_VERSION=dev+d54051f7`), removed afterwards.

## Verdict
**[ ] Verified   [ ] Verified with accepted deviations   [ ] Not verified**   (the owner ticks one; not pre-filled)

Proposed by Claude Sonnet 5.6, 2026-12-24, after the re-verification of `0350ea3e`: **Verified with accepted deviations**. F-1 to F-3, F-5, F-6, F-8 and F-10 are closed; F-6 is a waiver; F-4, F-7 and F-9 wait for the merge or the backlog (see "Re-verification" at the end).

First run (`d54051f7`), proposed **Not verified**, one blocking finding (F-1); kept as written then:
The product changes hold: on a clean checkout no test that passed on the old versions fails, and the live flaw check, the quality gate and pip-audit report no known flaw. But the data of two protected test files is not in git, so the commit under verification cannot check REQ-DEPS-007 and 014 to 021 by itself, and a merge would lose that data. The fix adds four files and changes no product code; after it, only F-1 has to be checked again.

Approved by: Mal'Dun Finsterschreck, 2026-12-24

## Automated checks (local runs; MIA has no CI, so there is no CI stage log)
| Check | Result |
|---|---|
| Whole set on a clean detached checkout of `d54051f7` (`compare/side.sh`, `localhost/mia:latest` = the image above for the run, restored to `9206eeb93719`) | 4855 results: 4776 pass, 74 skip, 3 expected failures, 1 error, 1 failure. The error is F-1 (TC-DEPS-004); the failure is TC-RCX-013 (branch diff, red before too). `test_deps_flaw_check.py` did not import (F-1), so its 20 results are absent |
| Compared with the before side (`compare/before/results.tsv`) | 0 tests that passed before fail or are skipped after. Only difference of kind: TC-DEPS-004 from red to error (F-1). `test_kokoro_quality` `audit` is green now |
| JavaScript | `tests/js` 404/404; acceptance 133 pass, 33 skipped (as before) |
| `tools/contract_postgres.sh` | exit 0, 12 tests |
| Goal's checks with the four untracked data files copied in | `test_deps_files.py` 10/10, `test_deps_flaw_check.py` 10/10, `test_deps_image.py` 2/2; `test_delivery_on_stack.py` 5/5 (also without the files) |
| `tools/quality_gate.sh` | clean, every line `ok`, `audit` with 0 exceptions |
| `tools/flaw_check.py`, live `api.osv.dev` (TC-DEPS-011) | 70 parts, 0 with a flaw, 0 not checked, 3 kinds named as never checked, exit 0 |
| pip-audit over the whole `requirements.lock` (second source) | no known vulnerability; `pip check` clean in venv and image |
| The same tool on a tree with the old versions (live) | finds all 6 listed flaws with their fixed versions, 25 for DOMPurify 3.1.6, 2 for socket.io-parser 4.2.4, 6 for pip 25.0.1 |
| Protected material vs baseline | 3 test files changed, each in an installed amendment and equal to its copy byte for byte (A-381, A-383, A-384); no skip or xfail added; `eval/`, `benchmarks/`, `contracts/`, `stages.yaml`, `ruff.toml` unchanged. A-380's data files: F-1 |
| Escalated checks recomputed (P11) | A-384: `norm("socket.io-parser")` is `socket-io-parser`, the old key could match no report. A-383: the new check is not weaker (lock installed, every package of `requirements-db.txt` in it; versions by TC-DEPS-003). A-381: pointer to the new pins only |
| `trace_check.py`, `goal_check.py` | the same output as at the baseline (620 and 508 errors, all older than this goal; `goal_check --parent-ref goal/v4.kokoro` adds nothing) |
| Model | `check_sysml.sh` 5 files, 0 errors; `check_sysml_model.py` OK; `decomp_check.py` no error; `quality_check.py` all nine characteristics. REQ-DEPS-001 to 026 are in `architecture.sysml` with `satisfy` links |
| Planted defects (TR-DEPS-006) | 28 on a separate clean checkout with the data files, plus 2 derived images (extra package, old pip wheel). All caught but one with a requirement behind it (F-3) and one without (F-9) |
| Lock | regenerated in a scratch folder by the RUNBOOK command: identical. 61 packages, the same names as the venv of 2026-12-24; only the five approved versions differ; agrees with `requirements-dev.txt` and `requirements-browser.txt` |
| Vendored files | npm packages downloaded again: the three package hashes equal `VENDOR.md`; each file equals the package's file minus the `sourceMappingURL` text; socket.io-parser inside 4.8.4 equals the published 4.2.7 (3 source files) |
| Secrets, static, licences | gitleaks over `plan-baseline-deps..HEAD` (22 commits): none. `bandit` on the tool: one B310 on `urlopen`, the address is limited to http and https. complexipy clean. No new package, licences of the five moved ones are BSD, MIT, Apache |
| Agent configuration, refactoring | `CLAUDE.md` one line (install from the lock), for a person to read; no refactoring commit |
| Deployable artifact | image builds from the commit with `--no-cache`, `--require-hashes` |
| Bad inputs to the tool | missing tree, binary lock, renamed columns, `file:` address: clear message, exit 2; unreachable or malformed address: 70 of 70 not checked, none clean |

## Verification matrix
| Requirement | Method | Evidence | Result |
|---|---|---|---|
| REQ-DEPS-001 to 003, 005, 006, 008 to 010 | test / inspection | TC-DEPS-001 to 003, 005; planted defects | met |
| REQ-DEPS-004 | test | TC-DEPS-002; hashes recomputed against npm | met |
| REQ-DEPS-007 | analysis | TC-DEPS-004, own comparison with the recorded list | met; the check needs F-1 |
| REQ-DEPS-011 | test | TC-DEPS-004 on `mia312` | met |
| REQ-DEPS-012, 013 | test | TC-DEPS-006 on the own image; file search: one pip 26.2.2 | met |
| REQ-DEPS-014 to 020 | test | TC-DEPS-007 to 009, `tests/test_flaw_check.py`, live runs | met; the protected checks need F-1; gap in what 015 names: F-2 |
| REQ-DEPS-021 | test | TC-DEPS-008; code read | met; one acceptance case has no check (F-3) |
| REQ-DEPS-022, 023 | inspection / test | TC-DEPS-010; search | met; the checks need F-1 |
| REQ-DEPS-024 | analysis | TC-DEPS-011: flaw check, gate, list below | met; list of the day to be confirmed (F-5) |
| REQ-DEPS-025 | test | TC-DEPS-012, run again by the verifier | met |
| REQ-DEPS-026 | inspection | implementation log | met for test results (none left); one VAL note without the owner's word (F-10) |

The open GitHub reports (`vulnerabilities.md`, 2026-12-23), line by line:

| Report | Patched in | In the lock | Line |
|---|---|---|---|
| lxml < 6.1.0 | 6.1.0 | 6.1.1 | fixed |
| Markdown < 3.8.1 | 3.8.1 | 3.11.4 | fixed |
| requests < 2.32.4 (`.netrc`) | 2.32.4 | 2.34.2 | fixed |
| requests < 2.33.0 (`extract_zipped_paths`) | 2.33.0 | 2.34.2 | fixed |
| flask < 3.1.3 (`Vary: Cookie`) | 3.1.3 | 3.1.3 | fixed |
| flask = 3.1.0 (fallback keys) | 3.1.1 | 3.1.3 | fixed |

## Test requirements (M41)
| Test requirement | Applies to | Met? |
|---|---|---|
| TR-DEPS-001 exact values | TC-DEPS-001 to 003, 005, 007, 010 | yes |
| TR-DEPS-002 stand-in | TC-DEPS-007 to 009 | yes on this machine (loopback, replies dated 2026-12-24); the recorded file is not in git (F-1) |
| TR-DEPS-003 image | TC-DEPS-006 | yes (label `dev+d54051f7`, run separately, not skipped) |
| TR-DEPS-004 venv | TC-DEPS-004 | yes (Python 3.12, path printed) |
| TR-DEPS-005 before and after | TC-DEPS-011, 012 | yes (same host, red tests by name, no flaky test seen) |
| TR-DEPS-006 checks can fail | TC-DEPS-001 to 006, 008 to 010 | yes but for the case of F-3 |

## Goal acceptance
| Item | Result |
|---|---|
| Requirements verified | 26 of 26 met on this machine; 9 of them by checks that do not run from the commit alone (F-1) |
| Frozen requirements | none in this goal |
| Protected checks | changed only by A-381, A-383, A-384 |
| Outside the goal's parts | nothing: dependency files, image, gate script, vendored files, the tool, documents |
| VAL-DEPS-001 (owner, image of `a46620a3`) | stands for `d54051f7`: package list, product `.py` files and vendored files of both images are identical |

## Specification vs. code (M42)
| Direction | Item | Destination |
|---|---|---|
| specified, not done | HR-007: a built-in part without a stated version "is checked at the lowest version the evidence allows and reported so"; the report has no such mark, and no low-level requirement carries it (F-6) | owner |
| specified, not done | top-level outcome of FR-142: what cannot be checked is named; native libraries and Godot are not (F-2) | owner |
| done, not specified | the Containerfile checks the hash of the pip wheel (harmless hardening, no check: F-9) | none needed |

## Quality evidence per characteristic (M32)
| Characteristic | Evidence or gap |
|---|---|
| Security | flaw check, pip-audit, gate, gitleaks, hashed lock; gap F-2 |
| Maintainability | lock regenerates; flaw check tests; gap F-3 |
| Functional suitability, compatibility, reliability | before and after comparison, image tests |
| Interaction capability | owner's look (VAL-DEPS-001); bad inputs to the tool |
| Flexibility | RUNBOOK command for the lock, `VENDOR.md` update steps |
| Performance efficiency, safety | not now: no bound and no hazard in this goal |

## Open deferrals
TD-80 is open until the merge (A-382: close it, count 6). Its interim criterion (pinned versions, no unapproved dependency) holds.

## Review findings
| # | Finding and evidence | Severity | Proposed handling |
|---|---|---|---|
| F-1 | **Protected test data not in git.** `.gitignore` line 2 (`data/`) hides `tests/acceptance/deps/data/osv_replies.json`, `venv_2026-12-24.txt` and their copies under `specs/mia/amendments/A-380/`. A fresh checkout: TC-DEPS-004 errors, TC-DEPS-007 to 010 do not import. The files exist only in this worktree, and the baseline tag cannot show they are unchanged (mtime 13:54, tag 13:59; both copies identical). sha256: `be253299...fe940` (replies), `9dccfabe...7e4d` (venv list) | Blocker | The owner adds the four files (`git add -f`, protected material) and, so that it cannot happen again, the line `!tests/acceptance/**/data/` to `.gitignore` |
| F-2 | **Delivered parts neither checked nor named.** (a) Godot's engine (4.6, `index.wasm` and `index.js` of the character zip), served in the web page under `/character/`. (b) Native libraries inside wheels, seen in the image: OpenSSL, libpq, libldap, krb5, libpcre (psycopg-binary), libxml2 2.14.6, libxslt 1.1.43 (lxml), espeak-ng 1.52.0, libsndfile 1.2.2, OpenBLAS. REQ-DEPS-015 names three kinds only. No statement that any of them has a flaw: nobody looked | Medium | Plan amendment: name them in the not-checked list (small change), or a waiver |
| F-3 | REQ-DEPS-021, "a flaw together with an unanswered part gives 1", has no check: swapping the two conditions in `exit_status` passes TC-DEPS-008 and `tests/test_flaw_check.py`. The code is right | Medium | Phase 3: one test in `tests/test_flaw_check.py` (not protected) |
| F-4 | `specs/mia/amendments/A-328/requirements-core.txt` still pins Flask 3.1.0, lxml 5.3.0, requests 2.32.3. GitHub may read it as a manifest and keep reports open after the push (not checked: no access to GitHub here). No test reads it any more (TC-KOK-015 reads A-381's) | Low | Rename it, or dismiss those reports as never installed |
| F-5 | TC-DEPS-011 asks for the owner's list of the day Verify starts; the list used is of 2026-12-23 | Low | owner confirms |
| F-6 | HR-007 "reported so" not done (see above). Today one case: component-emitter, 3.1.1 named as the lower of two equal versions | Low | waiver, or amend HR-007 |
| F-7 | Records: A-381, A-383, A-384 still say `Status: proposed` although installed; A-384's signature is only in the uncommitted working tree; `requirements.md` and `test-spec.md` headers and TR-DEPS-001 to 006 say `Draft` while their gates were passed | Low | owner signs and commits before the merge |
| F-8 | `tools/run_merge_gate.sh` installs only when `.venv-gate` is missing. `/home/maldun/prog/Python/MIA/.venv-gate` holds Flask 3.1.0, lxml 5.3.0, requests 2.32.3, so the gate there would test the old versions after the merge (older behaviour of the script, but it defeats HR-002 now) | Medium | At the merge delete `.venv-gate`; better: the script installs the lock at every run (small change, Phase 3) |
| F-9 | Smaller: the summary says "0 not checked" above or below three `not checked` lines; deleting only one of several built-in rows of a file drops that part silently (the parser's row is guarded by TC-DEPS-002, the engine.io rows are not); the pip hash check of the Containerfile has no test; `python -m venv` in the image now fails (follows from REQ-DEPS-013, no product code uses it); requests to OSV carry `User-Agent: Python-urllib/3.12` | Info | backlog |
| F-10 | VAL-DEPS-001: the PubMed "Network is unreachable" was "taken as passing"; the log does not say by whom (REQ-DEPS-026 wants the owner's decision per difference) | Low | owner confirms |

Also for Phase 5: `goal/v4.kokoro` is 5 commits ahead (corrected; the first version said 7) (protected tests of KOKORO.REPO drafts). `git merge-tree` shows no conflict; run the checks again after the merge.

## Not checked
- Semgrep and `release_check.py` were not run; no full gitleaks history before the baseline.
- No look at the chat page or listening by the verifier (the owner's VAL-DEPS-001 counts); no real model run.
- GitHub's live list of open reports.
- CVEs of the libraries of F-2.

## Accepted deviations
| Deviation | Reason | Accepted by |
|---|---|---|
| HR-007: a part checked at its lowest possible version is not marked in the report (F-6) | the one case, component-emitter, is stated in `VENDOR.md` | owner, 2026-12-24 (recorded in `implementation-log.md`) |
| REQ-DEPS-015 names three kinds as not checked, the tool names five (F-2 remedy); the requirement is not amended | the tool says more than asked | owner, 2026-12-24: "yes, accept the two extra unchecked kinds" (recorded by the main session after the re-verification) |

## Notes for Phase 7 (validation)
- The image now holds older indirect packages than before (for example onnxruntime, phonemizer): listen to the voice in daily use.
- The flaw check runs only when asked: decide who asks, and how often.

## Re-verification (2026-12-24, `0350ea3e`)
Same verifier (Claude Sonnet 5.6), same limits. Commits after the report `f2f606d8`: `bd200b16` (F-2, the A-384 signature), `8e961244` (F-1, the data files), `0350ea3e` (F-3, F-8, F-6 in the log). The sections above record the first run at `d54051f7`.

| Check | Result |
|---|---|
| F-1: checks from the commit alone | a new detached checkout with no ignored or copied file: the four data files are there, their sha256 equal those of the first run and the A-380 copies; `test_deps_files.py` 10/10, `test_deps_flaw_check.py` 10/10 |
| Image of the new commit (`localhost/mia:deps-verify2`, `dev+0350ea3e`, layer cache, removed afterwards) | `test_deps_image.py` 2/2; product `.py` files, vendored files and `pip list` identical to the image of VAL-DEPS-001 (`a46620a3`) |
| Whole set again (TC-DEPS-012, `compare/side.sh`) | 4868 results: 4790 pass, 74 skip, 3 expected failures, 1 failure (TC-RCX-013, red before too). 0 tests that passed before fail or are skipped; no new red. Names only on one side are new unit tests and the sub-cases that are listed one by one only when red |
| JavaScript, PostgreSQL | 404/404; 133 pass, 33 skipped; contract exit 0 |
| Protected material since `f2f606d8` | only the two data files added |
| Planted defects (6) | exit-status order swapped, Godot line or `libxslt` removed, gate install only for a new venv, install removed, install without hashes: all caught |
| F-8 with real pip | a scratch venv with the old five versions: the script's install line brings them to the lock, `pip check` clean, a second run changes nothing |
| Live flaw check, quality gate, pip-audit of the lock | 70 parts, 0 with a flaw, five kinds named as not checked, exit 0; gate clean; no known vulnerability |
| gitleaks `f2f606d8..HEAD`, `trace_check.py`, `goal_check.py` | no leak; 620 and 508 errors as at the baseline |

| Finding | New state |
|---|---|
| F-1 | **closed**. Residual (Info): the new `.gitignore` line covers `tests/acceptance/` only; a data folder in a future amendment draft under `specs/mia/amendments/` is still ignored (`git check-ignore`). Proposed: `!specs/mia/amendments/**/data/` |
| F-2 | **closed** by naming: Godot and the native libraries are in every report's not-checked list. They are still not checked. REQ-DEPS-015's text and TC-DEPS-007 still ask for three kinds; a unit test covers the two new ones |
| F-3 | **closed**: `tests/test_flaw_check.py`, shown to fail with the conditions swapped |
| F-4 | open, left for the merge |
| F-5 | **closed**: owner, 2026-12-24: "GitHub still lists those 6" (relayed by the main session) |
| F-6 | **waiver** by the owner |
| F-7 | open for the merge: A-384's signature is committed now; A-381, A-383, A-384 still say `Status: proposed`; the `Draft` headers and items are unchanged |
| F-8 | **closed**: the script installs from the lock at every run; `tests/test_run_merge_gate.py`. The old `.venv-gate` is upgraded at its next run. Info: that venv keeps its own pip (here 26.1.2, not in the lock, never delivered) |
| F-9 | open, backlog. The summary "0 not checked" now stands beside five `not checked` lines |
| F-10 | **closed**: owner's decision, 2026-12-24: "yes, accept the PubMed error as passing" (REQ-DEPS-026). The re-check behind it (5 of 5 on new and old image, not reproduced) was run by the main session, not by the verifier |

Verification matrix, changed rows: REQ-DEPS-007, 014 to 023 now checked from the commit alone; REQ-DEPS-021's missing case covered; REQ-DEPS-024 confirmed against the day's list; REQ-DEPS-026 met. 26 of 26 met.
