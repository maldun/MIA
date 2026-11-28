# Handover: G-V4.EDIT Plan, steps 1b to 3 done, A-210 apply script written; step 4 (red tests) next (2026-11-28)

For the session that writes EDIT's red tests (Plan step 4). Read `CLAUDE.md` and this file. It replaces `handover-2026-11-28-g-v4-edit-hls-done-cp25-next.md` for EDIT; `handover-2026-11-28-g-v4-context-plan-drafted.md` stays valid for CONTEXT, and the line handover `handover-2026-11-27-g-v4-line-transfer-deployed.md` for the other lines.

Ways of working: decisions as a questionnaire, recommended option first; full absolute paths; the owner signs and ticks, the agent never sets Approved; only the owner pushes (`git push -4`); reviews by thematic group; grep the review log before asking (D-429 case). **Step 4 runs in its own session, not the one that implements** (plan-phase step 4, TR-EDIT-007).

## State
| Line | Branch, worktree | State |
|---|---|---|
| EDIT (the core) | `goal/v4.edit`, `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` | high-level spec accepted (D-615); requirements 46 items in nine groups accepted (D-620 to D-629, D-660, D-661); test spec and TR-EDIT-001 to 010 accepted (D-662 to D-667); A-210 apply script written (`a64edb1b`). Not pushed |
| EDITPLUS | goal record only | Proposed; plans after EDIT's merge (D-608) |
| CONTEXT | `goal/v4.context` | plan text approved (D-648); red tests wait for RUN and EDIT's core |
| Prototype | `prototype/g-v4` | round 05 closed (D-616 to D-619, head `4e9b9777`) |

## Done this session (2026-11-28)
| Item | Where | Decision |
|---|---|---|
| Requirements (step 1b): REQ-API-069 to 078, REQ-WFM-172, REQ-GA-056 to 089, REQ-GA-043 changed | `goals/G-V4.EDIT/requirements.md` | D-620 (Discard asks), D-621 (leaving asks), D-622 (size: kept together), groups D-623 to D-629, D-660, D-661 |
| Model (step 2): `graphApiV2` and `workflowGraph` docs, new part `editorCore` (with the viewer's editor interface, finding 19) | `specs/mia/architecture.sysml` (hand part; the generated block follows once the owner approves the items) | – |
| Test spec (step 3): TC-IF-104-28 to 32, TC-API-071 to 080, TC-WFM-192, TC-GA-052 to 073, TC-GA-039 (changed), SMOKE-EDIT-001, VAL-EDIT-01; scenarios for every check | `goals/G-V4.EDIT/test-spec.md` | D-662 (`type` stays editable in the other-fields text), D-664 to D-666 |
| Test requirements TR-EDIT-001 to 010 | `goals/G-V4.EDIT/test-requirements.md` | D-663 (master tool message), D-667 |
| A-210 apply script (contract only, guard on v1 and v2 text); the draft marked agreed | `tools/apply_amendment_a210.sh`, `amendments/A-210/IF-104-graph-api.md` | D-612 |
| Number range: D-600 to D-629 used up, EDIT continues with D-660 to D-689 | goal record | D-660 |

## Waiting for the owner
- [ ] **Install A-210** (before step 4 starts; the red tests' contract header names v3):
  ```
  cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit
  bash tools/apply_amendment_a210.sh --report
  bash tools/apply_amendment_a210.sh --do
  git add contracts/IF-104-graph-api.md && git commit -m "plan: A-210 installed (owner): IF-104 v3 contract"
  ```
- [ ] Set the Status lines: the 46 requirements (look again at REQ-GA-073, its criterion changed by D-662), TR-EDIT-001 to 010, HR-001 to HR-009 and the approval box of the high-level spec; the CONTEXT plan gate (`goal/v4.context`, D-648); the EDITPLUS agreement boxes.
- [ ] Push: `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit && git push -4 -u origin goal/v4.edit` (and `goal/v4.context`, `prototype/g-v4` if not yet).

## Step 4 state (2026-11-28, same session)
Drafts written and checked in a scratch copy (`dcdc572e`, corrections `83b4bd06`): page interface note approved (D-668), TR-EDIT-004 and 007 corrected (D-669, D-670), A-211 approved (D-670), spec corrections D-671 to D-674. Waiting for the owner to install, in this order, from the worktree: `bash tools/apply_amendment_a210b.sh --do` (v3 mocks and contract suites; commit "plan: A-210 v3 mocks and suites installed (owner)"), `bash tools/apply_amendment_a211.sh --do` (TC-GA-039; commit "plan: A-211 installed (owner)"), `bash tools/apply_edit_red_tests.sh --do` (commit "test: EDIT acceptance tests (red)", tag `plan-baseline-edit`). Then step 5 (`plan.md`).

## Step 4: what to write (as planned; done above)
The agent cannot edit protected folders (`tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `contracts/`; deny rules in `.claude/settings.json`). As VIEW did (`tools/apply_view_red_tests.sh`, drafts in `goals/G-V4.VIEW/red-tests/`), write **drafts** and an **owner-run install script** for each part:

1. **The v3 mocks and contract suite (part of A-210):** drafts in `specs/mia/amendments/A-210/tests/`, installed by a second script `tools/apply_amendment_a210b.sh` (as A-170b, A-158b):
   - `tests/helpers/mocks/if_104_v3_graph_api.py` and `.mjs`: the v2 mocks (unchanged files) extended with routes 12 to 14, the v3 body fields and refusals; **every v3 route, `copy-step` included** (EDITPLUS's page checks use it, test-spec "Who writes which part"). The mock's `check` and refusals answer with reports of the real rule set, recorded by the suite (TR-EDIT-004).
   - `tests/acceptance/contract/test_if_104_v3_graph_api.py` and `.test.mjs`: TC-IF-104-28 to 32 = golden 9, 10, 13, 14, 15; real backend on files (and PostgreSQL for golden 14, TR-EDIT-003) and both mocks. Golden 11, 12 are EDITPLUS's, 16 CONTEXT's: leave them out.
   - The v2 suites and mocks stay byte-identical (TR-EDIT-007).
2. **A-211, VIEW's protected checks that change** (write `specs/mia/amendments/A-211-note.md` first, for the owner's approval as a plan amendment; drafts in `amendments/A-211/`; script `tools/apply_amendment_a211.sh`):
   - TC-GA-039 in `tests/acceptance/test_graph_view_browser.py`: extended walk (Edit, ten changes, Undo, Redo, Discard: only GET and `check`), REQ-GA-043 changed.
   - The expectations of `fixed: true` in `tests/js/graph-arrangement.test.mjs` and `tests/js/graph-viewer-arrange.test.mjs` (REQ-GA-064, D-618). Check first whether `tests/js/` is protected (it is not in the deny list; VIEW's notes call them VIEW's tests): if not protected, change them in an implementation task instead and say so in A-211.
3. **EDIT's red tests:** drafts in `specs/mia/goals/G-V4.EDIT/red-tests/`, script `tools/apply_edit_red_tests.sh`:
   - helpers: the golden store with `ctx.one`, `plan.b`, `odd.plan` (`put_unknown` copied from `proto_checks/cp22_check_fixtures.py` at `prototype/g-v4` `5106fd08`, TR-EDIT-002), the kind `demo` (`DEMO` of `proto_checks/cp21.test.mjs` at `808e486c`, TR-EDIT-009), an editor page helper on the v3 JS mock (as `tests/helpers/graph_view_page.mjs`).
   - backend: TC-API-071 to 080, TC-WFM-192 (Python, venv mia312).
   - page: TC-GA-052, 053, 055 to 057, 059, 061 to 065 (`node --test`, fake DOM, TR-EDIT-004).
   - browser: TC-GA-054, 058, 060, 066 to 073 (Playwright 1.64.1, Firefox, 1500 × 900, TR-EDIT-005).
   - smoke: SMOKE-EDIT-001 (GET only, TR-EDIT-010).
   - Each test mirrors its scenario (`# Given / # When / # Then / # And`), ID-first docstring with an `Example:` line, `@pytest.mark.req` / marker as the conventions say; `test_doc_check.py` passes. Delegate the typing to `local-coder` where the expected values are fixed by `test-spec.md` (plan-phase step 4).
4. **Minimal stubs** so the tests import and fail for the right reason (assertion or "not written", never `ImportError`): e.g. route stubs in `graph_api_v2.py` answering 501, an empty profile module, page stubs. Recalculate one expected value by hand and show it to the owner.
5. After the owner installed and committed the red tests: tag `plan-baseline-edit` (TR-EDIT-007 names it); then step 5, `plan.md` (tasks core first: v3 backend and guard, `change_header`, the read path, the viewer's editor interface, editor core, forms, layout B, the walks; packaging; at most about 8 tasks, D-622).

Facts to check from the machine, not from this file: the fixture IDs (`cp2.multi`: `var.in` → `step.write` → `var.out`, connections `e1`, `e2`; accounts in `tests/fixtures/graph_view/` are `anna` (owner) and `ben`, the golden examples use `owner` and `guest`); Playwright's version in `requirements-browser.txt`; the local `postgres:16` image.

## Next free numbers
EDIT: D-676 (range D-660 to D-689), A-212 (A-211 used), TC IDs as in `test-spec.md` (next free after it: TC-GA-074, TC-API-081, TC-WFM-193, TC-IF-104-33 is golden 11's, for EDITPLUS). CONTEXT: D-649, A-227, TD-99. Prototype: CP26 is round 06's; findings from 25, ASM-20.

## Start prompt (EDIT step 4)
> Continue the Plan of G-V4.EDIT with step 4 (red tests) in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-edit-step3-done-step4-next.md`, then `specs/mia/goals/G-V4.EDIT/test-spec.md`, `test-requirements.md`, `requirements.md` and `contracts/IF-104-graph-api.md` (v3, installed by the owner with `tools/apply_amendment_a210.sh`; if it still says v2, stop and ask). Load dev-workflow, plan-phase and local-coder. Check `ListAgents`. Write drafts and owner-run install scripts for the v3 mocks and suite (A-210b), the A-211 note and drafts, and EDIT's red tests, with minimal stubs so they fail for the right reason. No model runs. Do not push; hand the owner `git push -4`.

## Update: step 4 installed, step 5 drafted (2026-11-28)
The owner installed A-210b, A-211 and the red tests (`69993b7a`, `8a3c63b7`, `dc68a738`, tag `plan-baseline-edit`). `goals/G-V4.EDIT/plan.md` is drafted (T-01 to T-07), task cut accepted (D-675), waiting for the owner's plan gate and the Status lines.

### Start prompt (EDIT Implement, after the plan gate)
> Implement G-V4.EDIT task T-01 in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit` (branch `goal/v4.edit`). Read `CLAUDE.md`, `specs/mia/goals/G-V4.EDIT/plan.md` (T-01), `requirements.md` (REQ-API-069 to 073), `test-spec.md` (TC-IF-104-28, 29, TC-API-071 to 074), `test-requirements.md` and `contracts/IF-104-graph-api.md` (v3). Load dev-workflow and implement-phase. Check `ListAgents`. Test first; the protected tests are fixed at `plan-baseline-edit`. No model runs. Commit once per task; do not push, hand the owner `git push -4`.
