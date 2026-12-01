# Handover: G-V4 lines at the end of the session of 2026-12-01 (MIGRATION merged, BUILDER ready for Verify, KOKORO proposed, ID register)

For the next coordinating session. Read `CLAUDE.md` and this file. It replaces `handover-2026-11-30-g-v4-lines-evening.md` for the lines; each line's own handovers hold the details.

Ways of working (memory): decisions as a questionnaire, recommended option first; full absolute paths; the owner signs, ticks and pushes (`git push -4`), never the agent; ask the sessions on the living MVP before any merge into `goal/v4`.

## New since the last handover
- **Shared ID register** (owner, 2026-12-01, after REQ-RUN-060 / TC-RUN-060 were taken twice): every new ID of any kind comes from `/home/maldun/prog/Python/MIA/ID-REGISTRY.md` through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner <goal> --what "..."` (`check <ID>`, `next`, `add`, `block`). Both files are untracked on purpose (`.git/info/exclude`): one live copy for every branch. The script locks the file and `git grep`s all branches; D, A, TD only from the owner's blocks. Rule in `CLAUDE.md` on `master` (`78ccdd59`); branches see it only after `master` reaches them, so **name the command in every agent brief**. Not yet in the register (ask, then `block`): MIGRATION's amendment block and TD range, GRAPHAPI.CODE's blocks.
- **G-V4.KOKORO proposed** (D-756, `9c26f246`; record `specs/mia/goals/G-V4.KOKORO/goal.md`): MIA-kokoro, the core (runner, graph tools, context graph and builder, database and model access) apart from the web interface. Done in one go **after every other G-V4 subgoal**; stage 1 a folder of MIA, stage 2 the owner's repository `https://github.com/maldun/MIA-Kokoro.git` (`65a05726`); proof: MIA behaves the same. Agreement box in G-V4's `goal.md` still empty. Explore on Opus later.

## State per line
| Line | Branch, head | State | Next |
|---|---|---|---|
| **MIGRATION** | `goal/v4.graphstore.migration` `8757f74a` | **merged into `goal/v4`** by the owner: `1165b2a7`; Verify and Commit recorded (`c6064179`); living MVP refreshed to dev+1165b2a7 (`916e393e`, 8686 and 8687 answer 200) | **Deploy (owner):** SMOKE-MIGRATION-001 first; order of D-553: the real move, comparison report and `retire` on the files store, then `files-to-db` (runbook, `merge-request.md` step 7); then SMOKE-CONTEXT-001 again after the import (D-863). The worktree can be removed when the owner wants |
| **BUILDER** | `goal/v4.builder` `ecfa069c` (pushed) | Implement done, T-01 to T-09 (`implementation-log.md`); TC-CGB-051 green on the real model (D-944); A-301 to A-304 installed; REQ-GA-209 approved and built | **Verify in a fresh Sonnet session:** start prompt in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-verify.md`. Before its Commit, merge `goal/v4` in (MIGRATION is in it now). SMOKE-BUILDER-001 after the merge, on the living MVP, by the owner with the login (D-944); feedback slices 1 and 2: `specs/mia/deployment/feedback/builder-slices-protocol.md` (slice 1 was never held) |
| **REPLAY** | `goal/v4.replay` `8a820e7c` | T-01 to T-05 done | owner's questions 8 to 11 (its `implementation-log.md` lines 250 to 253), then T-06, T-07, Verify; merge `goal/v4` in first |
| **EDITPLUS** | `goal/v4.editplus` `8a1abc85` | T-01, T-02 done | merge `goal/v4` in (CONTEXT, MIGRATION), then T-03 (owner's look at REQ-GA-158 in Firefox); T-03 to T-06 close after REPLAY's merge (D-808) |
| GRAPHAPI.CODE | `goal/v4.graphapi.code` `2c871790` | Plan step 0 answered (D-720 to D-732) | Plan step 1 |
| KOKORO | – | proposed | after all others |
| TINY, CONTEXT, EDIT, LIVE | merged | – | LIVE: T-LIVE-01 records and its short review still optional |

## Decisions and numbers of this session
BUILDER D-940 to D-944 (block D-940 to D-959; A-300 to A-309, A-305 next), MIGRATION D-582 and A-246 (next D-583, A-247), G-V4 D-756 (next D-757). Use the register for all further numbers.

## Lessons of this session
- An agent can't see another branch's numbers; IDs clashed although each line checked its own (REQ-RUN-060). The register fixes that; the trace check in Commit found it.
- Wiring the app (`web_app.py`) without a test of the real wiring let a wrong call through (a948bc86); the drafts of the end-to-end checks found it. A seam the app wires needs its own wiring test.
- The owner's stack reaches Ollama at `host.containers.internal` (the `ollama` container runs on pasta, port 11434); checks on the stack network that name `ollama` need `--add-host ollama:host-gateway` (D-944).
- The living MVP had been stopped for about 20 hours before MIGRATION's merge started it again; check it (`curl http://127.0.0.1:8686/`) before relying on it.
- `git push` to GitHub sometimes fails after about 136 s ("Failed to connect"); just try again.

## Owner's open items
- Push `goal/v4` (merge `1165b2a7`, records `916e393e`, `c6064179`, this handover).
- MIGRATION Deploy (above). BUILDER Verify (above). REPLAY's questions 8 to 11.
- Tick the KOKORO agreement row when it suits; add the missing blocks to the register.
- The requirement-mode defect report `/home/maldun/Documents/requirement-mode-defect-sign-status.md` is still to be handed to that project.

## Start prompt (next coordinating session)
```
Continue coordinating the G-V4 lines. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-12-01-g-v4-lines-evening.md.
Check git status in the goal-v4, goal-v4-builder, goal-v4-replay and goal-v4-editplus worktrees and ListAgents, then ask the
owner which line comes first (BUILDER Verify, MIGRATION Deploy, REPLAY's questions 8 to 11). New IDs only through
/home/maldun/prog/Python/MIA/id_registry.py. Load dev-workflow. Do not push.
```
