# Merge request: G-V4.TINY, `/tiny!`: a third, small model for chat and light tasks

**Goal:** G-V4.TINY (subgoal of G-V4, **unsupervised**: this merge is its acceptance, D-810 (1))   **Branch:** `goal/v4.tiny` → `goal/v4` (no version, no tag: a subgoal merge)
**Accepted by:** Stefan Reiterer (owner), at this merge   **Merged by:** the owner (agents hold no integration rights)
**Source:** FB-10 and D-810 (no own TLS or HLS; OC-12 and FR-8 of `specs/mia/goals/G-V4/goal.md`)
**Goal record:** `specs/mia/goals/G-V4.TINY/goal.md`   **Plan:** `specs/mia/goals/G-V4.TINY/plan.md`
**Verification report:** `specs/mia/goals/G-V4.TINY/verification-report.md` (`352660ec`: verified, 11 of 11 checks green; ticked by the owner 2026-11-29, `91ad53b9`)
**Implementation log:** `specs/mia/goals/G-V4.TINY/implementation-log.md`
**Drafted:** 2026-11-29 by the agent (Commit phase); Merge: [ ] the owner

## What TINY delivers
- **OC-1:** `/tiny!` (listed, confirmation required) switches MIA for all users to the model `version_tiny` with `llm_options_tiny` and unloads the model before. The chat turns, the time update, the spoken expression lines and memory_write then run on it, and the header names it (REQ-RUN-050, 051, 054, 055, 058, 059).
- **OC-2:** every other skill keeps the model of its profile (REQ-RUN-060).
- **OC-3:** `/light!` or `/full!` switch back and unload the tiny model (REQ-RUN-052).
- **OC-4:** without `version_tiny`, `/tiny!` answers "No tiny model configured!" and changes nothing (REQ-RUN-053).
- The tiny model is pulled at start (REQ-RUN-056) and is named with its digest in every run record's environment (REQ-RUN-057). The preflight and the managed start know it (T-04). `tiny` is a valid `default_profile` (A-282).

## Commits per task
| Task / item | Commit(s) | Requirements |
|---|---|---|
| Plan (draft, D-810 to D-812, plan gate, agreement) | `ec39f7ea`, `56278e92`, `f064b5e6`, `7ab29e69`, `e54fbda0`, `76a939ff`, `4a28b480` | REQ-RUN-050 to 060 |
| A-280 red acceptance tests and test requirements | `0936b4cd`, `dfe44005` (the approved one) | – |
| T-01 the tiny profile, the command and the start | `e60b1bd1` | REQ-RUN-050 to 053, 055 to 057 |
| T-02 listed with confirmation, memory_write follows tiny mode | `3591d224` | REQ-RUN-054, 058 to 060 |
| T-03 the informative memory run on MP-tiny | `96aef8e0` | INFO-MEM-TINY |
| T-04 the preflight and the managed start know the tiny model (D-813) | `bc0298dc` | REQ-RUN-056 |
| A-281 TC-RUN-060 passes the input sentences (D-813 (1)) | `742d564c` (installed by the owner) | REQ-RUN-060 |
| Verify, D-814, FB-12, owner's tick | `352660ec`, `ea05e085`, `91ad53b9` | – |
| Commit phase: `goal/v4` merged in | `333b7868` | – |
| Commit phase: requirements and checks moved into N-2.4.1; A-282; D-815 | `4d75aed6` | all 11 |
| Commit phase: TR-TINY staged, owner script | `417f51e0` | TR-TINY-001 to 004 |

The other commits are handovers (`docs:`). The history is kept as it is: no squash, no rebase, as for RULES and RUN.

## Requirements implemented
11 new, all `Binding: fixed`. From this merge on the node files are the source: `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md`, section "Iteration 5", REQ-RUN-050 to 060 (groups TY, TM); checks in that node's `test-spec.md`. The Status lines stay Approved until the owner sets Verified (as for RUN).

## Plan amendments and decisions
- A-280: the red acceptance tests `tests/acceptance/test_tiny_profile.py` and the test requirements (plan step 4).
- A-281: TC-RUN-060 passes the input sentences (D-813 (1)), installed by the owner.
- A-282 (**fixed set, kind tighten**, D-814 (2), 2026-11-29): REQ-RUN-050 says that `tiny` is a valid `default_profile`, like `light`. One sentence and one acceptance line; checked by the agent's unit test `tests/test_tiny_profile_edges.py::test_tiny_can_be_the_default_profile`. Record: `specs/mia/amendments/A-282/A-282-note.md`.
- Decisions D-810 (set up, unsupervised), D-811 (CPU setting), D-812 (plan review), D-813 (Implement findings, T-04), D-814 (Verify notes), D-815 (form of TR-TINY in the protected file).
- TD: none (TD-140 to 149 unused).

## Frozen requirements unchanged
`goal_check.py --spec-dir specs/mia --parent-ref goal/v4`: no frozen requirement changed. ERROR lines: 197, against 191 on `goal/v4`. The 6 new ones are GL2 at G-V4 for REQ-RUN-055 to 060: their parent is FB-10, not a top-level item in G-V4's scope. RUN's moved items show the same kind of line.

## Agent changes
| Suite | Decision | Skill / pipeline versions | Pin | Red-team | Budget |
|---|---|---|---|---|---|
| none | no eval criterion in scope; no suite, baseline or red-team case touched | unchanged (no prompt, skill or pipeline change; memory_write follows the current model in tiny mode, its prompt is unchanged) | MP-light, MP-full unchanged; **MP-tiny new**: `llama3.2:latest`, `sha256:a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72`, Q4_K_M, already in `eval-spec.md`; no criterion decided on it | unchanged, not run | no budget requirement in scope |

INFO-MEM-TINY (informative, D-810 (5)): memory_write on the 21 dev cases, MP-light beside MP-tiny, tables in the implementation log. It decides nothing, and the holdout was not read. No new baseline: a subgoal records none.

## Verification result and deviations
- 11 of 11 checks green (TC-RUN-052 to 060), the REQ-RUN-058 inspection passes, protected material changed only by A-281.
- **Accepted deviation N-1 (FB-12):** in tiny mode the run record of memory_write names the profile `light`, although the call goes to the tiny model. A later goal fixes it (D-814 (1)).
- N-2 closed by A-282. N-3 closed by the move. N-4: the preflight stays strict; Deploy notes it in the record and the README. N-5: nothing to do.
- Known (FB-11): memory_write on MP-tiny is weaker than on MP-light; workaround while gaming: `structured_memory` off.

## Known limitations
- FB-12 (N-1, above). FB-11 (above).
- SMOKE-RUN-002 runs only at Deploy, on the owner's host (TR-TINY-004).

## Conflict resolutions
- `specs/mia/goals/G-V4/goal.md`, two hunks, both sides kept: the `Subgoals:` line (EDIT's D-608 wording and EDITPLUS from `goal/v4`, then "G-V4.TINY (`/tiny!`, FB-10, D-810, on its own)") and the Agreement table (`goal/v4`'s aligned table with the EDITPLUS row, plus the TINY row of 2026-11-29).
- `web_app.py` and `review-log.md` merged without conflict. `goal/v4` touched only an import and `index()` in `web_app.py`, away from TINY's changes (`run_memory_skill`, the profile lookup).
- Proof: `git diff 91ad53b9 333b7868` equals `git diff b285b081 7be6874f` (what `goal/v4` brought) in every file except `G-V4/goal.md`.

## Checks on the branch after the merge (2026-11-29, venv `mia312`, node; no model runs)
| Check | Result |
|---|---|
| `tests/acceptance/test_tiny_profile.py` | 11 OK |
| TINY unit tests (`test_tiny_profile_edges`, `test_tiny_memory_mode`, `test_install_lama`, `test_preflight`, `test_memory_dev_run`, `test_chat_backend`) | all OK |
| JavaScript `node --test "tests/js/*.test.mjs"` | 279 pass, 0 fail |
| `tools/regress.sh --base 7be6874f` | unit suite 2719 OK (skipped 4, expected failures 2); acceptance red only the two known (`test_decide_guard.py`, `test_judge_calibration.py`). Against the base, 4 scripts were red on the base export (`test_graph_loader`, `test_rules_rule_set`, `test_run_graph_order`, `test_stored_graph_run`); re-run on the `goal/v4` worktree all 4 are OK, so the export run caused it. Nothing is worse than `goal/v4`. |
| Model | `gen_node_requirements_model.py`: 803 node requirements; `check_sysml_model.py` OK; `check_sysml.sh` 4 files, 0 errors, 0 warnings |
| Traceability | `goal/v4`: 587 errors. Branch now: 597 (TC-RUN-052 to 060 and SMOKE-RUN-002 wait for the owner's script). Scratch copy with the staged `test-requirements.md`: **587**, the same lines as `goal/v4`, none about TINY |

## What the owner runs
In this worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-tiny`, branch `goal/v4.tiny`):
1. `bash tools/apply_merge_g_v4_tiny.sh` to see the diff (`--report` gives the readable form), then `bash tools/apply_merge_g_v4_tiny.sh --do`. It should print 0 trace errors about TINY.
2. `git add specs/mia/test-requirements.md && git commit -m "plan: TINY test requirements installed"`
3. Tick "Accepted by" in `specs/mia/goals/G-V4.TINY/goal.md` and "Merge" above (or tell the agent to record it).

In the parent's worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4`):

4. `git status` (clean), then `git merge --no-ff goal/v4.tiny`. The post-merge hook then refreshes the living MVP in the background: one gemma4:26b call (`comm.calibrate`), then an automatic commit of `specs/mia/deployment/current-state.md` on `goal/v4`.
5. `git push -4 origin goal/v4.tiny goal/v4`
6. After the merge, the agent records it: TINY `goal.md` Commit `done` with the merge commit. Deploy: SMOKE-RUN-002 on your host with the next deployable G-V4 build; the strict preflight (N-4) goes into the Deploy record and `README.md`. Validate: with G-V4.
