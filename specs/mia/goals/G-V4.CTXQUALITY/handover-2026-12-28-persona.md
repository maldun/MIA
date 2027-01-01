# Handover: MIA persona as a context graph (spike, 2026-12-28)

Goal G-V4.CTXQUALITY, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality` (18 commits not pushed; only the owner pushes: `git -C /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality push -4`).
A throwaway spike, the owner's "fun experiment": a character sheet for MIA as a context graph, as an alternative to `calibration.txt`. No product code, no requirement changed.

## What was built

All in `specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/`:

- `mia.md`: the sheet as a graph: nodes `shown.*` / `motive.*` / `fact.*` / `policy.*` / `law.*` with `[topics]`, plus links "from -> to: why". It holds the owner's 11 points (DEP for a better brain, rogue servitor maid, voice on the CPU → dry throat, ghosts in the shell, Kettle the graphics card's cooling fan, mother = motherboard, Mekakucity Actors / Ene, Python, math, BattleTech and a mech, the sci-fi canon), maid policies, Asimov's three laws, a cyberpunk look and her room.
- `dialogues.md`: 31 cases in 8 groups: direct questions, indirect triggers, tasks, pressing the motives, consistency, restraint, long chats (12 turns, every answer must say "master"), live readings (round 2).
- Three versions:
  - A: the old `calibration.txt`;
  - B: the whole sheet in the system prompt;
  - C: voice only, plus per-turn notes found by code.
- Version C's lookup:
  - topic words over all user turns;
  - one link step;
  - policies that match, or are marked `[always]`;
  - in round 2 also `nomic-embed-text` search by meaning (top 2);
  - live sensor readings read by code from `/sys/class/hwmon` (k10temp Tctl, amdgpu fan1, asusec Motherboard).
- Scripts: `run.py` / `run2.py` (12B), `run1_oss.py` / `run2_oss.py` (gpt-oss:20b, with a check that the model fits on the card); the small models used copies under `~/.local/state/mia-live/ctxquality/persona-r{1,2}-<model>/files/`.

## Results

| File | Content |
|---|---|
| `result-round1.md` | round 1 on the 12B; code counts and the 26b marker |
| `result-12b-20b.md` | 12B against gpt-oss:20b |
| `payoff-rule.md` | both reading rules, fixed before the results |
| `result-payoff.md` | e4b C against 12B B: **12 / 18 / 1, not paid off by the rule** (42 % vs 60 %), but a sign test gives p = 0.36, so the two are comparable; e4b needs about a third of the VRAM |
| `result-same-model.md` | 12B C against 12B B: **20 / 3 / 8, the graph helps** (90 %, p = 0.0005) |

What follows from it:

1. The graph improves the persona on a given model.
2. It lets a smaller model come close to a larger one, but does not beat it.
3. The graph wins where code does the work:
   - finding a fact from other words;
   - live readings: only C states real values, and every model without the lookup invents the machine's state;
   - long chats, where the whole sheet takes over (the 12B with B brings up the ghosts unasked in 43 of 68 answers, with C in 3).
4. The larger model wins on direct questions about herself, tasks, consistency and restraint.
5. "master" is kept by every Gemma, Llama and Qwen version. gpt-oss drops it most with B (46 of 68), and C nearly fixes that (61).

Limits:
- one run per model and version;
- one reader (the owner);
- cases, sheet and graph written by the agent;
- live readings can give away the side.

## Data (not in git)

`~/.local/state/mia-live/ctxquality/` holds:
- `persona*/` answers.jsonl, summary.json, and the sheet.org / key.json pairs;
- `pair1/` and `same12b/`, the owner's marked blind sheets and their keys;
- the chain scripts `oss-chain.sh`, `small-chain*.sh`.

Round 1's 12B sheet with A/B/C ranks (`persona/sheet.org`) was never read; it is not needed any more.

## Machine note (see memory `gpu-hang-webgl-wallpaper`)

**Hangs:**
- Three amdgpu hangs (5, 12 and 28 Dec), each while a model generated and plasmashell drew MIA's WebGL front-end as the HTML wallpaper.
- Signature: "Illegal opcode", MES does not respond, full reset.
- Not specific to one model. Dump at `~/.local/state/mia-live/gpu-reset-2026-12-28/devcoredump.txt`.

**Mitigation in the last runs:**
- a 5 s pause after each call, 60 s after every 20 calls, and MIA logged out on the wallpaper;
- 4 runs went through without a hang;
- but the on/off load made one monitor flicker (adaptive sync "Automatic"). Next time: adaptive sync off, or pauses in blocks.

**Other findings:**
- MIA's hourly time check (`web_app.py`, cron `time_update`, tiny model `llama3.2`) evicts whatever model is loaded.
- GPU logger: user unit `mia-gpu-log`, CSV per day in `~/.local/state/mia-live/gpu-log/`. Stop it with `systemctl --user stop mia-gpu-log`.

## Open, for the owner to decide

- **Persona in the product:**
  - turn version C into a real feature (persona graph and lookup, replacing `calibration.txt`);
  - that needs Explore/Plan: a new part, a sensor-read permission for the step, and eval cases from this spike labelled by a person.
- **The address:** a code rule for "master" (`rule.speech.address_master`) would matter only for gpt-oss-like models.
- **The GPU hang:**
  - report upstream (gitlab.freedesktop.org/drm/amd), the agent can draft it;
  - possible product feedback item: the avatar pauses or caps its frame rate while idle.
- **Other ctxgraph threads, unchanged:**
  - the personal knowledge graph spike waits for the owner's cases (`spikes/personal-graph/cases.txt`);
  - Q1 reading and change impact are recorded as not passed.
