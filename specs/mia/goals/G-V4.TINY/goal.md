
# Goal G-V4.TINY – `/tiny!`: a third, small model for chat and light tasks

Proposed 2026-11-29 from FB-10 (owner's decision of the same day); set up by the owner's questionnaire, D-810.

- Kind: subgoal
- Parent: G-V4
- Statement: The owner switches MIA to a small model for the chat and the light tasks with one command, and back with `/light!` or `/full!`; the skills keep their pinned models.
- Exit criterion: TC-RUN-052 to TC-RUN-060 green on the branch, the informative memory_write table (MP-light beside MP-tiny) recorded, Verify report signed by the owner
- Subgoals: –
- Supervision: unsupervised
- Accepted by: [X] Stefan Reiterer (owner), at the merge into `goal/v4`
- Line of work: goal/v4.tiny
- Worktree: `.claude/worktrees/goal-v4-tiny`, from `goal/v4` at 7e20cfbb, fast-forwarded to b285b081 on 2026-11-29; outcomes follow FB-10's draft OC-0 and OC-2
- Depends on: –
- Note: unsupervised after the plan gate (D-810 (1)); written by the agent 2026-11-29
- Status: Agreed

## Outcome criteria
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given MIA on her normal model, when the owner switches to the small model and confirms, then the chat answers, the time update, her spoken lines and her memory writing come from the small model, and the page names it | OC-12 |
| OC-2 | Given MIA on the small model, when a skill runs, then it runs on the model it is pinned to, as before | OC-12 |
| OC-3 | Given MIA on the small model, when the owner switches to the light or the full model and confirms, then the next answer comes from that model and the small one no longer holds memory | OC-12 |
| OC-4 | Given no small model in the configuration, when the owner asks for it, then MIA says so and stays on her model | OC-12 (unhappy path of REQ-RUN-002) |

## Dependencies and bounds
| Item | What | Source |
|---|---|---|
| MP-tiny | `llama3.2:latest`, 3.2B, Q4_K_M, digest `sha256:a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72` (read 2026-11-29 from `/api/tags`, Ollama 0.40.5) | `eval-spec.md` model pins |
| Where it runs | as `llm_options_tiny` says; GPU by default; the owner's gaming setting is `"num_gpu": 0` in `deploy/setup_cfg.local.json`; checked on the real server by the CPU step of SMOKE-RUN-002 (D-811 (2)) | FB-10 decision (3) |

No eval criterion is decided on MP-tiny (D-810 (3)). Quality of the chat on MP-tiny: **not measured in tiny mode**, accepted by the owner (D-810 (3)). memory_write on MP-tiny: an informative run on the 21 dev cases of `specs/mia/eval-drafts/memory_sample.jsonl`, beside MP-light, no pass or fail (D-810 (5)). The criteria measured on MP-light that tiny mode leaves (REQ-RUN-007 first text within 10 s; the chat-persona part of REQ-CHA-054 stays on MP-light because the digest of a skill run keeps its pinned model) are not decided in tiny mode.

## Split check
| Signal | Finding | Decision | Date |
|---|---|---|---|
| size | 11 requirements, 9 checks, 3 tasks: under every split signal | keep together (agent's suggestion) | 2026-11-29 |

## Scope
Inside the scope of G-V4 (`../G-V4/goal.md`).

| Item | In/Out | Reason |
|---|---|---|
| FR-8 | partly | a third model next to light and full: the `/tiny!` command and its light tasks (FB-10 decision (1) to (4), D-810); the gaming variant of FB-10 (open questions 1, 4, 5) stays a candidate; `/light!` and `/full!` (REQ-RUN-002) unchanged; `ui/REQUIREMENTS_CHAT.md` lines 29 and 159 name `/tiny!` (T-02) |
| REQ-RUN-002 | out | unchanged: `/light!` and `/full!` as built; REQ-RUN-050 to 060 sit beside it |
| IF-103 | out | the model server interface is not changed |
| REQ-BE-044 | out | not touched by the third profile |
| REQ-BE-045 | out | not touched by the third profile |

## Parts
| Part | Real or stand-in | Notes |
|---|---|---|
| N-2.4.1 Pipeline runner (`communicator.py`, `web_app.py` switch and memory hook, `pipeline_model.py`) | real | the third profile |
| N-2.2 Chat agent (`chat_service.py` command list and status) | real | `/tiny!` listed with confirmation |
| Ollama (`ollama_remote.py`) | real | pull at start; a fake client in the tests, the real server in the smoke |

## Agreement
| Subgoal   | Agreed by                   |       Date |
|-----------|-----------------------------|------------|
| G-V4.TINY | [X] Stefan Reiterer (owner) | 2026-11-29 |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | empty | FB-10 is the exploration: facts from the code and the host, decided by the owner 2026-11-29 |
| Plan | done | plan signed by the owner 2026-11-29 (`plan.md` Plan gate); requirements, test spec, test requirements approved (D-812) |
| Implement | done | T-01 to T-04 (T-04 added by D-813), `implementation-log.md`; A-281 approved (D-813 (1)), installed by the owner |
| Verify | done | `verification-report.md` (2026-11-29, independent AI reviewer): verified, notes N-1 to N-5 decided in D-814; ticked by the owner 2026-11-29 (`91ad53b9`) |
| Commit | done | merged into `goal/v4` by the owner at `7752f431` (2026-11-29), the acceptance of the unsupervised goal; requirements and checks moved into N-2.4.1 with A-282; TR-TINY-001 to 004 installed by the owner (`3c87e9bb`, D-815); `merge-request.md` |
| Deploy | done | 2026-11-29 on the living MVP (dev+7752f431, the same code as `goal/v4` @ 0e60833f; D-816 (1), an exception to D-750 for TINY only): preflight OK, all three pins equal; SMOKE-RUN-002 pass (tiny: only llama3.2 loaded, header, answer, memory at most "lives in Graz" (nothing stored, FB-11); `/light!`: only gemma4:12b-it-qat; CPU step: llama3.2 at 100% CPU, local setting removed); strict preflight (N-4, D-813 (2)) noted in `deploy/README.md`; artifact `localhost/mia:g-v4-tiny` (`06683d350701`) kept; findings F-1 (orphaned socat on 8586), F-2 (EDIT's smoke on an empty store); `deployment-record.md` |
| Validate | running | 2026-11-29 to about 2026-12-06 in the owner's daily use on the living MVP, current-state evidence (D-819); notes `validation-notes.md`, run log copied out before each merge; then the agent's analysis and `validation-report.md` |
