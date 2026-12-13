# Handover: G-V4 lines at the end of the session of 2026-12-06 (BUILDER, MIGRATION fix and REPLAY merged, KOKORO next after EDITPLUS and GRAPHAPI.CODE)

For the next coordinating session. Read `CLAUDE.md` and this file. It replaces `handover-2026-12-01-g-v4-lines-evening.md` for the lines; each line's own handovers hold the details.

Ways of working (memory): decisions as a questionnaire, recommended option first; full absolute paths; the owner signs, ticks, approves and pushes (`git push -4`), never the agent; never edit a Status line or a sign-off box (the tool `requirement_set_status` refuses Approved, Verified, Validated; the owner sets them in Emacs and says so); ask the sessions before a long real model run; every new ID through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve|check|add|block`; name the paths in every `git add`; fresh Sonnet subagents for Verify.

## Done in this session
- **BUILDER**: T-10 and the V-17 to V-20 fixes, two short re-Verifies, verdict ticked, Commit done. Merged into `goal/v4` (`e195f436`); GL10 fixed on the builder branch (`fbfa8413`), GL1 and the Subgoals line on `goal/v4`. Decisions: shared fix for connection errors, no retry (A-313 to A-316, REQ-CGB-048 to 050, REQ-GA-210/211).
- **MIGRATION V-13** (six MIGRATION tests red on `goal/v4` after the BUILDER merge: CONTEXT's context-kind rules refuse an old context graph, the move is all-or-nothing): decided **refuse by design** (D-583). A-247 (fixtures and six tests amended, new TC-WFM-221, REQ-WFM-200, 206, 228 to 231 edited; `graph_migration.py` unchanged), installed `ab414e61`, re-Verify pass (V-25 to V-30, report in `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/verification-report.md`), the six requirements Approved and Verified by the owner (`d5cda370`, `b3952ce3`), V-26 to V-30 accepted (`64d04d8a`: V-28 untested after a real move, V-27 no "rebuild with the builder" hint). **Merged into `goal/v4` by the owner**; migration checks green there (9 test files OK, `check_sysml_model` OK, trace 588 errors and 1065 warnings and goal_check 343 errors unchanged from the base, all G-V4 scope as a whole). Goal record updated (`8772aa75`).
- **REPLAY**: Verify in a fresh Sonnet session found F-1 to F-7; F-1, F-2, F-3, F-5 fixed test first (`37341c22`, `fb4e85dd`, `0dd081b4`, `ee83ccda`), F-4 planted defects refreshed (`6fdff95c`), F-6 closed by the owner as no finding; A-253 (REQ-GA-135, TC-GA-112, D-849) and A-254 (model lines, TR-REPLAY-001; TC-GA-112 left out of TR-REPLAY-007 by the owner, `22fdbc00`) installed; re-Verify closed all, verdict ticked (verified with accepted deviations: F-2's mark-over-accent colour, N-1, N-2), owner walked the three acceptance walks again as expected, REQ-GA-135 Verified. Commit phase: checks green on `0e797b8f` (unit 2835 OK, acceptance 87 of 89 with the two known V-9 reds, JS 386/386, model checks OK), merge request `specs/mia/goals/G-V4.REPLAY/merge-request.md`. **Merged into `goal/v4` by the owner (`d1d9bf0f`) and pushed.**
- Other: Subgoals line of `specs/mia/goals/G-V4/goal.md` says KOKORO (after every subgoal except CHATPIPE and its children), then CHATPIPE after KOKORO's two stages (`01351675`, D-756 (2) amended).

## State per line (heads read on 2026-12-06, after REPLAY's merge)
| Line | Branch, head | State | Next |
|---|---|---|---|
| `goal/v4` | `d1d9bf0f` | BUILDER, MIGRATION fix and REPLAY in; pushed (this handover's commit after it is not) | owner: `git push -4 origin goal/v4` for the handover commit |
| BUILDER | `goal/v4.builder` `fbfa8413` | merged, Commit done | **Deploy (owner):** SMOKE-BUILDER-001; feedback slices 1 and 2 (`specs/mia/deployment/feedback/builder-slices-protocol.md`); V-6 preflight (the record names the pin, not the profile's model); TC-CGB-051 on the real stack with the pinned model reloaded; TC-CGB-054 evidence is decided MET (40/40) |
| MIGRATION | `goal/v4.graphstore.migration` `64d04d8a` | merged | **Deploy (owner):** SMOKE-MIGRATION-001 first; real move and `retire` on the files store, then `files-to-db` (runbook in `merge-request.md` step 7); SMOKE-CONTEXT-001 again after the import. The trial report names an old context graph before anything is written (the note says the real data has none; nobody checked the database) |
| REPLAY | `goal/v4.replay` `53fd0638` | merged into `goal/v4` (`d1d9bf0f`), Commit done | **Deploy (owner):** SMOKE-REPLAY-001 re-run on the merged `goal/v4` (not run in Verify or Commit); the replay walk server of the acceptance walks was rebuilt in a session scratchpad (not in git; ask for it again); stale untracked `specs/mia/brief-replay-t06.md` in the replay worktree can go; the Status of the other 44 REQ-GA-091 to 134 is the owner's (Emacs) |
| EDITPLUS | `goal/v4.editplus` `8a1abc85` | T-01, T-02 done | merge `goal/v4` in (CONTEXT, MIGRATION, BUILDER, REPLAY; D-693: it merges `goal/v4` first), then T-03 (owner looks at REQ-GA-158 in Firefox); T-03 to T-06 can close now that REPLAY is merged (D-808) |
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
- Optional later: extend the TR-MIGRATION-009 defect list with TC-WFM-221 (V-29); merge `goal/v4` into the EDITPLUS branch in its own session.
- After REPLAY's merge: I did not re-run the full suites on `goal/v4` itself; they ran on `goal/v4.replay` at `0e797b8f` with `goal/v4` in. `goal_check` shows 358 errors (base 343 plus 15 goal-link rows GL3/GL10 of REPLAY, same class as VIEW, EDIT, CHATPIPE); trace 588 errors unchanged.
- Process notes for the next Verify: a Sonnet subagent works well when its brief names the exact commits and commands; the verify and implement subagents may stop with interim notifications while their own background runs finish: wait for the hand-back message.

## Stack test unload (added and merged 2026-12-13)
- `fix/stack-test-unload` (`76a2ef78`) is merged into `master` (`9f1c89c2`): the stack test (TC-VPB-005, `tests/test_delivery_on_stack.py`) unloads the models it brought into the host's Ollama. `goal/v4` gets it with its next merge of `master`.
- Checked: `tests/test_delivery_on_stack.py CheckItself` OK (fake model server). The full stack run with a real model was not run.

## Lines that moved since the table above (read 2026-12-13)
| Line | Head | State | Next |
|---|---|---|---|
| EDITPLUS | `e84af7da` (12 commits not pushed) | implemented, A-272 and A-273 installed | Verify in a fresh Sonnet session: `specs/mia/goals/G-V4.EDITPLUS/handover-2026-12-12-verify-start.md` |
| KOKORO | `explore/kokoro` `874f89bf` | Explore done | Plan, after the owner confirms FR-121 and the relaxed FR-114: `specs/mia/goals/G-V4.KOKORO/handover-2026-12-11-explore.md` |
| GRAPHAPI.CODE | `2c871790` | unchanged | Plan step 1 |

## Owner's open items
1. `git push -4` for `goal/v4` (and the builder and migration branches if wanted, `-u` if no upstream).
2. BUILDER Deploy and MIGRATION Deploy (above).
3. SMOKE-REPLAY-001 and the Status of REQ-GA-091 to 134 (Emacs); EDITPLUS T-03 look in Firefox; tick the KOKORO agreement row when it suits.

## Start prompt (next coordinating session)
```
Continue coordinating the G-V4 lines. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-12-06-g-v4-lines.md.
Check git status in the goal-v4, goal-v4-replay, goal-v4-editplus, kokoro-explore and goal-v4-code worktrees and ListAgents, then ask the
owner which line comes first (EDITPLUS Verify; KOKORO Plan; GRAPHAPI.CODE Plan step 1; or a Deploy: BUILDER, MIGRATION, REPLAY). New IDs only through
/home/maldun/prog/Python/MIA/id_registry.py. Load dev-workflow. Do not push.
```
