# Verification report: G-V4.TINY (`/tiny!`, a third model profile)

**Goal:** G-V4.TINY (subgoal of G-V4), **unsupervised**, accepted by Stefan Reiterer (owner) at the merge into `goal/v4` (D-810 (1))
**Branch:** `goal/v4.tiny` @ d22aa62b   **Plan baseline:** `plan-baseline-tiny` = dfe44005 (the approved red tests, D-813 (4))
**Date:** 2026-11-29   **Reviewer:** an independent AI reviewer (Opus 5.5, fresh context, never saw the implementation chat). No person has read this report yet.

## Verdict
**Proposal: verified.** All 11 requirements (REQ-RUN-050 to 060) have a green check. The protected material differs from the baseline only by A-281, which a named person approved. The REQ-RUN-058 inspection passes. The regression set has no new red against dfe44005. The exit criterion is met, except for the owner's signature below. The five notes (N-1 to N-5) are low. None blocks. The owner can accept them or send them to Plan.

- [X] Verified by the owner (verdict and acceptance of the unsupervised goal). Date: 2026-11-29 (approved by the owner, executed by agent at their request)

## Automated checks (all run by me, Python 3.12 venv `mia312`, node)
| Check | Result |
|---|---|
| A-281 committed | 742d564c "plan: amend A-281, TC-RUN-060 passes the input sentences", approver named (D-813 (1), `review-log.md`). The installed `tests/acceptance/test_tiny_profile.py` is byte-identical to `specs/mia/amendments/A-281/tests/acceptance/test_tiny_profile.py` |
| Plan baseline | `plan-baseline-tiny` resolves to dfe44005311884ddd7d5d23ee555df61cc8c72bc (moved by the owner, F-3) |
| Protected material since the baseline (`git diff plan-baseline-tiny` on `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `benchmarks`, `contracts`, `eval/suites`, `eval/baselines`, `eval-spec.md`, `threat-model.md`, `stages.yaml`, `goals/G-V4.TINY/test-requirements.md`) | 1 file, +1 −1: `test_tiny_profile.py` line 281 adds `"sentences": 2`, which is exactly A-281 |
| Skips | No `skip` or `xfail` in `test_tiny_profile.py`. 11 tests, as many as the scenarios ask for (TC-RUN-053 and TC-RUN-057 have two parts each) |
| Agent material | `git diff plan-baseline-tiny -- skills library eval .claude deploy/preflight_agent.py` is empty. No prompt, schema, pipeline or pin changed, so no version bump was due |
| `test_tiny_profile.py` (TC-RUN-052 to 060) | **11/11 OK** (0.8 s) |
| Unit tests of the tasks | `test_tiny_profile_edges.py` 4 OK, `test_tiny_memory_mode.py` 4 OK, `test_install_lama.py` 2 OK, `test_preflight.py` 8 OK, `test_memory_dev_run.py` 4 OK, `test_chat_backend.py` 43 OK |
| JS tests | `node --test "tests/js/*.test.mjs"`: 233 pass, 0 fail |
| Regression set (`tools/regress.sh --base dfe44005`, out `/home/maldun/.claude-work/jobs/bfcf6192/tmp/regress/`, 18:59 to 19:17) | Unit suite: **Ran 2690 in 560 s, OK** (skipped=4, expected failures=2). The implementer's shutdown and preflight reds are gone. Acceptance (60 scripts): red only `test_decide_guard.py` and `test_judge_calibration.py` (known, outside TINY, G-V3.REPORT F-3). Against dfe44005: `test_tiny_profile.py` turned from `FAILED (failures=10, errors=1)` to OK. Four more scripts are red only in the base export (`test_graph_loader`, `test_rules_rule_set`, `test_run_graph_order`, `test_stored_graph_run`). The cause is that the export is not a git checkout ("the oracle's commit f3e6243c is not an ancestor", TR-RUN-002), not code. Nothing got worse |
| Traceability `trace_check.py` | 596 ERROR lines, the same set line for line as at dfe44005. The only TINY lines are REQ-RUN-050 to 060 "test marker points to unknown requirement": the requirements sit in `goals/G-V4.TINY/requirements.md` and move into N-2.4.1 at the merge (N-3) |
| Goal check `goal_check.py --parent-ref goal/v4` | 168 errors, none about G-V4.TINY. `--parent-ref` adds none, so no frozen requirement changed. TINY changes no frozen requirement and no spec file of another goal |
| SysML | No `.sysml` file changed. The generated block follows at the merge (plan, "Commit") |
| Static and security tools | None configured (CLAUDE.md). Checked by hand: the only process call touched is `install_lama.start_ollama` (list arguments, model names from the configuration, as before). There is no new file access and no untrusted input in the diff |

## Verification matrix
| Requirement | Check | Method | Result |
|---|---|---|---|
| REQ-RUN-050 tiny profile from its own keys | TC-RUN-052 | test | pass |
| REQ-RUN-051 switch to tiny, unload before | TC-RUN-053 (to tiny) | test | pass |
| REQ-RUN-052 back with `/light!`, `/full!` | TC-RUN-053 (back) | test | pass |
| REQ-RUN-053 no tiny model configured | TC-RUN-054 | test | pass |
| REQ-RUN-054 listed with confirmation | TC-RUN-055 | test | pass |
| REQ-RUN-055 header names tiny | TC-RUN-056 | test | pass |
| REQ-RUN-056 pulled at start | TC-RUN-057 (pull part, compose path `ollama_remote.prepare`); managed path `install_lama.start_ollama` by `test_install_lama.py` (D-813 (3)) | test | pass |
| REQ-RUN-057 run record names tiny | TC-RUN-057 (record part) | test | pass (see N-1) |
| REQ-RUN-058 chat-following tasks on tiny | TC-RUN-058, plus the inspection below | test, inspection | pass |
| REQ-RUN-059 memory_write follows tiny mode | TC-RUN-059; `test_tiny_memory_mode.py` | test | pass |
| REQ-RUN-060 skills keep their pins | TC-RUN-060 (after A-281); `test_tiny_memory_mode.py` (no leak, also after an error) | test | pass |
| – (INFO-MEM-TINY) | informative run, T-03 | informative | recorded (implementation log, FB-11). It decides nothing (D-810 (3), (5)) |
| SMOKE-RUN-002 | owner's host | smoke | **verified in Phase 6** (TR-TINY-004) |

### Inspection of REQ-RUN-058
- Spoken expression lines: `web_app.expression_llm` (`web_app.py:203-207`) calls `comm.client.chat(model=cfg.get(expression_model) or comm.version, options={**comm.llm_options, temperature})`. The preset API takes its name from the same expression (`web_app.py:211`). Without `expression_model` the line follows the current profile, with its options. **Pass.**
- Time update: `/time!` leads to `time_update()` (`web_app.py:392`), then `Communicator.time_update` and `exchange` (`communicator.py:486`), then `self.chat`, which sends `model=self.version, options=self.llm_options` (`communicator.py:217-224`). `set_profile` sets both (`communicator.py:195`). **Pass.**
- Chat turns: the same `Communicator.chat`, also covered by TC-RUN-058.

### Close look at the memory_write redirect (REQ-RUN-059, 060)
- `_profile_instead` (`web_app.py:609-611`) is read only in the profile lookup of `pipeline_model`, and only for steps that name a profile other than `current`. The variable is set only in `run_memory_skill` (`web_app.py:738-745`), and only while `comm.profile == "tiny"`. A `finally` resets it. memory_write has one caller, `memory_hooks` (`web_app.py:752`). No other code sets the variable, so no other skill can reach the tiny profile through it.
- Worker threads: both fan-out sites copy the context per worker (`pipeline.py:570-572`, `control_flow.py:105-107`). The lookup runs in `OllamaModel.resolve` in the caller's thread, before `TurnClient` queues the call (`pipeline_model.py:118-131`).
- The pipeline `memory.write` is a single model step with no nested skill. So inside the memory run, too, nothing else takes the tiny profile.

## Test requirements
| TR | Applies to | How verified | Met |
|---|---|---|---|
| TR-TINY-001 fake model server | TC-RUN-052 to 060 | inspection: `RecordingClient` records `generate`, `chat`, `list` and `pull` with the client's keyword arguments, and uses the names big:26b, small:12b and tiny:3b. `pipeline_model.client` is replaced by it, so no check reaches a server (the suite ran with no model loaded) | yes |
| TR-TINY-002 isolated checkout | TC-RUN-053 to 060 | `checkout_copy.use()` at import; `setUp` and `tearDown` save and restore client, profiles, version, options, profile and the model client; TC-RUN-057 restores `cfg`, `model_digests` and the cache; `test_checkout_untouched.py` green in the unit suite; `git status` clean after the runs | yes |
| TR-TINY-003 exact values | TC-RUN-052 to 060 | `assertEqual` on names, notes, options and unload lists, as the scenarios say | yes |
| TR-TINY-004 smoke on the owner's host | SMOKE-RUN-002 | Phase 6 | not yet (Deploy) |
| TR-TINY-005 informative memory run | INFO-MEM-TINY | implementation log: dev only, 3 repeats, temperature 0.2, no seed, pins and digests named. `tools/memory_dev_run.py` filters lines by split before parsing (line 42-48), and holdout needs `--verifier`. 21 cases per pin in `FB-11-runs/` | yes |

## Agent checks (agent-app-verify)
- A, A2: no protected eval material changed, and no skill or pipeline changed, so no version bump was due. No eval criterion is decided in this goal (D-810 (3)), so no holdout run and no `eval_decide.py`. I did not run the holdout.
- B, C, E: not applicable (no model run needed for the matrix, TR-TINY-001). The pins of MP-tiny are checked against `deploy/setup_cfg.compose.json` by `test_preflight.py`.
- D: no new tool, permission or trust boundary. memory_write keeps its single model step and its code-side checks (`memory_records.py`). Only the model behind the step changes in tiny mode.
- F, transcripts: the informative MP-tiny run shows invented facts and third-party preferences (FB-11). This is for the owner in Validate, not a defect of this goal.
- F2: prompts unchanged. Behaviour only in the code: N-2.
- F3, acceptance check of the unsupervised goal:

| Item | Result |
|---|---|
| Protected checks identical to the baseline except approved amendments | yes (A-281 only, approved D-813 (1)) |
| Every in-scope requirement's check green | yes (11/11) |
| No frozen requirement changed against `goal/v4` | yes (`goal_check.py --parent-ref goal/v4`) |
| Nothing outside the goal's parts touched | yes. Code: `communicator.py`, `constants.py`, `web_app.py`, `chat_service.py`, `ollama_remote.py`, `install_lama.py` (T-04, D-813), `tools/memory_dev_run.py` (T-03), configs, `README.md`, `ui/REQUIREMENTS_CHAT.md`, tests of the tasks. All are named in `plan.md` |
| Every stop logged instead of worked around | yes: F-1 and F-2 (outside the task files) were stopped and decided by D-813; F-4 (protected test) went through A-281 |
| Exit criterion | TC-RUN-052 to 060 green: yes. Informative table recorded: yes. Report signed by the owner: open (box above) |

## Notes (all low; decided by the owner in D-814)
| Note | Decision (D-814) | Who acts, when |
|---|---|---|
| N-1 | later goal, FB-12 (`specs/mia/feedback/FB-12.md`); accepted deviation for this merge | a later goal |
| N-2 | REQ-RUN-050 gets one sentence and acceptance line ('tiny' is a valid `default_profile`); its check is `test_tiny_can_be_the_default_profile`; amendment A-282 (tighten), approved by D-814 (2) | Commit session, when REQ-RUN-050 moves into N-2.4.1 |
| N-3 | planned Commit step | Commit session |
| N-4 | stays strict (D-813 (2)); note in the Deploy record and `README.md` | Deploy |
| N-5 | nothing to do | – |

Details of each note:
- **N-1 – The memory_write run record names the profile `light` in tiny mode.** Its `model_call` events take the skill's setting, while tiny:3b answered. The model is traceable only through the run environment (REQ-RUN-057). It is not wrong against any requirement, but `run_explain.py` readers may be misled. *Destination:* the owner decides. Either accept it as a known limitation, or add a requirement by Plan amendment (it touches `pipeline.py` and `skill_converter.py`, outside TINY).
- **N-2 – `default_profile: "tiny"` starts on the tiny model**, but no requirement names it. The behaviour falls out of the profile table, as for `light`, and a unit test fixes it. *Destination:* accept, or add one line to REQ-RUN-050 at the merge.
- **N-3 – `trace_check.py` flags REQ-RUN-050 to 060 as unknown** until they move into N-2.4.1's `requirements.md` and `test-spec.md`. *Destination:* Commit (planned step).
- **N-4 – The preflight now needs llama3.2 on every host**, also where `version_tiny` is null (`setup_cfg.example.json`). This is the owner's decision D-813 (2). *Destination:* Deploy and Validate, as a note.
- **N-5 – The approver line of A-281 names "Mal'Dun Finsterschreck"**, the owner's git identity (owner `maldun` in D-813). The handover's suggested line named Stefan Reiterer. It is the same person, and the decision is logged. *Destination:* none, recorded for the audit trail.

## Notes for Phase 7
- memory_write on MP-tiny is poor (FB-11: 11 of 21 dev cases against 21 of 21 on MP-light). The workaround is `structured_memory` off while gaming.
- Chat quality in tiny mode is not measured (D-810 (3)). REQ-RUN-007 (first text within 10 s) is not decided in tiny mode.

## Hand over
- Owner: tick the box above (verdict and acceptance), then Commit (`commit-phase`, `agent-app-commit`). The commit step merges into `goal/v4`, moves REQ-RUN-050 to 060 and the TC rows into N-2.4.1, and adds A-282 to REQ-RUN-050 (D-814 (2)).
- Deploy: the strict preflight (N-4) goes into the Deploy record and `README.md`.
- Push (owner): `git push -4 origin goal/v4.tiny`.
