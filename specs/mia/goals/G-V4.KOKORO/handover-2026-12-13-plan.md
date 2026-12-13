# Handover: G-V4.KOKORO, Plan in progress, low-level spec next (2026-12-13)

For a fresh Plan session (Sonnet; load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`, `decomposition`). Read `/home/maldun/prog/Python/MIA/CLAUDE.md` first, then this file, then `goal.md` and `high-level-spec.md` in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro/specs/mia/goals/G-V4.KOKORO/`.

## State
| Item | Value |
|---|---|
| Worktree / branch | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`, `goal/v4.kokoro`, head `10386091` (cut from `goal/v4` at `7b04de5d`, `explore/kokoro` merged in); not pushed (only the owner pushes: `git push -4`) |
| Phase | Plan. Step 0 (goal record) done, step 1a (HLS) Approved, step 2 interfaces done and accepted, step 3 first part of the test spec done, step 4 (reuse map) written, awaiting the owner's review |
| Prototype | branch `prototype/g-v4.kokoro` at `47fc9b3b` (code is not merged yet; foundation is rebased when the plan gate is signed) |
| Test python | `/home/maldun/prog/Python/venvs/mia312/bin/python` |

## What is done (all committed on `goal/v4.kokoro`)
| Item | Where | Status |
|---|---|---|
| Goal record: OC-1..OC-5, scope of 17 items, split SEAMS / FOLDER / REPO, parts, frozen, agreement rows | `goal.md` | Draft; the Agreement boxes `[ ]` are the owner's to tick |
| High-level spec: 6 sections, DEP-1..9, HR-001..020, Q-1..Q-7 | `high-level-spec.md` | Approved (owner, 2026-12-13), all 20 HR items Approved |
| Decisions D-976, D-977, D-978 (1..11) | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro/specs/mia/review-log.md` | written |
| Node-shaped model (today's tree and the core/MIA/web cut) | `specs/mia/model/MIA_Nodes.sysml` | adopted, check_sysml 0/0; `architecture.sysml` unchanged |
| Skill files and library entries by owner (Q-7 decided: core code, MIA skills) | `skills-library-owners.md` | Q-7 rows decided, rest Draft |
| A-321: contracts IF-406..411, mocks IF-406..410, six suites (22 checks TC-IF-406-01..TC-IF-411-03), IF-102 v10, IF-203 v5, changed `tests/helpers/contract.py` | `specs/mia/amendments/A-321/`, `tools/apply_amendment_a321.sh` | **installed by the owner** (his `--do` run 2026-12-13, all green); install files are still uncommitted in the worktree (20 files: 6 new contracts, IF-102, IF-203, `contract.py`, 5 mocks, 6 suites): commit as `plan: A-321 boundary of the core installed (IF-406 to IF-411, IF-102 v10, IF-203 v5)` |
| A-322 (D-973): protected tests pass MIA's tables, functions and targets explicitly: new helper `tests/helpers/mia_agent.py` and 43 changed files | `specs/mia/amendments/A-322/`, `tools/apply_amendment_a322.sh`, `A-322-note.md` | staged, **not installed**; checked on today's code and on the prototype with its defaults off |
| Test spec (22 contract checks, edge inputs, scenarios) and test requirements TR-KOKORO-001..007 | `test-spec.md`, `test-requirements.md` | Draft |
| Reuse map: 19 groups, 127 files, 46 core modules (38 kept, 8 adapted), provisional T-01..T-06 and T-11..T-17 | `prototype/reuse-map.md` | written; `Reviewed by:` and `Date:` are the owner's (spec_check PT12 shows exactly these two errors) |

## What is next (Plan, in this order)
1. **Owner's review of the reuse map** by group (`req_review.py`, then `M-x requirement-sign`); this ends new prototype runs (PT12, PT13).
2. **Low-level spec** (step 1b): `requirements.md` of the goal, leaves first, EARS, atomic, grouped (at most 10 per group), parents HR-nnn. It also carries what the decomposition entries need and was left out of A-321: the interface requirements for IF-406..411 in the owner nodes' `requirements.md` and the port defs in the model (20 `decomp_check` errors without them; which child holds which interface waits for REPO or is decided here, ask the owner). Then lint (`req_lint.py`), graph (`req_graph.py`), `trace_check.py` (its current 22 errors are only "FR-… not in any requirements.md" and "IF-4nn unknown", they clear with this step).
3. **Binding pass** (M52): `binding-map.md` and `accepted-cases.md`; probes on the prototype for the uncertain middle; the owner signs.
4. **Quality baseline** (NFR-034): the DEP-5 tools are approved, none is installed. Show the owner the exact pins with hashes for `requirements-dev.txt` first, install only after his go; their config files are protected and come in as an amendment. Then run them read-only on the code that moves into `mia_kokoro` and record the findings as the baseline.
5. **`plan.md`**: tasks (confirm or renumber T-01..T-06, T-11..T-17), deploy command and environment early, feedback slices, refresh cadence; `plan-baseline` tag after the red tests.
6. **Agent-app additions** (agent-app-plan) as far as the core has model steps; MIA's evals are the indirect real-model test (Ollama is no dependency of the core, D-978 (8)).
7. **Three subgoal records** (SEAMS, FOLDER, REPO; quality slices unsupervised from the start inside FOLDER) once the owner has ticked the Agreement boxes; `goal_check.py` WARN GL11 and GL4 clear then.
8. Carry the remaining protected-test material through amendments only (see below).

## Owner-side items still open (do not do them)
- A new **D number block**: D-960..979 is used up (D-978 holds items (1) to (11)). Do not run past a block, do not use max + 1; the register refuses. The A block still has numbers (A-321, A-322 issued).
- Install A-322: `bash tools/apply_amendment_a322.sh --report`, then `--do`, commit as `plan: A-322 protected tests pass MIA's parts explicitly (D-973)`.
- Commit the installed A-321 files (message above).
- `rounds/01/run.md`: the fingerprint row for `a4281f743763` (spec_check PT9 ERROR) and NFR-034's row in the validation table (PT11 WARN).
- NFR-034 confirmation (it was added by the agent).
- Tick the Agreement boxes in `goal.md`.
- The reuse map's `Reviewed by:` and `Date:`, and the Approved gates of anything new (use `M-x requirement-delegate-gates` before an agent sets statuses with `requirement_set_status`; never edit `Status:` by hand).
- Emacs hazard: the HLS is open in Emacs; ask the owner to `M-x revert-buffer` before the agent edits or saves it (a stale buffer overwrote it once).

## Facts a new session must not rediscover
- **Protected paths** (auto mode denies Edit; never edit them, draft under `specs/mia/amendments/A-nnn/` with an apply script the owner runs): `tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `benchmarks`, `contracts`, `eval/suites`, `eval/baselines`, `specs/mia/test-requirements.md`, `stages.yaml`, `plausibility.yaml`, `deferred.md`, `decomposition.yaml`. No `ollama pull` or `rm`, no `git push`.
- **IDs** only from the register: `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.KOKORO --what "..."` (`add <ID>` for a composite ID). Issued to KOKORO: IF-406..411, A-321, A-322, NFR-034, TR-KOKORO-001..007, TC-IF-406-01..TC-IF-411-03. HR-nnn are goal-local.
- **Decisions as a questionnaire** (AskUserQuestion), then the steps that apply each answer. Sign-off boxes stay empty for the owner. Full absolute paths in reports. The owner's shell is zsh. No plausibility records (D-421). Privacy is a non-issue for now. Dependency cleanup (Dependabot) is its own goal, later.
- **The node tree stays through SEAMS and FOLDER**; folders move once at REPO (D-978 (10)): `decomp_check.py` requires a node's folder below its parent's, so re-parenting means moving about 100 requirement files and fixing 226 citing files, 34 of them protected. The cut lives in `MIA_Nodes.sysml`.
- **Contract suite machinery**: `tests/helpers/contract.py` (`@contract`, `@each_provider(IF)`) turns each marked test into `<name>_mock` and `<name>_real`; the real side is skipped by `REAL_NOT_READY[IF]` until SEAMS builds it. IF-411 has no mock; its suite needs `MIA_TEST_DATABASE_URL` and runs on a throw-away postgres:16 (`tools/contract_postgres.sh` never pulls; the image is local).
- **A-322 numbers**: without MIA's defaults 36 of 117 protected files fail on the prototype; the amendment fixes 21; 8 need MIA's wiring in `web_app`, `tools/eval.py` and the old runner (task T-05, not a test change); 7 fail the same way with the defaults on in a scratch export and are unrelated. The ordinary tests directly under `tests/` also build `Storage` bare and change inside SEAMS tasks.
- **Core code, MIA skills** (Q-7, 2026-12-13): `research.py`, `plans.py`, `research_score.py`, `web_tools.py`, `sandbox.py` stay in the core; `plan_question`, `research`, `plan.*`, `research.*` skill files and entries stay with MIA.
- Real model runs only from the main session after `ListAgents`; none are planned in Plan. Keep temporary files in `$CLAUDE_JOB_DIR/tmp`.

## Checks to run before the next gate
```
python3 ~/.claude/skills/dev-workflow/scripts/spec_check.py --spec-dir specs/mia/goals/G-V4.KOKORO
python3 ~/.claude/skills/dev-workflow/scripts/goal_check.py --spec-dir specs/mia/goals/G-V4.KOKORO
python3 ~/.claude/skills/dev-workflow/scripts/trace_check.py --spec-dir specs/mia/goals/G-V4.KOKORO --tests-dir tests
bash tools/check_sysml.sh specs/mia/model/MIA_Nodes.sysml
python3 -I tools/check_sysml_model.py .
```
Expected today: spec_check PT9 ERROR (fingerprint row), PT11 WARN (NFR-034 row), PT12 ERRORs (the two signature fields); goal_check WARN GL11 and GL4; trace_check errors only for the missing `requirements.md`.
