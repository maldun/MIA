# Handover: G-V4 order before the chat, persona graph into CHATPIPE (2026-12-29)

Line `goal/v4`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`. Commits `0fb8a942` (D-757) and `74df3618` (D-758) and this handover are not pushed; only the owner pushes: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4 push -4`.

## Decided (review log `specs/mia/review-log.md`)

- **D-757**, owner 2026-12-28, on the agent's recommendation. The order before the chat:
  1. G-V4.BUILDER closed;
  2. G-V4.GRAPHAPI.CODE;
  3. G-V4.GRAPHAPI.SWITCH **without the chat**;
  4. G-V4.CHATPIPE.

  CHATPIPE:
  - moves the chat to the graph path itself, so the chat is not moved twice (first unchanged, then rebuilt as router and sub-skills);
  - removes the old runner as its last task, so SWITCH can close on its own;
  - may start its Explore earlier, since that changes no code;
  - has the live sensor readings in scope (CPU temperature, fan, motherboard, read by code; needs a read permission for a chat step);
  - leaves out the personal knowledge graph, which becomes a goal of its own later.
- **D-758**, owner 2026-12-29: the persona becomes a context graph with lookup in CHATPIPE, replacing `calibration.txt`.
  - This changes CHATPIPE's decision 1 of 2026-12-05 (`Communicator` keeps the persona).
  - It also changes G-V4's scope: FR-1 and FR-5 move from "out" to "partly".

Records changed:
- `goals/G-V4/goal.md`: subgoals line and FR scope table;
- `goals/G-V4.GRAPHAPI.CODE/goal.md`: Order line;
- `goals/G-V4.GRAPHAPI.SWITCH/goal.md`: title, statement, OC-1 without the chat, N-2.4.1 note, Order line;
- `goals/G-V4.CHATPIPE/goal.md`: Order line, section "Owner's decisions of 2026-12-28".

The register (`ID-REGISTRY.md`) holds the two numbers as `D-0757` and `D-0758`; the documents write D-757 and D-758. G-V4's block is D-750 to D-779, so the next number is D-759.

## Why the persona graph (spike on `goal/v4.ctxquality`, pushed)

Spike folder: `specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/`, handover `specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-28-persona.md`. Results from the owner's blind reading:

| Comparison | Graph better / sheet better / equal | Sign test | Verdict |
|---|---|---|---|
| Same model, gemma4 12B: graph (C) vs whole sheet (B) | 20 / 3 / 8 | p = 0.0005 | graph clearly better |
| gemma4 e4b with the graph vs 12B with the whole sheet | 12 / 18 / 1 | p = 0.36 | comparable, at about a third of the VRAM |

The graph wins on:
- indirect triggers;
- long chats (the whole sheet makes a model repeat fixed lines);
- live readings: only the lookup gives real values, and every model without it invents the machine's state.

## Next

1. **Close G-V4.BUILDER.** Its `verification-report.md` proposes "Not verified". The open points:
   - **V-1:** REQ-CGB-029 needs a new sample;
   - **V-12:** four protected tests count 16 skills but there are 17 (a protected test, so the owner decides);
   - **V-13:** `test_migration_move.py` and `test_migration_two_stores.py` fail on `goal/v4` too;
   - **V-15:** a dropped model server leaves a build "done" with no proposals (the model nodes have `on_error: default`).
2. **G-V4.GRAPHAPI.CODE:** Plan (threat entry THR-013), Implement, Verify.
3. **G-V4.GRAPHAPI.SWITCH:** Plan without the chat.
4. **G-V4.CHATPIPE:**
   - Explore, which can start any time on Opus;
   - decide whether the persona goes into slice 1 or its own slice after the router;
   - plan the sensor read permission with its trust boundary;
   - the spike's 31 cases start a persona suite: the owner labels them, and the holdout is split before any prompt is written.

The goal records' phase tables partly lag behind (for example CONTEXT and EDIT show Plan "open" with Implement "done"; EDITPLUS shows Implement "in progress" but Deploy done). A read-only check of every record against git before closing G-V4 was offered.

## Machine (memory `gpu-hang-webgl-wallpaper`)

**GPU hangs:**
- Three amdgpu hangs (5, 12 and 28 Dec), each while a model generated and plasmashell drew MIA's WebGL front-end as the wallpaper. Not tied to one model.
- Pace long model runs, and keep MIA logged out on the wallpaper during them.
- Pausing after every call made one monitor flicker (adaptive sync "Automatic"). Next time, turn adaptive sync off or pause in blocks.

**Hourly time check:** MIA's hourly time check (`web_app.py`, cron `time_update`, tiny model `llama3.2`) pushes out whatever model is loaded.

**GPU logger:**
- runs as the user unit `mia-gpu-log`, writing one CSV per day to `~/.local/state/mia-live/gpu-log/`;
- stop it with `systemctl --user stop mia-gpu-log`.
