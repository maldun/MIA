# Merge request: G-V4.REPLAY, the record of changes shown, played back and compared in the web app

**Goal:** G-V4.REPLAY (subgoal of G-V4, supervised)   **Branch:** `goal/v4.replay` → `goal/v4` (no version, no tag: a subgoal merge)
**Accepted by:** Stefan Reiterer (owner)   **Merged by:** the owner (agents hold no integration rights)
**HLS:** `specs/mia/goals/G-V4.REPLAY/high-level-spec.md`   **Goal record:** `specs/mia/goals/G-V4.REPLAY/goal.md`   **Plan:** `specs/mia/goals/G-V4.REPLAY/plan.md`
**Verification report:** `specs/mia/goals/G-V4.REPLAY/verification-report.md` (first Verify 2026-12-06; re-Verify 2026-12-06; report commit `363c9927`; verdict ticked by the owner: verified with accepted deviations)
**Implementation log:** `specs/mia/goals/G-V4.REPLAY/implementation-log.md`
**Drafted:** 2026-12-06 by the agent (Commit phase, head `0e797b8f`); Merge: [ ] the owner

## What REPLAY delivers
In the web app (`graph_app/`): the list of changes of a kept version (who, when, what, value before and after, start version, reason), playback of any span of versions step by step forward and back with the picture following and each version boundary marked, named jumps for a version kept before the record and for a restore, a comparison of two versions with the three marks, the path to any version from the earliest, read-only records, and the same playback after a move between the live store and files (OC-1 to OC-5).

## Requirements implemented
REQ-GA-091 to REQ-GA-135 (45), checks TC-GA-076 to TC-GA-112, TR-REPLAY-001 to 014, SMOKE-REPLAY-001, VAL-REPLAY-01. They are still in the goal's `requirements.md` and `test-spec.md` (not moved into the node files).
Status: REQ-GA-135 is Verified (owner, `1af65f4a`). The other 44 are Approved; the owner sets their Status in Emacs.

## Commits per task
| Task | Commit(s) | Requirements |
|---|---|---|
| Plan gate (TR-REPLAY-013, A-250 approved) | `ebe9d204` | – |
| T-01 the change list, Node runner of `plant_defects.py` | `99ac38d4` | REQ-GA-091 and following of the list group |
| T-02 playback step by step | `8ca82e32` | playback group (D-719) |
| T-03 span, jumps, check at each boundary | `907ce639`, `b02f7875` (D-842) | incl. REQ-GA-109, REQ-GA-110 |
| T-04 the comparison | `92bbf7fb` | comparison group |
| T-05 layout, keyboard, read only | `8a820e7c` | – |
| T-06 contract check, seeded measure, move | `5c11ca9b` | REQ-GA-128 to 131 |
| T-07 end to end, smoke once, packaging | `2b5dc56e` | REQ-GA-132 to 134 |
| Verify fixes F-1, F-5, F-2, F-3, F-4 | `37341c22`, `ee83ccda`, `fb4e85dd`, `0dd081b4`, `6fdff95c` | REQ-GA-120, 127, 100, 116, 135 |
| A-254 installed; owner's correction | `9301d352`, `22fdbc00` | REQ-GA-135, TC-GA-112 |
| Verdict, REQ-GA-135 Verified | `363c9927`, `1af65f4a` | – |

One commit per task (T-01 to T-07). The other commits are handovers, decisions (`docs:`) and merges of `goal/v4`. The history is kept: no squash, no rebase.

## Plan amendments
A-250 (red tests, TR-REPLAY-013), A-252 (End stays in the playback, D-848, FB-016), A-253 (REQ-GA-135 and TC-GA-112, D-849), A-254 (model lines and the TR-REPLAY-001 row). No joint amendment of a frozen requirement.
Decisions: D-690 to D-719, D-840 to D-849.

## Verification
**Result: verified with accepted deviations; the owner ticked the verdict.**
- First Verify 2026-12-06 found F-1 to F-7. Fixed, each with a check: F-1 multi-selection remembered, F-5 late Start/Compare reads dropped while editing, F-2 hexagon mark colour, F-3 confirmed-by line in a playback (REQ-GA-135), F-4 planted defects of T-02 and T-05 refreshed. F-6 closed by the owner as no finding. F-7 info.
- Re-Verify closed all. N-1 (model lines) and N-2 (TR row) closed by A-254 and the owner's correction (TC-GA-112 left out of TR-REPLAY-007).
- The owner walked the three acceptance walks again on the fixed branch on 2026-12-06, as expected (`363c9927`).

## Frozen requirements unchanged
`goal_check` with `--parent-ref goal/v4` shows only the goal-record rows GL3 and GL10 of G-V4.REPLAY, plus 15 errors (FR-76 to 81, NFR-14, NFR-20 are not items of `top-level-spec.md`; the same class as other goals: VIEW 41, EDIT 16, CHATPIPE 30). Total 358 errors against 343 on `goal/v4` (REPLAY's `goal.md` was not there when the base was taken). No frozen requirement changed.

## Agent changes
None: no prompt, skill, pipeline, model call, tool or model pin. No eval subset.

## Checks on `0e797b8f` (stages 1 to 3)
| Check | Result |
|---|---|
| Unit suite | 2835 OK (4 skipped, 2 expected failures) |
| Acceptance loop | 87 of 89 files exit 0; the 2 reds are the known V-9 (`tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`), outside REPLAY |
| JavaScript `tests/js` | 386 of 386 |
| Acceptance and contract `.mjs` | 139 run, 109 pass, 30 skipped, 0 fail |
| Browser tests | replay 9, view 8, edit 11, green |
| `check_sysml_model.py` | OK |
| `check_sysml.sh` | 0 errors, 0 warnings |
| `trace_check.py` | 588 errors, equal to the base; none on REQ-GA-091 to 135 or TC-GA-076 to 112; warnings 1113 against 1065 (the REPLAY ones are the path-warning class "in architecture.sysml but not in requirements.md", not compared per ID) |
| Not run | static and security tools, `quality_check`, SMOKE-REPLAY-001 re-run, `binding_check` |

## Resolved feedback items
- FB-016 (End, then Back switched the playback off): fixed by A-252.
- FB-017: closed, no finding (two added steps give one version).
- Description changes: the editor has no description control in this build; replay and comparison handle description changes (27 JS tests).

## Known issues / accepted deviations
- F-2 is a judgment call (the mark colour over the accent colour); accepted.
- TR-REPLAY-007 does not list TC-GA-112 (the owner; it runs on a stand-in api).
- The `graph_app` modules carry no version field (note in `implementation-log.md`).
- The untracked `specs/mia/brief-replay-t06.md` is not part of the merge.

## Conflict resolutions
- Merge of `goal/v4` 2026-12-02 (`12078ad3`).
- Merge of `goal/v4` 2026-12-06 (`c9919d06`): conflicts in `graph_app/viewer.js`, `graph_app/drawing.js` and `specs/mia/architecture.sysml`, resolved as the union (see `specs/mia/handover-2026-12-06-g-v4-replay-verify.md`).
- 2026-12-06 (`0e797b8f`): docs only, no conflict.

## What the owner does by hand
1. Set the Status of the 44 Approved requirements REQ-GA-091 to 134 in Emacs, when wanted; check Status and History lines afterwards.
2. `git push -4 origin goal/v4.replay` (check for an upstream; `-u` if none).
3. Ask the other sessions first (`ListAgents`): the merge triggers the post-merge hook in the `goal/v4` worktree.
4. In `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`: `git status` (nothing of another session), then `git merge --no-ff goal/v4.replay`. Whichever of REPLAY and EDITPLUS merges second first merges `goal/v4` into its branch (D-693).
5. `git push -4 origin goal/v4`.
6. A session records Commit `done` with the merge commit in REPLAY's `goal.md` (merge commit: filled by the owner at the merge).

## Release and changelog notes
A subgoal merge: no version, no tag, no `CHANGELOG.md` entry. For the G-V4 release notes, Added: change list, playback and comparison of graph versions in the web app.

## Sign-off
- [ ] Merge into `goal/v4` done by the owner. Date:
- [ ] Commit phase accepted by the owner. Date:
