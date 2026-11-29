# Handover: G-V4.TINY Deploy done; next Validate (2026-11-29)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4` (the owner pushes, with `git push -4`; everything up to `e02119f1` and this handover's commit is pushed or to push). This file replaces `handover-2026-11-29-tiny-deploy-next.md`, which is kept as history. Start a fresh session. Read `CLAUDE.md`, this file, and from `specs/mia/goals/G-V4.TINY/`: `goal.md` (Outcome criteria OC-1 to OC-4, Phases), `deployment-record.md` (smoke results, known issues, findings), `verification-report.md` ("Notes for Phase 7"); the feedback records `specs/mia/feedback/FB-11.md` to `FB-14.md`. Then load `dev-workflow`, `validate-phase`, `agent-app`, `agent-app-validate`: TINY changes which model answers, so the agent additions apply (run-log analysis, bad runs become proposed eval cases).

## State
| Item | State | Where |
|---|---|---|
| Deploy | done 2026-11-29 on the living MVP (dev+7752f431), an exception to D-750 for TINY only (D-816); preflight OK, all three pins equal; SMOKE-RUN-002 pass (tiny, light, CPU step); with it SMOKE-RUN-001 (RUN's Deploy) and SMOKE-EDIT-001 (EDIT's Deploy) green | `deployment-record.md`, Phases rows of TINY, RUN and EDIT |
| Frozen artifact | `localhost/mia:g-v4-tiny` (`06683d350701`, from 0e60833f), never started; the release stack `mia` (8585/8586) is stopped on `localhost/mia:g-v4-view` | `deployment-record.md` |
| Living MVP | now dev+7429c0cc (with the FB-13 chip fix), http://127.0.0.1:8686, https://localhost:8687; config: `version_tiny` llama3.2, `llm_options_tiny` `{num_ctx: 8192}`, `structured_memory` **off**, `default_profile` light | `specs/mia/deployment/current-state.md` |
| Feedback | FB-11 (memory_write weak on MP-tiny; workaround `structured_memory` off while gaming), FB-12 (memory_write run record names `light` in tiny mode), FB-13 (no tiny chip: fixed, merged 7429c0cc, re-validated by the owner, closed), FB-14 (helpers outlive a MIA killed hard; for a later goal, D-818) | `specs/mia/feedback/` |
| Open from Deploy | F-2: the protected `tests/smoke/smoke_edit.py` ends red with a traceback on an empty graph list instead of exit 2: an amendment proposal for the owner (D-816 (6)), not yet drafted | `deployment-record.md` Findings |

## Validate: ask the owner first (questionnaire)
Search `review-log.md` for D-385, D-386, D-750, D-816 before asking. G-V4's own validation moved to G-V5 (D-385, D-386); TINY's Phases row says "with G-V4 (the owner uses `/tiny!`)". Open questions:
1. **Run now or defer:** validate TINY now in the owner's daily use (OC-1 to OC-4), or record Validate `deferred` to G-V5 with G-V4. Recommended: now, short, because the owner already uses `/tiny!`.
2. **Where, and how the evidence survives:** each refresh of the living MVP (every merge into `goal/v4`) **deletes the MVP's previous data volume** (`deploy/deploy-current.sh` line 193, `PREV_VOLUME`), with its run log (`data/runs/`), chat log and memories; today's smoke runs are already gone. A validated version must also stay frozen (deploy-phase step 7), which the MVP is not. Options: (a) the release stack on the frozen `localhost/mia:g-v4-tiny` (`MIA_IMAGE=localhost/mia:g-v4-tiny deploy/up.sh rocm db up -d --no-build` from this worktree, as VIEW did; port 8586 must be free, see FB-14's workaround) for the validation period; (b) the MVP, with the run log copied out before every merge into `goal/v4` (`podman unshare cp -a <volume>/_data/runs <dir>`); (c) the MVP, accepting the loss. Recommended: (a).
3. **Feedback controls and period:** how the owner notes observations (a line per observation in a file, e.g. `specs/mia/goals/G-V4.TINY/validation-notes.md`, with time and what happened), and how long (e.g. one week of gaming evenings).
4. **`structured_memory` during validation:** on (OC-1 says her memory writing comes from the small model) or off (FB-11's workaround). Recommended: on for one or two sessions to see OC-1, otherwise off.

## Then (agent, after the period)
- Run log: list tiny-mode runs (`python tools/run_explain.py list | problems`, run environment names `llama3.2` with digest `a80c4f17…`), failures, abstentions, budget ends, times; FB-12 means memory_write runs say `light`: tell them apart by the run environment and the time of `/tiny!` in the chat log.
- Assumption checks: `ollama ps` on the target during use (VRAM with a game running; with `num_gpu: 0` the tiny model sits at 100% CPU), REQ-RUN-007 (first text within 10 s) is not decided in tiny mode (D-810 (3)): report the measured times as information.
- Each understood bad run: a proposed eval case in `specs/mia/eval-drafts/` (tag `source:FB-nn`), labelled by the owner; never edit `eval/suites/`.
- Each finding: an FB item (next FB-15), triaged; a defect takes the quick-fix route (failing test first, own branch off `goal/v4`, owner merges), as FB-13 did.
- `validation-report.md` in `specs/mia/goals/G-V4.TINY/` (template of `validate-phase`): OC-1 to OC-4 each with the owner's observation, run-log evidence, findings, decision; sign-off as an empty `[ ]` for the owner.
- Phases row Validate of TINY: done with the report, or `deferred` to G-V5 with the reason.

## Watch out
- Before any model run: `ListAgents` and a short message to running sessions (shared Ollama, no queue). Before a restart of a stack, `ListAgents` too (CONTEXT, REPLAY, EDITPLUS, MIGRATION use the host).
- `/tiny!` on the MVP: the owner logs in at https://localhost:8687 (accounts `master` = owner, `maldun`; the `guest` account and the graph `verify.single@1` of the Deploy were in the MVP's old copy volume, gone with the refresh).
- Only the owner pushes; name the paths in every `git add`.

## Numbers
- TINY block: D-810 to 819 (used up to D-818: **D-819 is the last free one**; ask for a new block before a second decision), A-280 to 289 (next A-283), TD-140 to 149 (none used).
- Next free: FB-15, SMOKE-RUN-003, REQ-OPR-012 and TC-OPR-013 (proposed in FB-14, not yet used).
