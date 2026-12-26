# Verification report: G-V4.KOKORO (MIA-kokoro, the agent core as a part of its own)

Sign with: M-x requirement-sign

**Status:** Draft (date 2026-12-25)
**Goal:** G-V4.KOKORO (parent of SEAMS, FOLDER, REPO), supervised
**Branch:** goal/v4.kokoro @ `737f0c51`   **Target:** goal/v4 @ `6f70e86d`   **Plan baseline:** `plan-baseline-kokoro`
**Core:** MIA-Kokoro `f818738d` (pinned), `main` `aa38613` (adds one test file)
**Date:** 2026-12-25   **Reviewers:** – (human), Claude Sonnet 5.6 (AI verifier; fresh session, saw no implementation chat)
**Reference host:** the owner's host. Fresh clone of the worktree (folder `mia`, local `goal/v4` branch) and of MIA-Kokoro from GitHub; new Python 3.12 venv from `requirements.lock` with `--require-hashes`, plus psycopg and `requirements-dev.txt`.

## Verdict
**[ ] Verified   [X] Verified with accepted deviations   [ ] Not verified**

Proposed by Claude Sonnet 5.6, 2026-12-25: **Verified with accepted deviations**. OC-1 to OC-5 hold on the checks named for them. To accept or route: one protected check is blind to what it is meant to compare (F-1), the planted-defect lists of four test requirements do not exist (F-2), a second agent cannot use the context builder from the package alone (F-3), MIA's functions sit in a process-wide table of the core (F-4), and the items under "Open for the owner".

Approved by: Mal'Dun Finsterschreck, 2026-12-25

## Automated checks (local runs; MIA has no CI, so there is no stage log; `run_stages.py` and `merge_gate.py` were not run)
| Check | Result |
|---|---|
| Root suite, clean clone | 2796 run, OK, 4 skipped, 2 expected failures |
| Acceptance, 138 files one by one | 1 red: `test_reviewctx_routes` TC-RCX-013 (the branch changes program files; red before this goal) |
| Contract suites IF-406 to IF-410 | mock and real sides pass, none skipped (TR-KOKORO-003) |
| IF-411 on a throwaway postgres:16 | 3/3 (run by hand, see F-6) |
| TC-IF-409-03, 20 runs (TR-KOKORO-006) | 20/20 |
| JavaScript | 404/404 |
| PostgreSQL | `contract_postgres.sh` 12 OK; `test_storage_postgres.py` 45 OK |
| MIA-Kokoro fresh clone | 47 test files, 340 tests pass; TC-KOK-015 2/2; quality gate clean on all 12 lines, `audit` included |
| Quality gate can fail (TR-KOKORO-013) | a planted finding for each tool: all 12 lines report FINDINGS |
| Container | builds from the clean clone, reports core commit `f818738d`; image removed. Browser tests used the present `localhost/mia:latest` (program unchanged since its commit `5fa73a49`) |
| Protected material since the baseline | every commit that touches it is an amendment (A-352 to A-384, DEPS included) or an owner's commit for one; REPO's Verify compared A-373 to A-376 byte for byte. `eval/`, `skills/`, `library/` unchanged, so no eval criterion, holdout, red-team, budget or pin check applies |
| Version record | `check_core_version.py` ok |
| Model, decomposition | `check_sysml.sh` 5 files 0 errors; `check_sysml_model.py` OK; `decomp_check.py` 543 errors, as on goal/v4 |
| `trace_check.py`, `goal_check.py`, `agent_check.py` | agent check: 35 errors on both trees. Trace 620 (goal/v4: 587), goals 508 (404): see F-8 |
| Secrets, dependencies, licences | gitleaks over `plan-baseline-kokoro..HEAD` (182 commits): 8 hits, all the requirement lines of `REQ-API-103` in amendment drafts. `pip-audit` clean (`mia-kokoro` is not on PyPI). `check_licence_headers.py` ok |
| bandit on changed program files | B113 (`web_app.py`), B201 (`web_app.py`), B310 (`tools/flaw_check.py`, G-V4.DEPS); the first two as REPO reported, on unchanged lines |
| Agent configuration | `CLAUDE.md` (+1 -1) and `stages.yaml` changed: a person reads these |

`audit` was the open deviation of FOLDER's gate. The dependency goal has run since: REQ-KOK-046 is now met without it.

## Outcomes
| Outcome | Measure | Evidence of this Verify | Result |
|---|---|---|---|
| OC-1 MIA behaves the same | HR-015 | TC-KOK-010, 011, 017 (37 scenarios, references recorded 2026-12-20, before T-00); root, acceptance, JavaScript suites; own read of stored records (F-1) | met |
| OC-2 another agent on the core | HR-016 | TC-KOK-018; fresh-developer run below | met, with F-3 |
| OC-3 quality standard | HR-017 | gate and TC-KOK-015 in MIA-Kokoro | met (exceptions of A-368 and A-370; F-7) |
| OC-4 core independent of MIA | HR-018 | TC-KOK-006, 008, 009; scan shown to fail on four planted imports | met, with F-4 |
| OC-5 the named version | HR-019 | TC-KOK-016; image and venv report `f818738d` | met |
| STAB-006 rebuilt core | HR-020 | REPO's rebuild run of `graph_order.py` (round 2 passed); not repeated | reused; decided in Validate |

### HR-016, stage 2 run with a fresh developer agent
A fresh agent got the README of MIA-Kokoro and a venv with the pinned core, with a scripted model, and was told to read no source. It wrote `second_agent.py`: own table, workflow, graph change with a refusal, context build, confirm and read, evaluation; all 5 steps pass. I then ran it on a store that already held a MIA record: all steps pass, MIA's files unchanged, her record reads as written. It asked no question.
Limits: step 4 worked only by guessing the builder's result shape from `KeyError` texts (F-3); the agent's session held this project's instructions, which it says gave it nothing about the interface. This is not TC-KOK-014, which asks for a person.

## Verification matrix (SEAMS is verified here for the first time; FOLDER and REPO results confirmed by the re-run)
| Requirements | Evidence | Result |
|---|---|---|
| REQ-KOK-001 to 004, 006, 007 (set-up, registration) | TC-IF-406-01 to 04, TC-IF-407-01, 02 | met; 003 see F-4 |
| REQ-KOK-005 (fixed) | TC-KOK-001 | met during set-up; import of MIA changes a core table (F-4) |
| REQ-KOK-008, 010 to 015 (two agents, one store) | TC-IF-407-03, 04, TC-IF-411-01 to 03, TC-KOK-002 | met |
| REQ-KOK-009 | TC-KOK-002 | met |
| REQ-KOK-016 to 019 (context graphs) | TC-IF-408-01 to 04 | met |
| REQ-KOK-020 to 025 (model access) | TC-IF-409-01 to 04 | met |
| REQ-KOK-026 to 030 (graph web part) | TC-IF-410-01 to 03, TC-KOK-003; reading `web/access.py` and both guards | met |
| REQ-KOK-031 to 033 (one edit implementation, restore) | TC-KOK-004, 005 | met |
| REQ-KOK-034 to 036, 038, 039 | TC-KOK-007, 006, 008, 009 | met |
| REQ-KOK-037 | TC-KOK-008 | met; check is coarse (F-9) |
| REQ-KOK-040 | TC-KOK-010 plus own comparison | met; check too weak (F-1) |
| REQ-KOK-041, 044 | TC-KOK-011 | met |
| REQ-KOK-042, 045 | TC-KOK-012 | met |
| REQ-KOK-043, 049 | TC-KOK-013 | met |
| REQ-KOK-046, 047 | TC-KOK-015 | met |
| REQ-KOK-048 | TC-KOK-014 (a person) | **open** |
| REQ-KOK-050, 051 | TC-KOK-016 | met |

## Test requirements
| Test requirement | Met? |
|---|---|
| TR-KOKORO-001, 003, 006, 007 | yes |
| TR-KOKORO-002 (mocks name what they do not do) | yes, by reading the headers |
| TR-KOKORO-004 (IF-411; a skip counts as failure at stage 3) | run here; no stage step runs it (F-6) |
| TR-KOKORO-005, 012, 014 (planted defects, list kept with the checks) | **no list in the repository** (F-2); results of my own plants below |
| TR-KOKORO-008 (corpus, recorded before the separation), 009, 010 | yes (header: 2026-12-20, `23ba4011`); 009 asks record by record, see F-1. The living store's copy holds only 6 records |
| TR-KOKORO-011 (hello agent as witness) | yes |
| TR-KOKORO-013 (gate can fail) | yes, shown here |
| TR-KOKORO-015 (red for the right reason at the baseline) | plan's record accepted, not re-run |
| TR-KOKORO-016 (rebuild per moved module) | one module only (REPO F-6) |

### Planted defects (in the throwaway clone and venv only)
Caught: two builds share state; clashing table accepted; proposed item read; background served first; non-owner writes; second writer of one version (on `storage_postgres.py`, TC-IF-411-02); module variable changed; core record kept per agent; web part imports accounts; web import in restore; four kinds of forbidden import; a "MIA" string in a core module; trusted-code switch ignored; unrecorded version; replay differs; wrong example output.
Not caught: a stored document replaced on read, by TC-KOK-010 (F-1); `NEUTRAL_DEFAULT_USER = "MIA"`, by TC-KOK-008 (F-9).

## Findings
| # | Finding | Severity | Proposed destination |
|---|---|---|---|
| F-1 | **TC-KOK-010 does not compare record contents.** `kokoro_corpus.store_reading` hashes `Storage.history()`, which gives version, author and time, no document. With `get()` returning a replaced document the check stays green. REQ-KOK-040 (frozen, FR-118) itself holds: I read every version of the golden store (53 records, 73 versions) and of the living copy (6 records) through the core and compared document, author, time and version with the stored files: 0 differences | medium | Plan: amendment of the protected helper and check, references re-recorded on the pre-separation commit |
| F-2 | TR-KOKORO-005, 012, 014 (and the plants of 013) require a defect list kept with the checks and run with `tools/plant_defects.py` in Verify. No such list exists for KOKORO, and neither subgoal report mentions a run | medium | Implement: add the lists (mine can be the start), or accept |
| F-3 | **The package ships no skills or library.** A second agent cannot run the context builder or the generic extraction and verification pipelines unless it has MIA's `skills/` and `library/`. The README says so but does not describe what an own `context.build` must return (`document.name`, `proposals` with `kind`, `name`, `passages`, `passage_match`); the only feedback is a bare `KeyError`. `skills-library-owners.md` proposed these files as the core's (the rows other than plan and research stayed draft). Smaller gaps found by the fresh agent: accepted verdict words, evaluation record fields, how wires map to function parameters | medium | Owner: ship default files with the core, or document the shape, or accept until the ctxgraph goal |
| F-4 | Importing `mia_registrations` adds MIA's `apply_rules` and `converse` to the core's process-wide table `common_operations.FUNCTIONS`, which the text of shipped code nodes calls through `ops.call`. HR-003 says the core holds no agent's parts in a module-level variable; a second agent in MIA's process shares the table. D-1027 left this bridge to a later subgoal; neither FOLDER nor REPO removed it. Shown: the table gains the two names; not shown: a second agent calling them | medium | Plan: task or recorded deferral (TD) |
| F-5 | Stack tests of the root suite point their containers at the host's Ollama by default, so a test run can call a real model (see "Deviations of this verification") | low | backlog: default to the stand-in |
| F-6 | No stage step runs TC-IF-411: `contract-postgres` runs only the IF-102 suite, and IF-411 skips without `MIA_TEST_DATABASE_URL` | low | Plan: amendment of the stage step or the script |
| F-7 | HR-012 and HR-017 still read "no exception" and "0 suppressions"; A-368 and A-370 relaxed OC-3 and REQ-KOK-046 only. A lower level is now looser than its parent | low | Plan: amendment |
| F-8 | Bookkeeping: `requirements.md`, the HLS header and N-7's requirements file read `Draft`; no requirement carries `Frozen:` although `goal.md` lists frozen items (GL5), so a change could not be detected by `goal_check.py --parent-ref`; the exit criterion says VAL items are named in the HLS, none are. The new `trace_check` and `goal_check` lines are mostly tools not reading a top-level and high-level spec that live in a goal folder; FOLDER's `Supervision` field also raises GL1 | low | owner, before Commit |
| F-9 | TC-KOK-008 allows a listed word by (file, text), so a second default `"MIA"` in `constants.py` passes | low | Plan: note with F-1 |

Known from the subgoal reports and unchanged: FOLDER F11, F16 to F18; REPO F-5 (node and edge ids observable, in no requirement), F-7 (several core modules have little direct test in MIA-Kokoro).

## Deviations of this verification
- **One real model call, probably caused by my run.** The Ollama log shows one `POST /api/chat` from the container network at 21:34 CET, during my root suite. The stack tests use the host's Ollama by default (F-5); the source is not proven. No eval suite ran and no result here depends on a model's answer.
- psycopg was installed unpinned in the clean venv (it is not in the lock).
- The planted defects were my own, not a list approved in Plan.

## Not run
| Check | Why |
|---|---|
| Stage 4, the five `conv-*` runs | real model runs were excluded; skipped for REPO by the owner (REPO F-1), to decide again here |
| TC-KOK-014 | needs a person |
| TC-KOK-019 rebuild again, and for other modules | module choice is the owner's |
| semgrep | not installed |
| Licence bill of materials (`release_check.py`), mutation testing, duplication | not run; no duplication check by D-1025 |
| `node_boundary_check.py` | N-7 names no `code:` |
| Transcript review, current-state deployment | no model step or prompt changed; the deployment was not used as evidence |

## Open for the owner (recommendation; nothing here is decided)
| Choice | Recommendation |
|---|---|
| Verdict | verified with accepted deviations |
| Stage 4 `conv-*` for the parent | accept as not run: TC-KOK-017 shows the same model requests on a scripted model; run it if G-V4.DEPS's library changes have not had a real run elsewhere |
| F-1 | amend before the merge into `goal/v4`: it guards a frozen requirement, and the fix is small |
| F-2, F-6, F-7 | one amendment batch after the merge |
| F-3 | decide now whether the core ships the builder's default files; otherwise record it as a known limit of OC-2 |
| F-4 | accept with a TD record |
| REQ-KOK-048 (TC-KOK-014) | keep open, carry into Validate |
| TC-KOK-019 for further modules (TR-KOKORO-016 against HR-020) | amend TR-KOKORO-016 to "one module of the owner's choice" |

## Goal acceptance
| Item | Result |
|---|---|
| Requirements in scope | 50 of 51 verified; REQ-KOK-048 open |
| Frozen requirements | REQ-KOK-046 changed by A-368 and A-370 (approved); FR-113, FR-118 and STAB-005 hold on the checks |
| Exit criterion | OC-1 to OC-5 met as above; its "VAL items" do not exist (F-8) |

## Notes for Phase 7
- A developer from outside should try the context builder from the description (F-3, TC-KOK-014).
- Whether MIA feels the same with the real models can only be seen in use (OC-1).

Logs and the planted-defect files of this run: `/tmp/kokoro-verify.ARZjJK/` (`logs/`, `scripts/`, `hr016/second_agent.py`); on tmpfs, gone after a reboot.
