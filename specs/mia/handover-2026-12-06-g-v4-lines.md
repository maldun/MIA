# Handover: G-V4 lines at the end of the session of 2026-12-06 (BUILDER and MIGRATION fix merged, KOKORO next after three lines)

For the next coordinating session. Read `CLAUDE.md` and this file. It replaces `handover-2026-12-01-g-v4-lines-evening.md` for the lines; each line's own handovers hold the details.

Ways of working (memory): decisions as a questionnaire, recommended option first; full absolute paths; the owner signs, ticks, approves and pushes (`git push -4`), never the agent; never edit a Status line or a sign-off box (the tool `requirement_set_status` refuses Approved, Verified, Validated; the owner sets them in Emacs and says so); ask the sessions before a long real model run; every new ID through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve|check|add|block`; name the paths in every `git add`; fresh Sonnet subagents for Verify.

## Done in this session
- **BUILDER**: T-10 and the V-17 to V-20 fixes, two short re-Verifies, verdict ticked, Commit done. Merged into `goal/v4` (`e195f436`); GL10 fixed on the builder branch (`fbfa8413`), GL1 and the Subgoals line on `goal/v4`. Decisions: shared fix for connection errors, no retry (A-313 to A-316, REQ-CGB-048 to 050, REQ-GA-210/211).
- **MIGRATION V-13** (six MIGRATION tests red on `goal/v4` after the BUILDER merge: CONTEXT's context-kind rules refuse an old context graph, the move is all-or-nothing): decided **refuse by design** (D-583). A-247 (fixtures and six tests amended, new TC-WFM-221, REQ-WFM-200, 206, 228 to 231 edited; `graph_migration.py` unchanged), installed `ab414e61`, re-Verify pass (V-25 to V-30, report in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md`), the six requirements Approved and Verified by the owner (`d5cda370`, `b3952ce3`), V-26 to V-30 accepted (`64d04d8a`: V-28 untested after a real move, V-27 no "rebuild with the builder" hint). **Merged into `goal/v4` by the owner**; migration checks green there (9 test files OK, `check_sysml_model` OK, trace 588 errors and 1065 warnings and goal_check 343 errors unchanged from the base, all G-V4 scope as a whole). Goal record updated (`8772aa75`).
- Other: Subgoals line of `specs/mia/goals/G-V4/goal.md` says KOKORO (after every subgoal except CHATPIPE and its children), then CHATPIPE after KOKORO's two stages (`01351675`, D-756 (2) amended).

## State per line (heads read on 2026-12-06)
| Line | Branch, head | State | Next |
|---|---|---|---|
| `goal/v4` | `8772aa75` | BUILDER and MIGRATION fix in; **not pushed** | owner: `git push -4 origin goal/v4` |
| BUILDER | `goal/v4.builder` `fbfa8413` | merged, Commit done | **Deploy (owner):** SMOKE-BUILDER-001; feedback slices 1 and 2 (`specs/mia/deployment/feedback/builder-slices-protocol.md`); V-6 preflight (the record names the pin, not the profile's model); TC-CGB-051 on the real stack with the pinned model reloaded; TC-CGB-054 evidence is decided MET (40/40) |
| MIGRATION | `goal/v4.graphstore.migration` `64d04d8a` | merged | **Deploy (owner):** SMOKE-MIGRATION-001 first; real move and `retire` on the files store, then `files-to-db` (runbook in `merge-request.md` step 7); SMOKE-CONTEXT-001 again after the import. The trial report names an old context graph before anything is written (the note says the real data has none; nobody checked the database) |
| REPLAY | `goal/v4.replay` `c9919d06` | **Implement done, T-01 to T-07** (owner's questions 8 to 11 answered: D-844 to D-847; FB-016 End stays in the playback, D-848, A-252 installed, REQ-GA-102 approved); goal.md phase rows for Implement/Verify not yet updated; untracked `specs/mia/brief-replay-t06.md` is stale; **`goal/v4` merged in on 2026-12-06 (`c9919d06`, conflicts in `viewer.js`, `drawing.js`, `architecture.sysml` resolved as the union; JS 483 pass 0 fail, browser files and contract OK)** | owner's three acceptance walks (`goals/G-V4.REPLAY/acceptance-walks.md`), then **Verify in a fresh Sonnet session**: start prompt in `specs/mia/handover-2026-12-06-g-v4-replay-verify.md` (in the replay worktree; it adds to the 2026-12-02 one) |
| EDITPLUS | `goal/v4.editplus` `8a1abc85` | T-01, T-02 done | merge `goal/v4` in (CONTEXT, MIGRATION, BUILDER), then T-03 (owner looks at REQ-GA-158 in Firefox); T-03 to T-06 close after REPLAY's merge (D-808) |
| GRAPHAPI.CODE | `goal/v4.graphapi.code` `2c871790` | Plan step 0 answered (D-720 to D-732) | Plan step 1 |
| KOKORO | – (record `specs/mia/goals/G-V4.KOKORO/goal.md`) | proposed, Explore on Opus not started | after REPLAY, EDITPLUS, GRAPHAPI.CODE; two stages (a folder of MIA, then `https://github.com/maldun/MIA-Kokoro.git`); agreement box in G-V4 still empty |
| CHATPIPE | – | proposed | after KOKORO; another session (mia-72) owns its Explore; its goal folders must not be touched |

## Known reds and open notes
- Known reds on `goal/v4`: `tests/test_decide_guard.py` and `tests/test_judge_calibration.py` do not start as scripts (V-9, outside BUILDER and MIGRATION).
- I did **not** re-run the full unit and acceptance suites on `goal/v4` after the MIGRATION merge, only the migration files and the model, trace and goal checks. Run `bash tools/regress.sh --out <scratch dir>` (or the per-module acceptance loop of the BUILDER Verify handover) before KOKORO's Explore if a full green is wanted.
- The living MVP's checkout shows `64d04d8a` (`~/.local/state/mia-live/...`): check `curl http://127.0.0.1:8686/` before relying on it.
- Ollama: only `llama3.2` (tiny) was loaded after the unload of the big model; reload the pinned models (`gemma4:12b-it-qat`, `gemma4:26b`) before any real model run, after `ListAgents` and a message to running sessions.
- `specs/mia/handover-2026-12-01-g-v4-lines-evening.md` and this file are the only lines handovers; the older one is stale for BUILDER, MIGRATION and KOKORO.
- Dependabot cleanup waits for its own goal (memory). The requirement-mode defect report `/home/maldun/Documents/requirement-mode-defect-sign-status.md` is still to be handed to that project.
- Optional later: extend the TR-MIGRATION-009 defect list with TC-WFM-221 (V-29); merge `goal/v4` into the EDITPLUS and REPLAY branches in their own sessions.

## Owner's open items
1. `git push -4` for `goal/v4` (and the builder and migration branches if wanted, `-u` if no upstream).
2. BUILDER Deploy and MIGRATION Deploy (above).
3. REPLAY's three acceptance walks; EDITPLUS T-03 look in Firefox; tick the KOKORO agreement row when it suits.

## Start prompt (next coordinating session)
```
Continue coordinating the G-V4 lines. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-12-06-g-v4-lines.md.
Check git status in the goal-v4, goal-v4-replay, goal-v4-editplus and goal-v4-code worktrees and ListAgents, then ask the
owner which line comes first (REPLAY: merge done, walks and Verify next) (REPLAY's merge and Verify, EDITPLUS, GRAPHAPI.CODE Plan step 1, or a Deploy). New IDs only through
/home/maldun/prog/Python/MIA/id_registry.py. Load dev-workflow. Do not push.
```
