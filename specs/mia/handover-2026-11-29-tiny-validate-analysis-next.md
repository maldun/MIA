# Handover: G-V4.TINY Validate running; next the analysis (2026-11-29)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`, branch `goal/v4` (the owner pushes, with `git push -4`). This file replaces `handover-2026-11-29-tiny-validate-next.md`, which is kept as history. Start this session **after the owner's validation week** (about 2026-12-06), or earlier if the owner says so. Read `CLAUDE.md`, this file, and from `specs/mia/goals/G-V4.TINY/`: `goal.md` (OC-1 to OC-4, Phases), `validation-notes.md` (the owner's observations), `deployment-record.md` (known issues, findings), `verification-report.md` ("Notes for Phase 7"); `specs/mia/feedback/FB-11.md` to `FB-14.md`; D-810, D-816, D-819 in `specs/mia/review-log.md`. Then load `dev-workflow`, `validate-phase`, `agent-app`, `agent-app-validate`.

## State
| Item | State | Where |
|---|---|---|
| Validate | running since 2026-11-29 on the **living MVP** (https://localhost:8687), one week of gaming evenings; evidence is **current-state** (labelled with `dev+…`), not a frozen release (D-819 (2), the owner's choice over the recommended release stack) | `goal.md` Phases row, D-819 |
| Owner's notes | one line per observation (time, version, what happened, run ID) | `specs/mia/goals/G-V4.TINY/validation-notes.md` |
| Run log copies | copied out of the MVP volume before each merge into `goal/v4`; one folder per volume, each with `runs/`, `chat_log.jsonl`, `memories.json`, `feedback_log.jsonl`. First copy: dev+7429c0cc (the Deploy smoke runs). **Outside git, confidential: analyse locally, never send to a remote model, quote only what the analysis needs** | `/home/maldun/.local/state/mia-live/validation-tiny/<volume>/` |
| Current MVP data | the volume named in `PREV_VOLUME` of `~/.local/state/mia-live/mia-live/current.env`; copy it out once more (command in `validation-notes.md`) before analysing | the MVP |
| `structured_memory` | on for one or two sessions (on/off times in the notes), otherwise off (D-819 (4)) | `deploy/setup_cfg.local.json` and the MVP checkout's copy |
| Open from Deploy | F-2: the protected `tests/smoke/smoke_edit.py` ends red with a traceback on an empty graph list instead of exit 2. This is an amendment proposal for the owner (D-816 (6)) and has not been drafted yet. It is not part of this analysis; mention it in the report's open items | `deployment-record.md` Findings |

## Steps
1. **Check first.** Ask whether the week is over and whether the owner made a final copy-out. Read `validation-notes.md`. If merges happened, check that there is one copy folder per MVP version used (the version names are in the folder names). A missing copy means a gap in the evidence: say so and do not guess.
2. **Run-log analysis.** Point the tool at a copy if it allows it. Otherwise read the JSONL directly with `python -I`, never inside the copy folder:
   - Use `python tools/run_explain.py list | problems | explain`.
   - Tiny-mode runs are the ones whose run environment names `llama3.2` with digest `a80c4f17…`.
   - FB-12: memory_write runs say profile `light` even in tiny mode. Tell them apart by the run environment and by the time of `/tiny!` in `chat_log.jsonl`.
   - Report: runs per task, failures and errors, abstentions, budget ends, seconds per run, and skill runs during tiny mode (OC-2: these must name their pinned model, not llama3.2).
3. **Per outcome criterion:**
   - OC-1: chat, `/time!`, spoken lines and memory come from the small model, and the header shows "tiny". The memory part comes only from the sessions with memory on: compare `memories.json` before and after.
   - OC-2: skills keep their pins.
   - OC-3: `/light!` and `/full!` switch back and llama3.2 is unloaded, per the owner's `ollama ps` notes.
   - OC-4: the message when no tiny model is configured. It may be unobserved on the MVP, because the MVP has `version_tiny` set; then say "not covered".

   For each criterion, give the owner's observation, the run-log evidence (run IDs), and a **proposed** rating of pass / partial / fail. The owner confirms each rating.
4. **Assumptions:**
   - Measured answer times in tiny mode. REQ-RUN-007 (first text within 10 s) is not decided in tiny mode (D-810 (3)), so report the times as information only.
   - VRAM and CPU while a game runs (`num_gpu: 0`).
5. **Bad runs:**
   - Cluster them by failure mode.
   - Turn each understood bad run into a draft case in `specs/mia/eval-drafts/` with `agent-app-validate/assets/failure-to-case.md`. Tags: `source:run-<id>` and `source:FB-nn`; replace confidential parts.
   - The owner labels the cases. Never edit `eval/suites/`.
   - Memory errors line up with FB-11: add them to its evidence rather than opening a duplicate item.
6. **Findings:** one FB item each, starting at **FB-15**, with type, priority, destination and `Affects:`.
   - A small defect may take the quick-fix route: a failing test first, a branch off `goal/v4`, the owner confirms it is low-impact and merges (as FB-13 did).
   - FB-13 is closed. FB-11, FB-12 and FB-14 stay open for later goals: list them, but do not re-triage them unless new evidence appears.
7. **Report.** Write `specs/mia/goals/G-V4.TINY/validation-report.md` from the template of `validate-phase` plus the agent section `validation-report-agent.md`:
   - OC-1 to OC-4 with the evidence and the owner's decision.
   - The contexts that were not covered.
   - The decision on the next step (accept as is, or FB items into a later goal).
   - Sign-off as an empty `[ ]` for the owner.
8. **Close.**
   - Set TINY's Validate row in the Phases table to `done` with the report.
   - Run trace_check and agent_check (commands in `CLAUDE.md`).
   - Commit naming the paths. The owner pushes.

## Watch out
- **Ask first, with a questionnaire, for anything open: the ratings, which runs count as bad, quick fix or not.** Before asking, search `review-log.md` for the topic. This analysis has **no free D-number** (TINY's block D-810 to 819 is used up), so ask the owner for a new block before recording the first decision.
- No model run should be needed. If one is (for example, to reproduce a bad run), first check `ListAgents` and message the running sessions (shared Ollama). Never change pins, prompts or skills on the MVP during validation.
- The owner logs in at https://localhost:8687 (`master` = owner).
- Only the owner pushes; name the paths in every `git add`.

## Numbers
- TINY block: D-810 to 819 are all used; ask for a new block. A-280 to 289: next A-283. TD-140 to 149: none used.
- Next free: FB-15, SMOKE-RUN-003. REQ-OPR-012 and TC-OPR-013 are proposed in FB-14 and not yet used.
