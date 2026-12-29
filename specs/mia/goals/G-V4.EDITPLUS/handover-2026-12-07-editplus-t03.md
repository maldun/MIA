# Handover: G-V4.EDITPLUS after the merge of goal/v4 and the install of A-270 (T-03 in progress)

For the next EDITPLUS session. Read `/home/maldun/prog/Python/MIA/CLAUDE.md`, this file and `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/plan.md` (T-03 on).

Ways of working (memory): decisions as a questionnaire (AskUserQuestion), recommended option first, then the steps that apply each answer; full absolute paths in every report; the owner signs, ticks, approves and pushes (`git push -4`), never the agent; never edit a `Status:` line or a sign-off box; every new ID through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve|check|add`; name the paths in every `git add`; Sonnet main session for every phase except Explore; Verify in a fresh Sonnet session.

## Tree state
| Item | Value |
|---|---|
| Branch | `goal/v4.editplus` |
| Worktree | `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus` |
| Head | `662bbab1` "installed A-270" (fast-forwarded by the owner from `merge/editplus-v4`) |
| Before it | `22e8e605` A-270 re-based on A-230 staging; `2d5571ad` merge of `goal/v4` into `goal/v4.editplus` |
| `goal/v4` | `7297ed1c` (includes the REPLAY merge `d1d9bf0f`); contained in this branch |
| Scratch (owner may remove) | worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/editplus-merge`, branch `merge/editplus-v4` |

## What the merge did
- Plain files united: `graph_api_v2.py` (`create_app(..., *, live=None, log=None, build=None)`), `web_app.py`, `tests/test_web_app_live_store.py` (both classes), `specs/mia/architecture.sysml`, `MIA_Behavior.sysml`, G-V4 `goal.md`.
- Six protected / IF-104 files now carry A-230's (CONTEXT) content plus A-270's additions (golden 11, 12, key copy, route 14 order):
  - `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/contracts/IF-104-graph-api.md`
  - `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/tests/acceptance/contract/test_if_104_v3_graph_api.py`
  - `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs`
  - `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/tests/acceptance/graph_edit_page.test.mjs`
  - `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/tests/helpers/mocks/if_104_v3_graph_api.mjs`
  - `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/tests/helpers/mocks/if_104_v3_graph_api.py`
- Golden 13 text of A-270 was dropped (covered by golden 9, REQ-API-071, TC-GA-075).
- A-270 note `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/amendments/A-270-note.md`; installer `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/tools/apply_amendment_a270.sh` (look, `--report`, `--full`, `--checks`, `--do`); installed.

## Task state (plan.md)
| Task | State |
|---|---|
| T-01 route 14 | done (implementation-log.md, defects/T-01.json CAUGHT) |
| T-02 live-store writes | done (implementation-log.md, defects/T-02.json CAUGHT); D-911 answered open questions 3 and 4 as built |
| T-03 viewer fixes (TD-91..94; REQ-GA-045, 021, 027, 037, 158; TC-GA-160, 161, 162, 164 page; TC-GA-163 browser) | **in progress**: a Sonnet implementer was briefed 2026-12-07 and works uncommitted in this worktree; its report goes to the main session of the previous session, not to you |
| T-04 saving the arrangement (REQ-GA-140..145) | next; TC-GA-145 was skipped waiting for REPLAY, which is merged now: use REPLAY's controller `state()` in `graph_app/replay.js`, `state().mode` is `record` outside a playback |
| T-05 copy form | after T-04 |
| T-06 read-only / Try again | after T-05 |
| T-07 AC walks in Firefox + packaging | last |

T-03 to T-06 can close now REPLAY is merged (D-808): `.mjs` planted-defect runs go through the Node runner of `tools/plant_defects.py`.

The T-03 implementer also writes `defects/T-03.json` and a log entry in `implementation-log.md` (both in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/`), and prepares the throwaway local server script `/tmp/claude-1000/s/342458017086/scratchpad/editplus_t03_look.py` for the owner's Firefox look at REQ-GA-158 in light and dark (D-797). A change the owner wants there is an amendment to REQ-GA-158, TC-GA-162 and 163. The script is in a scratchpad and may be gone: ask for it again.

First thing: `git status` and `git log -3`; see whether the implementer's changes (viewer.js, drawing.js, app.js, tests, `defects/T-03.json`, log entry) are in the tree. If they are, review the diff and run the T-03 tests; if not, ask the owner before briefing again.

## Expected reds (EDITPLUS's own unbuilt work, not regressions)
- Node acceptance page checks TC-GA-140..162 and 164, plus TC-GA-057 and 075 (they wait for the page).
- `tests/acceptance/test_editplus_browser.py`: TC-GA-152, 163, 165, 166, 167.
- `tests/acceptance/test_graph_edit_browser.py`: TC-GA-072.
- Known reds outside scope (V-9): `tests/acceptance/test_decide_guard.py`, `tests/acceptance/test_judge_calibration.py`.

## Green (reference)
v3 contract suite 24, graph API 35, EDITPLUS backend 11, transfer backend 8, live store 6, `tests/js` about 386.

## Shared page modules with REPLAY
`viewer.js`, `drawing.js` (`hexagon(t, dashed, change)` marks), `app.js`, `api.js`, `history.js` under `graph_app/`. REPLAY is merged; it added `showSeveral` and `addConfirmedLine` in `viewer.js`. D-693: the second to merge resolved. Do not break them; run `node --test "tests/js/*.test.mjs"` after any change there.

## Smoke (Deploy; the owner's yes is needed)
- SMOKE-EDITPLUS-001: throw-away DB `mia_smoke`.
- SMOKE-EDITPLUS-002: living MVP; `cp2.multi` must be added to the living MVP's copy volume first (D-908).

## Owner-only items
1. `git push -4` of `goal/v4.editplus` and of `goal/v4` (handover commit `358a1856` is not pushed yet).
2. All gates (Approved, Verified, Validated); amendments installed through `tools/apply_amendment_aNNN.sh`; ticking boxes.
3. The Firefox look at REQ-GA-158 (light and dark).
4. Removing the scratch worktree and branch (optional).

## Other lines (context, from `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-12-06-g-v4-lines.md`)
| Line | State |
|---|---|
| GRAPHAPI.CODE | `goal/v4.graphapi.code`, Plan step 1 |
| KOKORO | Explore (Opus) after EDITPLUS and GRAPHAPI.CODE; not started |
| BUILDER, MIGRATION | merged; Deploy (owner) |
| CHATPIPE | another session owns it; do not touch its goal folders |
| Dependabot cleanup | later, its own goal |

## Rules reminders
- Worktrees only; never edit the main checkout. Name the paths in every `git add`.
- IDs only through `/home/maldun/prog/Python/MIA/id_registry.py`. EDITPLUS blocks: REQ-GA 140-199, REQ-API 96-104, A 270-279.
- Test python: `/home/maldun/prog/Python/venvs/mia312/bin/python`.
- Never edit protected paths (`tests/acceptance/`, `tests/helpers/`, `contracts/`, `eval/`); a wrong protected test means stop and report.
- Before a long real model run: `ListAgents` and a message to running sessions.

## Start prompt (new session)
```
Continue G-V4.EDITPLUS. Read /home/maldun/prog/Python/MIA/CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/handover-2026-12-07-editplus-t03.md,
then T-03 of /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus/specs/mia/goals/G-V4.EDITPLUS/plan.md.
Work in the worktree /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-editplus (branch goal/v4.editplus, head 662bbab1).
Check git status and git log, and ListAgents, and whether the T-03 implementer's uncommitted changes
(viewer fixes, defects/T-03.json, log entry) are in the worktree. If yes: review the diff, run the T-03 tests, close T-03
(owner's Firefox look at REQ-GA-158 stays his). If not: ask the owner. Then T-04 (saving the arrangement, TC-GA-145 now possible).
New IDs only through /home/maldun/prog/Python/MIA/id_registry.py. Load dev-workflow. Do not push; never edit Status lines.
```
