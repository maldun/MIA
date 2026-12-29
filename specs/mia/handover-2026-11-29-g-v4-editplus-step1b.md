# Handover: G-V4.EDITPLUS Plan step 1b, the requirements (2026-11-29, written ahead)

For the session after EDITPLUS's step 1a. Branch `goal/v4.editplus`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus`. Written while step 0 waits for the owner's Status and step 1a is not started: check every fact against the repository. Earlier handovers: `handover-2026-11-29-g-v4-editplus-plan.md`, `handover-2026-11-29-g-v4-editplus-step1a.md` (both on `goal/v4`).

## Preconditions (stop if one fails)
1. `specs/mia/goals/G-V4.EDITPLUS/goal.md` Status Agreed by the owner (step 0; D-780 to D-786 recorded, `40bcfbf8`).
2. `specs/mia/goals/G-V4.EDITPLUS/high-level-spec.md` approved by the owner (its box ticked, HR items Approved), its step-1a questions answered and recorded as decisions in EDITPLUS's block (D-780 to D-809; next free after step 1a's).

## What step 1b writes: `specs/mia/goals/G-V4.EDITPLUS/requirements.md`
Form as REPLAY's (`git show goal/v4.replay:specs/mia/goals/G-V4.REPLAY/requirements.md`: terms table, groups table with review suggestions, assumptions, "not covered here") and EDIT's: atomic EARS requirements (one "shall"), each with Level, Subject, Group, Text, Rationale, Parent (an HR item of EDITPLUS's high-level spec, or an FR of EDIT's top-level spec), Priority, Verification method, an exact Acceptance criterion, `Verified by: – (step 3)`, Status Draft, History.

Groups to expect (about 5 to 7 each; the high-level spec decides):
- **AR, the arrangement saved** (FR-74, OC-1): when the page saves, everyone sees it, no new version; with EDIT's editing session; REPLAY keeps places during a playback and saves nothing (D-696).
- **CP, a step copied into another graph** (FR-94, OC-2): page side of route `copy-step` (A-210: refusals 409 `name_taken`, 422 `same_graph`, kind mismatch); the copy has its own history.
- **BE, the backend of `copy-step`** (N-2.1, REQ-API-…): only if step 1a puts it here; IF-104 v3 already fixes the route; golden 11 and 12 corrected by joint amendment (D-673, TC-IF-104-33, 34) in step 3.
- **LS, writes to the live store and read-only** (FR-95, OC-3, D-781): writes go to the live store of the MIA the owner works in; read-only when `store.live_reachable` is false or the account is not the owner, saying so; the living MVP writes its own copy (D-750). **REQ-GA-017** (Verified, VIEW's, changed by A-213: the edit state) gets one more `read-only` case (live store unreachable): a changed approved item, Draft with the in-force pattern (below).
- **VF, the four viewer fixes** (OC-4; TD-91 to TD-94): changes of VIEW's **REQ-GA-045, 027, 037, 021** to their Targets; each a changed approved item.

**Changed approved items** use EDIT's and CONTEXT's pattern: `Status: Draft (proposed change; in force until it is approved: <the approved text>)` with a History line naming the decision; the generated model block lacks them until the owner approves (say so).

**IDs:** new page requirements **REQ-GA-140 and up** (D-706; REPLAY holds 091 to 139); new API requirements: the next free REQ-API on every branch (`git grep` over all branches; EDIT ended at REQ-API-078, CONTEXT took 067, 068); storage requirements, if any: the next free REQ-SLY. Check before writing.

## Checks
`req_lint.py` (L0/L1, with `specs/mia/glossary.md`), `req_graph.py` on the goal folder, `trace_check.py` and `goal_check.py` (new findings only).

## Review with the owner (batched)
Prepare the batches with `req_review.py --spec-dir specs/mia/goals/G-V4.EDITPLUS --tests-dir tests next` (group by group, 5 to 7), record no verdict yourself. Verdicts are recorded as D-rows in `specs/mia/review-log.md` (as REPLAY did, D-707, D-708), not in a goal-folder review log. **Mind:** `M-x requirement-approve-drafts` sets every Draft item of a file at once (REPLAY's owner approved all 44 that way, D-708), and it writes no History entry for the approval (a requirement-mode defect, reported): after the owner's approval, the History lines need "approved by the owner on <date>" by hand or by a patch the owner applies.

## Then
Stop at the owner's step-1b gate with: the groups and batches with IDs, the checker results, and a questionnaire (recommended option first) for anything the requirements had to decide that the high-level spec leaves open. Grep the review logs of all branches first. Step 2 (model) and step 3 (test spec) follow, as REPLAY did.

## Numbers
EDITPLUS: D-780 to D-809 (D-787 next after step 0, unless step 1a took more), A-270 to A-279, TD-130 to TD-139, REQ-GA and TC-GA from 140, TR-EDITPLUS-nnn.

## Start prompt
```
Continue Phase 2 (Plan) of G-V4.EDITPLUS with step 1b in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus
(branch goal/v4.editplus). Read CLAUDE.md, /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-11-29-g-v4-editplus-step1b.md,
specs/mia/goals/G-V4.EDITPLUS/goal.md and high-level-spec.md, and EDITPLUS's decisions in specs/mia/review-log.md;
load dev-workflow and plan-phase. Check that the goal is Agreed and the high-level spec approved; stop if not.
Draft requirements.md, run the checks, prepare the batches, stop at the gate with a questionnaire. Do not push.
```
