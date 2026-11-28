# Merge request: G-V4.GRAPHAPI.RUN, the stored graph as one graph for the order, the rules and the run

**Goal:** G-V4.GRAPHAPI.RUN (subgoal of G-V4.GRAPHAPI, supervised)   **Branch:** `goal/v4.graphapi.run` → `goal/v4` (no version, no tag: a subgoal merge)
**Accepted by:** Stefan Reiterer (owner)   **Merged by:** the owner (agents hold no integration rights)
**TLS:** `specs/mia/goals/G-V4.GRAPHAPI/top-level-spec.md` (FR-65; NFR-17)   **HLS:** `specs/mia/goals/G-V4.GRAPHAPI.RUN/high-level-spec.md` (HR-001 to HR-007)
**Goal record:** `specs/mia/goals/G-V4.GRAPHAPI.RUN/goal.md`   **Plan:** `specs/mia/goals/G-V4.GRAPHAPI.RUN/plan.md`
**Verification report:** `specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md` (first Verify `a9e7f86e`, verdict ticked; re-verify `8330c369`: verified, ticked by the owner `c6d86809`)
**Implementation log:** `specs/mia/goals/G-V4.GRAPHAPI.RUN/implementation-log.md`
**Interface:** IF-301 v5 (`contracts/IF-301-graph-tables.md`; A-187, joint amendment at `G-V4/goal.md`; A-189)
**Drafted:** 2026-11-28 by the agent (Commit phase); Merge: [ ] the owner

## What RUN delivers
- **OC-1:** one loaded graph (`load` of IF-301 v5, a networkx `MultiDiGraph`, N-3.2) is what the order, the graph rules and the run read. The rule set lost its own adjacency, writer and cycle views (TC-GTB-051), and its answers are those of IF-301 v4 (TC-GTB-052: the 15 converted skills, 500 random graphs, golden 24 to 31, 0 differences).
- **OC-2:** the order stays today's first-ready-first order (REQ-WFM-166, 167; 0 differences against the oracle). The run takes one step at a time (TC-RUN-042).
- **OC-3/OC-4:** a skill whose graph is in the store runs from its newest stored version (REQ-RUN-042), and its run record names `graph` and `graph_version` (REQ-RUN-044). A stored graph that cannot run is refused with the graph and version named (REQ-RUN-045). Without a stored graph, or with a variant pipeline, nothing changes (REQ-RUN-043, 048).
- The six equivalence skills give the same model calls (TC-WFM-187), and the five with a model pass their criteria from the stored graph (below). `graph_run.py` and `graph_rule_set.py` import only the standard library, networkx and each other (REQ-RUN-047, D-485).

## Commits per task
| Task / item | Commit(s) | Requirements |
|---|---|---|
| A-187 (IF-301 v5 contract, suite TC-IF-301-35 to 38, mock, oracle, red tests, SMOKE-RUN-001) | `64ecbcab`, `59cb7a61`, `b7807d08`, `0f15df9f`, `9bf55ea5`, `7d63110e`, `41120c32`, `a3d1d800` | IF-301 v5 |
| Plan gate | `3f040f41` | – |
| A-188 (TC-GTB-050: the first of two steps `d1`, D-482) | `b414cb4e` | – |
| T-01 `load` of IF-301 v5 | `2379dc0a` | REQ-GTB-053 to 058 |
| A-189 (rule 3 names a connection without a text ID, D-483, D-484) | `adfae0f3`, `362180c7`, owner approval `82988f3e`, `def65c16` | REQ-GTB-043, REQ-GTB-060 |
| T-02 The rule set and the order read the loaded graph | `4f8a9c56` | REQ-GTB-059, 060, 043; REQ-WFM-166, 167 |
| A-190 (answer step of a stored graph, graph run on its own, D-485) | `93fbdd14`, `e12d5d94` | REQ-RUN-046, 047 |
| T-03 The run reads the loaded graph; skills run from their stored graph | `551c414b` | REQ-RUN-016, 040 to 047 |
| T-04 `--stored` eval path, equivalence runs | `66a49249`, `fcf37362` | REQ-WFM-110 to 115, 168 |
| T-05 One common module for the thin code (F-7, D-486) | `148a534f` (plan), `259a64b8` | – |
| A-191 (REQ-RUN-048, TD-96 to TD-98, D-487 to D-489) | `17994b61`, `54b85bc1`, owner approval `708c5f1c` | REQ-RUN-048 |
| Verify (D-490) | `a9e7f86e`, owner `be2dc266`, `7b4f9800` | – |
| A-192 (V-2: TC-RUN-050 stores the variant's graph; TR-RUN-009; TD-99) | `e5aa388a`, `60499e18`, `9d8f75eb` | – |
| V-3 fix (`--stored` deletes its throw-away store, D-492) | `6895ad44` | TR-RUN-009 |
| Re-verify | `8330c369`, owner `c6d86809` | – |
| Commit phase: `goal/v4` merged in (docs only: EDIT and CONTEXT records) | `15b28210` | – |
| Commit phase: requirements and checks moved into the node files | `2b9141a4` | all 34 |
| Commit phase: test requirements and stored-graph baselines staged, owner script; D-494, D-495 | `11a423e9` | TR-RUN-001 to 012 |

The other commits are Plan steps, handovers and model regeneration (`docs:`/`plan:`). The history is kept as it is: no squash, no rebase, as for RULES.

## Requirements implemented
20 new, 8 changed, 6 taken in unchanged (34 items). From this merge on, the node files are the source:
- `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`: REQ-GTB-053 to 060 (groups LG, RV, with RUN's terms); REQ-GTB-043 changed in place
- `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`: REQ-WFM-166 to 168 (groups OR, EQ); REQ-WFM-110 to 115 changed in place (the skill runs from its stored graph)
- `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md`: REQ-RUN-040 to 048 (groups RN, SP); REQ-RUN-016 changed in place; REQ-RUN-030 to 035 Approved

plan.md's "At the merge" named REQ-RUN-040 to 045; REQ-RUN-046 to 048 came later by A-190 and A-191 in the same groups and moved with them. The Status lines of the moved items stay Approved until the owner sets Verified (as for TRANSFER). REQ-RUN-042 carries `Relaxed: TD-96` and REQ-RUN-046 `Relaxed: TD-97`, each with its Target.

## Plan amendments
A-187 (IF-301 v5, joint amendment at the parent; red tests), A-188, A-189 (IF-301 v5 rule 3, consumer EDIT agreed D-604), A-190, A-191, A-192.

## Frozen requirements unchanged
`goal_check.py --spec-dir specs/mia --parent-ref goal/v4`: no frozen requirement changed against `goal/v4`. ERROR lines 167 (129 before the merge preparation): 16 come with `goal/v4` (EDIT's Plan state: GL3 scope items FR-68 to 95 and NFR-18, NFR-19 not yet in a top-level spec, GL10 OC-9). 22 are about the moved RUN items: GL2 at G-V4 (REQ-RUN-, REQ-GTB-, REQ-WFM- items with HR parents are not listed in G-V4's scope), and GL3 at G-V2.MODEL for REQ-RUN-016. This is the same kind that RULES' moved items (REQ-RUN-036 to 039) already show.

## Agent changes
| Suite | Decision (Verify, dev split, MP-light, 3 repeats) | Skill / pipeline versions | Pin | Red-team | Budget |
|---|---|---|---|---|---|
| EV-research (REQ-WFM-110) | PASS, 19 of 20 (0.950; bound 0.85) | unchanged (no prompt, skill or pipeline change) | MP-light, unchanged (`gemma4:12b-it-qat`, `sha256:38044be4f923…`) | unchanged, not run (no eval path of theirs changed) | no budget requirement in scope |
| EV-plans (REQ-WFM-111) | PASS, 23 of 36 (0.639; 0.54) | unchanged | unchanged | unchanged | – |
| EV-verdicts (REQ-WFM-112) | PASS, 47 of 50 (0.940; 0.83) | unchanged | unchanged | unchanged | – |
| EV-computable (REQ-WFM-113) | PASS, 38 of 39 (0.974; 0.87) | unchanged | unchanged | unchanged | – |
| EV-extraction (REQ-WFM-114) | PASS, 34 of 51 (0.667; 0.59) | unchanged | unchanged | unchanged | – |
| EV-extraction, rule-based (REQ-WFM-115) | exact: 51 of 51 outputs equal (TC-WFM-115) | unchanged | no model | – | – |
| EV-research_compound | reported, not decided: 13 of 16 cases 3 of 3, stability 16 of 16 | unchanged | unchanged | – | – |

On every case the outcome is the same as the old-runner baseline of `1fb0c35` (0 better, 0 worse in 196 cases). The holdout is relaxed by TD-88 and was not run. Run files: `eval/runs/*__stored__20261128-*.jsonl`. The eval paths are unchanged since Verify: the merge brought in documents only, so the quick eval subset was not re-run.

**New baselines (D-495):** the five deciding runs become `eval/baselines/<suite>__stored__baseline.jsonl` (with `split:dev` tags), with the summary `eval/baselines/stored-graph-run.md`. The old-runner baselines stay. Protected: the owner installs them (below).

## Verification result and deviations
- Every requirement in scope has a green check. The 3 inspections are done, and the 5 eval criteria PASS.
- V-1 closed (tag set). V-2 closed by A-192. V-3 fixed (`6895ad44`). V-4 deferred as TD-99. V-5 closed (REQ-RUN-048 Approved).
- V-6 (info): `agent_check.py` has 2 A8 errors on THR-011 (G-V2's), accepted as known (D-494). After the update with `goal/v4`, 3 more A8 errors appear, on THR-009 (mitigations NFR-19, FR-70, FR-71, from EDIT's threat-model change `47ae21cb`). They are not RUN's.

## Known limitations (open deferrals)
- TD-96: a stored graph that is not used (an `ask_user` step with `ask`, or a pipeline that cannot be converted) runs on the old runner, and nothing records it. Trigger: SWITCH Plan.
- TD-97: a stored graph without its result step ends `done` with no answer. Trigger: SWITCH Plan.
- TD-98: `tests/plain_modules.py` stays (F-3 of G-V3.REPORT).
- TD-99: a storage error while looking up the stored graph ends `Core.run` with that error. Trigger: SWITCH Plan. It also relaxes REQ-RUN-042, but `trace_check.py` takes one record per requirement, so one ERROR line stays: `TD-99 | REQ-RUN-042 does not carry 'Relaxed: TD-99'`.
- TD-88: holdout suites for the five skills.

## Checks on the branch after the merge preparation (2026-11-28, venv `mia312`, Ollama running)
| Check | Result |
|---|---|
| Update with the target | `goal/v4` (`1a0aefed`, 6 commits, documents only) merged in at `15b28210`, no conflict; `git diff c6d86809 15b28210` equals `git diff <merge base> goal/v4` |
| Unit suite | 2676 tests OK (skipped 4, expected failures 2). `tests/test_delivery_on_stack.py` ran: 5 OK (F-8) |
| Acceptance scripts | 78 of 80 OK. Red only the two known before RUN: `test_decide_guard.py`, `test_judge_calibration.py` (G-V3.REPORT F-3) |
| PostgreSQL, IF-102 contract | `test_storage_postgres.py` OK; `contract_postgres.sh` OK |
| JavaScript | 233 pass, 0 fail |
| Model | `gen_node_requirements_model.py`: 719 node requirements; `check_sysml_model.py` OK; `check_sysml.sh` 4 files, 0 errors, 0 warnings |
| Traceability | before the merge preparation: 588. In `specs/mia` now: 610 (25 RUN checks wait for the owner's script, plus the TD-99 line). Scratch copy after `apply_merge_g_v4_run.sh --do`: **585**, 0 about RUN apart from the TD-99 line |

## What the owner runs
In this worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`):
1. `bash tools/apply_merge_g_v4_run.sh` to see the diff (`--report` gives the readable form), then `bash tools/apply_merge_g_v4_run.sh --do`. It should print 0 trace errors about RUN.
2. `git add specs/mia/test-requirements.md && git commit -m "plan: RUN test requirements installed"`
3. `git add eval/baselines/stored-graph-run.md eval/baselines/research__stored__baseline.jsonl eval/baselines/plans__stored__baseline.jsonl eval/baselines/verdicts__stored__baseline.jsonl eval/baselines/computable__stored__baseline.jsonl eval/baselines/extraction__stored__baseline.jsonl && git commit -m "test: stored-graph baselines (G-V4.GRAPHAPI.RUN, D-495)"`

In the parent's worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4`):

4. `git status` (clean), then `git merge --no-ff goal/v4.graphapi.run`
5. `git push -4` (from both worktrees, as you push).
6. Record the merge commit in RUN's `goal.md`, Phases row Commit (`done`, merge commit). Deploy: SMOKE-RUN-001 runs with the next deployable G-V4 build, as RULES' did. Optional: `podman rmi localhost/mia:f8-cache`; `rm -rf /tmp/mia-eval-store-*` while no eval runs.
