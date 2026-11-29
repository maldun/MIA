# Merge request: G-V4.EDIT, the editor core in the graph app

**Goal:** G-V4.EDIT (subgoal of G-V4, supervised)   **Branch:** `goal/v4.edit` → `goal/v4` (no version, no tag: a subgoal merge)
**Accepted by:** Stefan Reiterer (owner)   **Merged by:** the owner (agents hold no integration rights)
**TLS:** `specs/mia/goals/G-V4.EDIT/top-level-spec.md` (FR-68 to FR-73, FR-91, FR-92; NFR-18, NFR-19)   **HLS:** `specs/mia/goals/G-V4.EDIT/high-level-spec.md` (HR-001 to HR-009)
**Goal record:** `specs/mia/goals/G-V4.EDIT/goal.md`   **Plan:** `specs/mia/goals/G-V4.EDIT/plan.md`   **Page interface note:** `specs/mia/goals/G-V4.EDIT/page-interface-note.md`
**Verification report:** `specs/mia/goals/G-V4.EDIT/verification-report.md` (first Verify `0f1e202e`; re-verify of T-08 and A-213 `c86523ba`; both boxes ticked by the owner `b28ce4e5`)
**Implementation log:** `specs/mia/goals/G-V4.EDIT/implementation-log.md`
**Interface:** IF-104 v3 (`contracts/IF-104-graph-api.md`; A-210 with A-226, joint amendment at `G-V4/goal.md`; A-213)
**Drafted:** 2026-11-29 by the agent (Commit phase); Merge: [ ] the owner

## What EDIT delivers
- **OC-1, OC-2:** the owner edits a workflow graph in the graph app (layout B: a side panel right of the picture) and keeps it as a new version; a change that breaks a graph rule is shown in the rule report, and Keep stays disabled with the rule named (REQ-GA-056 to 069, 090). The page writes only on Keep and Restore (REQ-GA-043 changed).
- **OC-4:** undo and redo, one change at a time; nothing is kept or recorded before Keep (REQ-GA-063).
- **OC-5:** the forms come from the backend's profile of the kind (route 12 `kinds`, route 13 `toolbox` of IF-104 v3): known fields as checked form fields, the other fields as JSON text (REQ-GA-072 to 077; REQ-API-069 to 073).
- **OC-6:** another account sees no editing control, and every changing route refuses it (REQ-GA-086; REQ-API-032 to 034 in force; TC-API-079).
- **OC-9:** a kind the editor cannot change (a context graph until CONTEXT's merge, a kind the program does not know) is shown read-only with the reason, and save and restore refuse it (REQ-GA-078; REQ-API-074, 075; REQ-WFM-172: a stored graph of an unknown kind can be read).
- Every kept version is explained: header changes are entries (`change_header`, REQ-API-077, 078). Restore from the history (REQ-GA-070, 071). The status bar shows the edit state `editing`, `editable` or `read-only` (REQ-GA-017 changed, A-213).

## Commits per task
| Task / item | Commit(s) | Requirements |
|---|---|---|
| A-210 (IF-104 v3 contract; v3 mocks and suites) | `a64edb1b`, `fc5fd66b` (owner), `e88f25c1`, `69993b7a` (owner) | IF-104 v3 |
| Plan step 4: page interface note, A-211 (VIEW's TC-GA-039), red tests | `faa00b29`, `e2443337`, `dcdc572e`, `83b4bd06`, `8a3c63b7` (owner) | – |
| Plan gate | `aba03337`, `aa9928e1`, `cfb77cd6` | – |
| T-01 kinds and toolbox | `c3c676ba` | REQ-API-069 to 073 |
| T-02 guard, header fields, `change_header`, read path | `dadb7e4c` | REQ-API-074 to 078, REQ-WFM-172 |
| T-03 the viewer's editor interface and the drawing | `9e383579`, merged `b1a3c1d2` (D-676) | REQ-GA-059, 064 |
| T-04 editor core | `88b4f7ce` | REQ-GA-056 to 069, REQ-GA-043 (changed) |
| T-05 restore, forms from the profile, kinds the editor cannot change | `95b69220` | REQ-GA-070 to 078 |
| A-212 (Tab past the last control in headless Firefox, D-679) | `ba7bb976`, `c90eea6a`, `0dc5bc6e` (owner) | – |
| T-06 layout B, look, keyboard, owner only, text | `792d532b` | REQ-GA-079 to 087 |
| T-07 walks, smoke check, packaging | `f3e022ec` | REQ-GA-088, 089 |
| Verify (D-680 to D-683) | `0f1e202e`, `a99aa1c3` | – |
| A-213 (one check at Edit, the edit state, IF-104 v3 `change_header`, TD-120) | `542ecfe6`, `1176404a`, `20974169` (owner), `6cab4776` (owner), `e98798a5` (owner) | REQ-GA-090, REQ-GA-017 (changed) |
| T-08 one check at Edit, the status bar's edit state | `029ac34e` | REQ-GA-090, REQ-GA-017 (changed) |
| Re-verify (D-685), sign-off | `c86523ba`, `402fd719`, `b28ce4e5` (owner) | – |
| Commit phase: `goal/v4` merged in | `9207abb6` | – |
| Commit phase: requirements and checks moved into the node files; D-685 | `5a3b0b0c` | all 48 |
| Commit phase: test requirements staged, owner script; records | `923c6617` | TR-EDIT-001 to 010 |

The other commits are Plan steps, handovers, approvals and model regeneration (`docs:`/`plan:`). One commit per task (T-01 to T-08) plus T-03's merge; the history is kept as it is: no squash, no rebase.

## Requirements implemented
46 new, 2 changed (48 items). From this merge on, the node files are the source:
- `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md`: REQ-API-069 to 078 (groups BE, CH, with EDIT's terms)
- `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`: REQ-WFM-172 (group RD)
- `specs/mia/nodes/N-5-graph-app/requirements.md`: REQ-GA-056 to 090 (groups EC, RS, FP, LY, SC, AC); REQ-GA-043 and REQ-GA-017 changed in place (node group and the Verified status kept, History extended, as RUN did for REQ-WFM-110 to 115)

plan.md's "At the merge" named REQ-GA-056 to 089; REQ-GA-090 came by A-213 in group EC and moved with them. The Status lines of the moved items stay Approved until the owner sets Verified. **REQ-GA-090 is Draft:** D-685 (Q-8) wrote "Not checked yet." (`[data-rules-unchecked]`, while the start check runs or after it failed) into its text and criterion, for the owner's approval. REQ-GA-073 and HR-008 (`high-level-spec.md`) carry `Relaxed: TD-120` with a Target (D-684, as D-502 for TD-91 to TD-95).

Checks: TC-IF-104-28 to 32 and TC-API-071 to 080 into N-2.1's test spec, TC-WFM-192 into N-2.3's, TC-GA-052 to 075 and SMOKE-EDIT-001 into N-5's, each in the section "Test cases of G-V4.EDIT" with their edge inputs and scenarios; TC-GA-039 (changed) replaces VIEW's row and scenario in place. The contract scenario of TC-IF-104-28 to 32 is split into one per check, same texts (as RUN did for TC-IF-301-35 to 39). SMOKE-EDIT-001 went into N-5's test spec beside VIEW's SMOKE-VIEW-002, with its scenario, not into the root test spec that plan.md named: the root test spec has no scenarios section, so the row there would have no scenario (M39).

## Plan amendments
A-210 (IF-104 v3, joint amendment at the parent, with A-226), A-211 (VIEW's TC-GA-039), A-212 (headless Tab), A-213 (REQ-GA-090, REQ-GA-017 changed, IF-104 v3 interpretation, TD-120). Joint amendments marked applied in `specs/mia/goals/G-V4/goal.md` (A-210, A-211, A-213; A-213 changes IF-104 v3, which CONTEXT's T-04 builds on).

## Decisions
D-600 to D-629, D-660 to D-685 (EDIT's ranges). Verify: D-680 (V-1, V-2 deferred as TD-120), D-681 (V-3, A-213), D-682 (V-4, V-5, V-9), D-683 (V-6), D-684 (A-213 open points, TD-120's number and place), D-685 (re-verify Q-8 to Q-10). No new decision in this Commit; next free D-686.

## Frozen requirements unchanged
`goal_check.py --spec-dir specs/mia --parent-ref goal/v4`: no frozen requirement changed against `goal/v4` (no GL5 line beyond G-V2's known IF-203 and IF-301 lines). ERROR lines 191 (173 at the merge commit `9207abb6`): 20 new GL2 lines at G-V4 for the moved EDIT items with HR parents (REQ-API-069 to 078, REQ-GA-056 to 090, REQ-WFM-172 not listed by ID in G-V4's scope), the same kind that RUN's and RULES' moved items show; REQ-GA-043's GL2 line is gone, and so is GL6 for EDIT's Verify.

## Agent changes
None. EDIT changes no prompt, skill, pipeline, model call, tool or model pin; no eval subset was run, no baseline changes.

## Verification result and deviations
- Verified with accepted deviations (both boxes ticked). V-3 closed by A-213 and T-08; V-5 (status bar) closed; V-9 written into IF-104 v3 (A-213); V-4 and the rest of V-5 accepted (D-682); V-6 tidied or left to the owner (D-683).
- V-10 and V-11 written down in this Commit (D-685): REQ-GA-090's text (Draft) and two lines of `page-interface-note.md` (`showEditState` in section 2, `[data-rules-unchecked]` in the `rules` part of section 3, History line), for the owner's approval.
- V-7 (Info, open): REQ-GA-078's text says "without Edit or Restore", its criterion and TC-GA-065 say "Edit disabled", and the page shows Edit disabled with the reason. The report proposed "Phase 2 wording at the merge"; no decision names it, so the text is unchanged here (question 1 below).
- V-8 closed by the move (the 22 trace errors and the model block).

## Known limitations (open deferrals)
- TD-120: a record check's refusal (`schema_break` after a type change, an empty `toolbox_id` once CONTEXT's REQ-GTB-067 is in) shows only on Keep, not in the rule report while editing (V-1, V-2). Relaxes HR-008 and REQ-GA-073. Trigger: the Plan of CONTEXT's T-04, or 2026-12-31.
- TD-91 to TD-94 are G-V4.EDITPLUS's (D-608), not changed here.

## Checks on the branch after the update (2026-11-29, venv `mia312` Python 3.12, node 22.22.0, Playwright 1.64.1 with Firefox; no model runs)
| Check | Result |
|---|---|
| Update with the target | `goal/v4` (`4b543041`, 82 commits) merged in at `9207abb6`. Conflicts: `specs/mia/architecture.sysml` (two doc blocks, both sides kept), `specs/mia/deferred.md` (goal/v4's file with TD-120 appended, written by the owner; checked: equal to that, nothing else). `git diff b28ce4e5 9207abb6` equals `git diff <merge base 1a0aefed> goal/v4` in every file except `architecture.sysml` (the resolution) |
| Unit suite | 2690 tests OK (skipped 4, expected failures 2), alone; again inside `tools/regress.sh`: 2690 OK |
| Acceptance scripts (`tools/regress.sh`) | 81 of 83 OK, among them `test_edit_backend.py`, `test_graph_edit_browser.py` and `test_graph_view_browser.py` in headless Firefox (not skipped), IF-104 v1 to v3, IF-301 v1, v2, v4, v5. Red only the two known on `goal/v4`: `test_decide_guard.py`, `test_judge_calibration.py` (`behaviour.FUNCTIONS`, G-V3.REPORT F-3) |
| PostgreSQL, IF-102 contract | `test_storage_postgres.py` 45 OK; `contract_postgres.sh` 12 OK |
| JavaScript | `tests/js`, `tests/acceptance`, `tests/acceptance/contract`: 375 tests, 346 pass, 0 fail, 29 skipped (the real side of the IF-104 JS suites, run by the Python suites) |
| Model | `gen_node_requirements_model.py`: 792 node requirements; `check_sysml_model.py` OK; `check_sysml.sh` 4 files, 0 errors, 0 warnings |
| Traceability | at the merge commit: 608 ERROR lines, 22 about EDIT (V-8). Now in `specs/mia`: 628 (EDIT's checks wait for their test requirements). Scratch copy after `apply_merge_g_v4_edit.sh --do`: **597**, 11 about EDIT (question 2) |
| Eval subset | not run: no prompt, skill, pipeline or model pin changed |

## What the owner does by hand
In this worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit`, branch `goal/v4.edit`):
1. `bash tools/apply_merge_g_v4_edit.sh` to see the diff (`--report` gives the readable form), then `bash tools/apply_merge_g_v4_edit.sh --do`. It prints 11 trace errors about EDIT (see question 2).
2. `git add specs/mia/test-requirements.md && git commit -m "plan: EDIT test requirements installed"`
3. Approvals for the D-685 changes (Draft, yours to set): REQ-GA-090 in `specs/mia/nodes/N-5-graph-app/requirements.md` (Status Draft, its History line names D-685); the History line of `specs/mia/goals/G-V4.EDIT/page-interface-note.md` (the 2026-11-29 Commit entry).
4. Stale approval records (D-683, D-685 Q-10; `requirement-sign` does not find these lines yet), each to edit by hand:
   - `specs/mia/amendments/A-213-note.md:3` and `specs/mia/amendments/A-212-note.md:3`: "Status: **drafted** …", although both boxes are ticked
   - `specs/mia/goals/G-V4.EDIT/page-interface-note.md`, History: "amendment A-213 (drafted, …)"
   - History lines that do not name the approval: REQ-GA-017 (changed) (now in `specs/mia/nodes/N-5-graph-app/requirements.md`, and `specs/mia/goals/G-V4.EDIT/requirements.md`), REQ-GA-067 (N-5 and the goal file), TR-EDIT-001, 004 and 007 ("back to Draft for the owner to approve again", in the goal's protected `test-requirements.md` and in the staged draft `specs/mia/amendments/merge-g-v4-edit/specs/mia/test-requirements.md`; edit the draft before step 1 so the installed file is right)
   - the header Status lines of `specs/mia/goals/G-V4.EDIT/plan.md`, `requirements.md`, `test-spec.md`, `test-requirements.md` ("Draft …")
   - the plan gate's date: `specs/mia/goals/G-V4.EDIT/plan.md:116` ("Date:" is empty)
   - (line numbers: REQ-GA-017 at `specs/mia/nodes/N-5-graph-app/requirements.md:221`, REQ-GA-090 at `:724`, REQ-GA-067 at `:789`; the interface note's History at `page-interface-note.md:84` and `:85`)
5. Verified status of the 46 moved items and the two changed ones, when you set it (as for VIEW and TRANSFER).

In the parent's worktree (`/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4`):

6. `git status` (nothing of another session), then `git merge --no-ff goal/v4.edit`. `goal/v4` has 8 commits that this branch does not have yet (`7e20cfbb` FB-10 to `b285b081`, documents only: FB-10, G-V4's `plan.md`, handovers, `review-log.md`); none touches a file this branch changed since `9207abb6`, and `git merge-tree goal/v4 goal/v4.edit` shows no conflict.
7. `git push -4` (from both worktrees, as you push).
8. Then this session records Commit `done` with the merge commit in EDIT's `goal.md`; Deploy: SMOKE-EDIT-001 runs with the next deployable G-V4 build (it needs the two session cookies, TR-EDIT-010), as RUN's.

## Notes for the other lines
- CONTEXT (`goal/v4.context`): merge `goal/v4` after EDIT (conflict expected in `read_graph` of `graph_model.py`: EDIT's `_member_tables` and unknown-kind read vs. T-03's `_header`; keep both). Then Plan step 4 part 2 (TC-API-069, 070, TC-GA-042 to 051 on EDIT's modules and IF-104 v3 with A-213), then T-04. TD-120's trigger is CONTEXT's T-04 Plan. CONTEXT fills the `context` profile and switches the field lists to IF-301 v6 (D-614 (2)).
- EDITPLUS: the arrangement save (REQ-GA-043 changes again), `copy-step` (route 14; golden 11, 12 are its plan's), the live store, TD-91 to TD-94.
- REPLAY's Implement and EDITPLUS's Plan may start (`specs/mia/handover-2026-11-29-g-v4-lines-edit-context-replay-code.md`).

## Open questions
1. V-7: change REQ-GA-078's text to "Edit disabled with the reason, no Restore" (its criterion and the page), or keep the text?
2. trace_check does not expand ranges in `Applies to:` ("TC-API-071 to TC-API-080"), so after the install 10 checks still show "no test requirement applies" (TC-API-072, 074, 076, 077, 079, TC-IF-104-29, 30, TC-GA-056, 062, 068), although TR-EDIT-001 to 003 name them by range. Write the ranges out in the staged draft (same checks, a protected text change you install), or leave it for a trace_check fix? The 11th error is HR-008's test marker in `tests/acceptance/test_edit_backend.py` (HR-008 lives in the goal's high-level spec, not in a requirements.md); it was there before the merge too.
3. The witnesses of G-V4's accepted cases AC-019 to AC-022, AC-024, AC-025 and AC-036 (`specs/mia/goals/G-V4/accepted-cases.md`) are still "–". Proposal: AC-019 TC-GA-053, TC-GA-054; AC-020 TC-GA-055, TC-GA-057; AC-021 TC-GA-059, TC-GA-073; AC-022 TC-GA-061, TC-IF-104-24 (REQ-API-041; its Detail covers "nothing restored"); AC-024 TC-GA-056; AC-025 TC-GA-062, TC-GA-063; AC-036 TC-GA-070, TC-API-079. Fill them so?
