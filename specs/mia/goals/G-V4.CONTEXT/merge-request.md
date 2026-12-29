# Merge request: G-V4.CONTEXT, context graphs in the graph app

**Goal:** G-V4.CONTEXT (subgoal of G-V4, supervised)   **Branch:** `goal/v4.context` → `goal/v4` (no version, no tag: a subgoal merge)
**Accepted by:** Stefan Reiterer (owner)   **Merged by:** the owner (agents hold no integration rights)
**TLS:** `specs/mia/goals/G-V4.CONTEXT/top-level-spec.md`   **HLS:** `specs/mia/goals/G-V4.CONTEXT/high-level-spec.md` (HR-001 to HR-008)
**Goal record:** `specs/mia/goals/G-V4.CONTEXT/goal.md`   **Plan:** `specs/mia/goals/G-V4.CONTEXT/plan.md`
**Verification report:** `specs/mia/goals/G-V4.CONTEXT/verification-report.md` (first Verify `8725cd54`; re-verify after A-231 `5abf3970`; signed by the owner `8a3cb349`, 2026-11-30)
**Implementation log:** `specs/mia/goals/G-V4.CONTEXT/implementation-log.md`
**Interfaces:** IF-301 v6 (`contracts/IF-301-graph-tables.md`; A-225 with A-228), IF-104 v3 with CONTEXT's part (A-226 inside EDIT's A-210; A-230)
**Drafted:** 2026-11-30 by the agent (Commit phase); Merge: [ ] the owner

## What CONTEXT delivers
- **OC-1:** the owner changes a stored context graph in the graph app and keeps it as a new version; versions and restore work as for a workflow graph; a change that breaks a structural, category or budget rule is refused with the rule named (TC-GA-051, AC-1 end to end).
- The header of a context graph holds its categories, relations and budget (IF-301 v6, field language of CP21; REQ-GTB-061 to 067); the graph model keeps it (REQ-WFM-169 to 171).
- Eight rules of the context kind instead of three (REQ-GTB-035 changed, REQ-GTB-068 to 072).
- The API serves the context entries of `kinds` and `toolbox` and route 8 reports record refusals beside the rules (REQ-API-067, 068; TD-120's target, D-656).
- The page: context graphs editable (EDIT's core with the context profile), header as JSON text and copy from another graph, the look per category, the legends of both kinds, content as text (REQ-GA-046 to 055).

## Commits per task
| Task / item | Commit(s) | Requirements |
|---|---|---|
| Plan gate, backend red tests (A-225, A-227) | `3bce5e0e`, `3a2b2a89`, `fb37e5d3`, `d73f714f` (owner), `1dba330d` (owner) | – |
| T-01 IF-301 v6 in the graph tables | `a2da1aa5` | REQ-GTB-061 to 067 |
| A-228 (contradictory field lists) | `68b73d26`, `59cb3dea` (owner) | – |
| T-02 the eight rules of the context kind | `95726791` | REQ-GTB-035 (changed), REQ-GTB-068 to 072 |
| A-229 (graph tables in the run's boundary) | `46abf554`, `4d4b35af` (owner) | – |
| T-03 the graph model keeps the header | `c115bffc` | REQ-WFM-169 to 171, REQ-WFM-156 (changed) |
| `goal/v4` with EDIT merged in | `4d48f26c` | – |
| Plan step 4 part 2, A-230 (page and API red tests, TD-120) | `87fe084c`, `cc638419`, `14889bc3`, `307d9f70`, `b4067cf0` (owner), `4c6ebf93` (owner) | – |
| T-04 the API's context entries, TD-120's target | `a9d81087` | REQ-API-067, 068 |
| T-05 editing a context graph in the page | `f945b82e` | REQ-GA-046 to 051 |
| T-06 the look per category, both legends, content as text | `abcd39cb` | REQ-GA-052 to 054 |
| T-07 copy refuses a same-name category; AC-1 end to end, smoke runs | `5b9c0e6c` | REQ-GA-055 |
| Verify (D-860 to D-863) | `8725cd54`, `c39fcf23` | – |
| A-231 (TC-GTB-068 checks the relation's `to` end, V-1) | `bd54c26d`, `676ae61d` (owner), `6348fd38` (owner) | REQ-GTB-072 (criterion) |
| Re-verify (D-864), sign-off | `5abf3970`, `458f3ad1`, `8a3cb349` (owner), `62b40f20` (owner) | – |
| Commit phase: `goal/v4` merged in | `ebe25922` | – |
| Commit phase: requirements and checks moved into the node files; model (V-3); REQ-API-072 superseded (V-7) | `b75df827` | all 29 |
| Commit phase: test requirements and TD-120 staged, owner script; records | `f1357d0d` | TR-CONTEXT-001 to 010 |
| Commit phase: checks re-run, record script, this merge request | (this commit) | – |

The other commits are handovers, decisions and other lines' work that came in with the merges of `goal/v4` (`docs:`/`plan:`). One commit per task (T-01 to T-07); the history is kept as it is: no squash, no rebase.

## Requirements implemented
27 new, 2 changed (29 items). From this merge on, the node files are the source (moved in `b75df827`):
- `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`: REQ-GTB-061 to 072 (groups HD, FL, RS); REQ-GTB-035 changed in place (text, eight rules)
- `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`: REQ-WFM-169 to 171 (groups HD, FL); REQ-WFM-156 changed in place (criterion)
- `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md`: REQ-API-067, 068 (group ED); REQ-API-072 (EDIT's) **Superseded** by REQ-API-067 (V-7)
- `specs/mia/nodes/N-5-graph-app/requirements.md`: REQ-GA-046 to 055 (groups ED, LK, SC, AC; 047, 053, 054 in their approved changed form, D-657 to D-659); VIEW's REQ-GA-028 narrowed in place by A-230 (D-657, Q-2)

The Status lines of the moved items stay Approved until the owner sets Verified. Checks: TC-IF-301-41 to 46, TC-GTB-055 to 069 and SMOKE-CONTEXT-001 into N-3.2's test spec; TC-WFM-189 to 191 into N-2.3's (TC-WFM-174 changed in place); TC-IF-104-35, TC-API-069, 070 into N-2.1's; TC-GA-042 to 051 into N-5's. TD-120's `Relaxed:` lines removed from REQ-GA-073 (N-5) and EDIT's HR-008.

## Plan amendments
A-225 (IF-301 v6, joint amendment at the parent; with A-228), A-227 (older context fixtures), A-228 (contradictory field lists), A-229 (graph tables in the run's boundary; GRAPHAPI.RUN agreed), A-230 (page and API red tests, IF-104 v3 changes, TD-120's target, VIEW's TC-GA-025 and REQ-GA-028), A-231 (TC-GTB-068 and REQ-GTB-072: the relation's `to` end, V-1). A-226 is part of EDIT's A-210 (applied with EDIT). A-225 and A-230 recorded applied in `specs/mia/goals/G-V4/goal.md` (Joint amendments, `f1357d0d`).

## Decisions
D-630 to D-659 (CONTEXT's first block, used up) and D-855 to D-864 (second block D-855 to D-869). Verify: D-860 (V-1, A-231), D-861 (V-2), D-862 (V-5, V-6), D-863 (SMOKE-CONTEXT-001's store at Deploy), D-864 (re-verify, V-8, V-9). No decision taken in Commit; next free D-865 (checked with `git grep` on every branch, 2026-11-30).

## Deferrals
- **TD-120 closed** (EDIT's; D-656): its target checks TC-IF-104-35, TC-API-070 and TC-GA-043 are green; the record in the protected `specs/mia/deferred.md` is set to done by the owner's install (below).
- No deferral of CONTEXT's own.

## Frozen requirements unchanged
`goal_check.py --spec-dir specs/mia --parent-ref goal/v4`: no frozen requirement changed against `goal/v4`; the only GL5 lines are G-V2's known IF-203 and IF-301 lines. 223 ERROR lines, among them 27 GL2 lines at G-V4 for CONTEXT's moved items (REQ-GTB-061 to 072, REQ-WFM-169 to 171, REQ-API-067, 068, REQ-GA-046 to 055, not listed by ID in G-V4's scope), the same kind EDIT's, RUN's and RULES' moved items show. None of the GL6, GL7, GL9 lines is CONTEXT's.

## Agent changes
None. CONTEXT changes no prompt, skill, pipeline, model call, tool or model pin; no eval subset was run, no baseline changes.

## Verification result and deviations
Verified with accepted deviations (signed `8a3cb349`). V-1 closed by A-231; V-2 accepted (D-861: the unit test of the graph model's own category check as REQ-WFM-171's evidence); V-3 done at the merge (model, `b75df827`); V-4 and V-8 records fixed by the owner (`8a3cb349`, `458f3ad1`); V-5 and V-6 accepted (D-862, V-5's reading written into TR-CONTEXT-007's History); V-7 done (REQ-API-072 superseded); V-9 accepted as a deviation (D-864: every relation-rule case uses an edge `topic` to `topic`).

## Known limitations
- V-9: a relation rule that judged the start end against the `to` list would pass every check (code right by inspection; D-864).
- No run so far has seen the owner's real context graphs: the living MVP's store holds one graph (`verify.single`, D-859). Deploy's SMOKE-CONTEXT-001 reads the release's live store `mia_mia-data` read only before the release (D-863, TR-CONTEXT-010).
- The header is edited as JSON text only (ASM-17, D-639 F11); the look table and the legend's place are the owner's judgement in Validate (D-858).

## Checks on the branch after the update (2026-11-30, at `f1357d0d`; venv `mia312` Python 3.12, node 22.22.0, headless Firefox; no model runs)
| Check | Result |
|---|---|
| Update with the target | `goal/v4` merged in at `ebe25922` (steps 1, 3, 4, 5 committed before; not redone). Since then `goal/v4` (`2c7d153a`) has 4 commits more, documents only; together they change one file (`specs/mia/handover-2026-11-30-g-v4-lines-session-end.md`), which this branch does not touch; `git merge-tree --write-tree` shows no conflict |
| Unit suite (`tools/regress.sh --base goal/v4`, run alone) | Ran 2733 tests, OK (skipped 6, expected failures 2) |
| Acceptance scripts (`tools/regress.sh`) | 87 of 90 OK, among them CONTEXT's `test_context_api.py`, `test_context_browser.py` (headless Firefox, not skipped), `test_context_graph_model.py`, `test_context_graph_tables.py`, `test_context_rule_set.py`, `test_graph_context_tables.py`, `test_core_context_and_history.py`; IF-301 v1, v2, v4, v5, v6 and IF-104 v1 to v3 (golden 9, 16, 17); EDIT's `test_edit_backend.py`, `test_graph_edit_browser.py`, VIEW's `test_graph_view_browser.py`, `test_view_backend.py`. Red: the two known on `goal/v4`, `test_decide_guard.py` and `test_judge_calibration.py` (`behaviour.FUNCTIONS`, G-V3.REPORT F-3), and once `contract/test_if_101_chat_api.py` (see the next row). Compared with `goal/v4` (`--base`): six scripts new and OK, four red on the base export and green here (`test_graph_loader.py`, `test_rules_rule_set.py`, `test_run_graph_order.py`, `test_stored_graph_run.py`: the base export lacks CONTEXT's code that its installed amendments A-225, A-227, A-229 expect) |
| `contract/test_if_101_chat_api.py` | FAILED (failures 2, skipped 2) inside the regression run, right after the unit suite; green on the base export, and green in 4 runs alone afterwards (82 tests, OK, skipped 2). No chat or IF-101 file differs from `goal/v4`. Not reproduced; the failing case is not known (the run keeps only the result line). Treated as noise of that run, not as CONTEXT's; to watch in the next regression run |
| PostgreSQL, IF-102 contract | `test_storage_postgres.py` 45 OK; `contract_postgres.sh` 12 OK |
| JavaScript | `tests/js`, `tests/acceptance`, `tests/acceptance/contract`: 403 tests, 373 pass, 0 fail, 30 skipped (the real side of the IF-104 JS suites, run by the Python suites) |
| Model | `check_sysml_model.py` OK; `check_sysml.sh` 4 files, 0 errors, 0 warnings (model block regenerated in `b75df827`: 803 node requirements) |
| Traceability | now in `specs/mia`: 627 ERROR lines (CONTEXT's checks wait for their test requirements). Scratch copy after `apply_records_g_v4_context.sh --do` and `apply_merge_g_v4_context.sh --do`: **582**, 0 about a CONTEXT check, requirement, test requirement or TD-120 |
| Eval subset | not run: no prompt, skill, pipeline or model pin changed |

## What the owner does by hand
In this worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`, branch `goal/v4.context`):
1. **Records** (approval lines that lag behind your acts; nothing new decided): `bash tools/apply_records_g_v4_context.sh` to see the diff (`--report` for the readable form), then `--do`. It changes the Status lines of the notes A-225, A-227 to A-231 ("drafted, for the owner's approval" → approved and installed, with the commits), the header Status lines of CONTEXT's `plan.md`, `test-spec.md` and the protected `test-requirements.md` (Draft → Approved), and in the staged root file TR-CONTEXT-008's three Text lines (A-230 proposed, A-227, in force until A-227) as one approved `Text` with a History note. Run it **before** step 2, because step 2 installs that staged file.
2. **The protected install:** `bash tools/apply_merge_g_v4_context.sh` to see the diff, then `--do`. It installs TR-CONTEXT-001 to 010 into `specs/mia/test-requirements.md` and TD-120 done into `specs/mia/deferred.md`, and prints the trace errors about CONTEXT (expected 0).
3. Commit both:
   ```
   git add specs/mia/amendments/A-225-note.md specs/mia/amendments/A-227-note.md specs/mia/amendments/A-228-note.md \
           specs/mia/amendments/A-229-note.md specs/mia/amendments/A-230-note.md specs/mia/amendments/A-231-note.md \
           specs/mia/goals/G-V4.CONTEXT/plan.md specs/mia/goals/G-V4.CONTEXT/test-spec.md specs/mia/goals/G-V4.CONTEXT/test-requirements.md \
           specs/mia/amendments/merge-g-v4-context/specs/mia/test-requirements.md \
           specs/mia/test-requirements.md specs/mia/deferred.md
   git commit -m "plan: CONTEXT test requirements installed, TD-120 done; approval records (owner)"
   ```
4. Verified status of the 29 moved items, when you set it (as for EDIT, VIEW and TRANSFER), in the four node files named above. Check the Status and History lines afterwards: `requirement-approve-drafts` writes History lines for Draft items only and can leave an in-force bracket behind (defect report `/home/maldun/Documents/requirement-mode-defect-sign-status.md`).
5. `git push -4 origin goal/v4.context`.

**Before the merge: ask the other sessions.** The post-merge hook in the `goal/v4` worktree refreshes the living MVP (new copy of the data, one full-model call at its start) and commits `current-state.md` on `goal/v4` by itself. Look at `ListAgents` and ask the sessions that use the living MVP or `goal/v4`, at least:
- **G-V4.TINY** (Validate running on the living MVP, D-819): no `/review`, smoke check or validation task may run during the refresh;
- **G-V4.BUILDER** (your own session, `goal/v4.builder`): its Implement waits for CONTEXT in `goal/v4` (FR-104); it should know when `goal/v4` moves;
- REPLAY and EDITPLUS, if they run then (they merge `goal/v4` later and share the page modules).

In the parent's worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4`), after their answers:

6. `git status` (nothing of another session), then `git merge --no-ff goal/v4.context`. Expected without conflict (see Checks). The hook then refreshes the living MVP.
7. `git push -4 origin goal/v4`.
8. Then a session records Commit `done` with the merge commit in CONTEXT's `goal.md`; Deploy: SMOKE-CONTEXT-001 read only on `mia_mia-data` with the next G-V4 build (D-863), or recorded otherwise. After the hook's refresh the living MVP shows CONTEXT: your look at Q-7 to Q-9 of T-06 (D-858) in real use.

## Notes for the other lines
- **BUILDER:** FR-104 reads the header's `budget` (IF-301 v6, REQ-GTB-061); its Implement may start once CONTEXT is in `goal/v4`. The pinned context graph and stale testbenches stay its open point (its `goal.md`).
- **EDITPLUS:** `demo.one` is the workflow graph EDIT's checks use since A-230; route 8 now answers a record check's refusal (`refused`, TD-120) beside the rules: its route 14 `copy-step` and the arrangement save meet both. IF-104 v3 cases TC-IF-104-33, 34 are its, 35 is CONTEXT's (D-693, D-785: whoever merges second resolves).
- **REPLAY:** CONTEXT changed the shared page modules `drawing.js` (`categoryColour`, `look`), `viewer.js`, `editor.js`, `edit-model.js`, `edit-panel.js`, `adapter.js`, `step-marks.js`, `graph.css` and added `context-look.js`, `legend.js`; REPLAY merges `goal/v4` after this and keeps both sides' behaviour.
