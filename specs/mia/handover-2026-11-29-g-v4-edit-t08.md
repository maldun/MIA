# Handover: G-V4.EDIT Verify done, A-213 drafted, next T-08 (2026-11-29)

Follows `handover-2026-11-29-g-v4-edit-implement-done-verify-next.md`. Branch `goal/v4.edit`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit`. Supervised; one task per session.

## Done
- Verify (fresh reviewer): `specs/mia/goals/G-V4.EDIT/verification-report.md`, commit `0f1e202e`; proposal "verified with accepted deviations"; sign-off box empty. Findings V-1 to V-9.
- The owner's decisions (`specs/mia/review-log.md`, `a99aa1c3`, `1176404a`):
  - D-680: V-1 (a step kept without a tool) and V-2 (record refusals shown only on Keep) accepted for now; deferral **TD-120** (target: route 8 also reports the record check's refusal), fixed after EDIT's merge.
  - D-681: V-3, Edit sends one check at the start (A-213, T-08).
  - D-682: V-4, V-5 accepted, except the status bar's "read-only" (A-213, T-08); V-9 written into IF-104 v3 (A-213).
  - D-683: V-6 tidied where they are not approval records.
  - D-684: the edit-state words `editing` / `editable` / `read-only` accepted; EDIT's deferral block is TD-120 to TD-129 (D-560 gave TD-100 and up to MIGRATION).
- A-213 drafted (`542ecfe6`, renumbered `1176404a`): note `specs/mia/amendments/A-213-note.md`, drafts under `specs/mia/amendments/A-213/`, script `tools/apply_amendment_a213.sh`.
  - New REQ-GA-090 (start check), check TC-GA-074; changed REQ-GA-017 (the edit state in the status bar), check TC-GA-075; TC-IF-104-32 / golden 15 extended with the `change_header` interpretation, both v3 mocks changed to match the real backend; TD-120; TR-EDIT-001, 004, 007 back to Draft (the owner approves).
  - The drafting agent's runs (scratch copy, feedback only): TC-GA-074 and 075 red on today's code, the other 11 page checks green; TC-IF-104-32 15/15 with the drafted mocks (mock, files, PostgreSQL); node suite 341 pass, 2 fail (the two new), 29 skipped; a throw-away fix made all 13 page checks green.

## Before T-08 (the owner)
1. Read `specs/mia/amendments/A-213-note.md`; set REQ-GA-090, REQ-GA-017 (changed), TC-GA-074, 075 and TR-EDIT-001, 004, 007 to Approved in Emacs; tick the note's box.
2. Install and commit. The script writes eight paths, all named here:
```
cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit
bash tools/apply_amendment_a213.sh --report
bash tools/apply_amendment_a213.sh --do
git add contracts/IF-104-graph-api.md tests/helpers/mocks/if_104_v3_graph_api.py tests/helpers/mocks/if_104_v3_graph_api.mjs \
  tests/acceptance/contract/test_if_104_v3_graph_api.py tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs \
  tests/acceptance/graph_edit_page.test.mjs specs/mia/goals/G-V4.EDIT/test-requirements.md specs/mia/deferred.md \
  specs/mia/goals/G-V4.EDIT/requirements.md specs/mia/goals/G-V4.EDIT/test-spec.md specs/mia/amendments/A-213-note.md
git commit -m "plan: A-213 installed (owner)"
git status --short    # must be empty
```
3. TD-120's Sign-off box in `specs/mia/deferred.md` is yours to tick.
4. Still yours from D-683: A-212's note status ("drafted"), the History lines of TR-EDIT-007 and REQ-GA-067 (re-approved in `8f5c9bcd`, `8ffaf224`), the header Status lines of the plan files, the plan gate's date (`plan.md`).

## T-08 (plan.md)
- Implements REQ-GA-090 (D-681, V-3) and REQ-GA-017 changed (D-682, V-5). V-9: nothing in the product (the real backend already does it; only the mocks change, by the install).
- Tests to turn green: TC-GA-074, TC-GA-075 (`tests/acceptance/graph_edit_page.test.mjs`); TC-IF-104-32 stays green (mocks, files, PostgreSQL); TC-GA-021 and every other VIEW and EDIT check stay green.
- Touches: `graph_app/editor.js` (`edit()` sends the start check through the path of REQ-GA-061 and resolves after its answer; until a check answered the panel says neither a rule nor "No rule is broken."; today at lines ~208 and ~325), `graph_app/store-note.js` (`graphStatus`, today always ending in `· read-only`) and `graph_app/viewer.js` (writes it at lines 35, 129, 172).
- Must not touch: protected material; the backend (`graph_api_v2.py`, `graph_profiles.py`); TD-120's target (after EDIT's merge).
- Done when: the listed tests green; a TR-EDIT-006 run logged in `implementation-log.md` (start check removed -> TC-GA-074 fails; status word fixed to `read-only` -> TC-GA-075 fails); whole node suite (`node --test "tests/js/*.test.mjs"` plus acceptance and contract `.mjs`), the IF-104 v1 to v3 suites, `tests/acceptance/test_graph_edit_browser.py` (Firefox, 3 runs) and VIEW's browser checks green; unit suite with `/home/maldun/prog/Python/venvs/mia312/bin/python -m unittest discover -s tests`, not at the same time as the acceptance loop (`mia.log`).

## After T-08
1. Short re-verify by a fresh reviewer: the diff since `0f1e202e`, the A-213 checks, the protected-material diff with A-213's exceptions (TR-EDIT-007).
2. The owner signs the verification report (signed after T-08 and the re-verify, D-681).
3. EDIT's Commit into `goal/v4`. Then CONTEXT merges `goal/v4` (expect a small conflict in `read_graph` of `graph_model.py`: EDIT's unknown-kind read vs. CONTEXT T-03's `_header`; keep both), Plan step 4 part 2, CONTEXT T-04. REPLAY's Implement and EDITPLUS's Plan may start after EDIT's merge too.

## Numbers
EDIT: next decision **D-685** (range ends D-689); amendments: A-210 to A-213 used up, a further one needs a new block from the owner; deferrals TD-121 (block TD-120 to TD-129).

## Start prompt (T-08, after the install)
```
Implement G-V4.EDIT T-08 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-edit.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-edit-t08.md, specs/mia/goals/G-V4.EDIT/plan.md (T-08),
specs/mia/amendments/A-213-note.md and implementation-log.md; load dev-workflow and implement-phase.
Check first that A-213 is installed (git log shows "plan: A-213 installed") and TC-GA-074, 075 are red; stop if not.
Next free decision D-685, deferral TD-121; no amendment number is free. Do not push.
```
