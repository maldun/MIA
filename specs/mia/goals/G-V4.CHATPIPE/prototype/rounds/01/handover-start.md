# Handover: start prototype run 01 of G-V4.CHATPIPE (2026-12-29)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4-chatpipe`, branch `prototype/g-v4-chatpipe`, cut from `goal/v4` at `6413f96b`. Nothing is pushed; only the owner pushes.

## Read first (in this order)
1. `specs/mia/goals/G-V4.CHATPIPE/prototype/rounds/01/run.md`: the authorization. Level MVP; scope FR-143 to FR-150, NFR-043, NFR-045, NFR-046; budget one session of about 3 hours and at most 2 short model runs on MP-light; what the agent may and may not do; stop rules.
2. `specs/mia/goals/G-V4.CHATPIPE/top-level-spec.md`: approved 2026-12-29 (fingerprint `c4eca109a192`; protected during the run: propose changes in the report, never edit it).
3. `specs/mia/goals/G-V4.CHATPIPE/research.md`: sections A3 (today's chat path), B2 (persona spike), B3 (`read_context`), C1 (sensors), D1 (one chat turn), E (what it means; E1: MIA's own functions reach the core).
4. Decisions D-760 and D-761 at the end of `specs/mia/review-log.md`.
5. Skills: `dev-workflow` (`references/prototyping.md`), `explore-phase` section 1b, `agent-app-explore` step 4b.

## What to build (owner's decisions)
- The chat as a stored graph made of **MIA's own steps and library entries**, run by the core at the current pin `7cf20eb` **without any change of the core** (D-760). The core takes MIA's functions through the agent registry (IF-407, `mia_registrations.py`), `CoreOptions.functions`/`tools` and per-run `functions=` (`research.md` E1).
- Choice of the kind of answer: a MIA rule function, then a chain of two-way branches (the core's branch is two-way). Two kinds are enough for the MVP (small talk, explain); an answer to MIA's pending question goes to that question.
- Persona lookup as in the spike (D-761 (3)): topic words over all user turns + the nearest entries by an embedding model + one link step + `[always]` policies; start from the spike's graph `mia.md` (`git show origin/goal/v4.ctxquality:specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/mia.md`, lookup in `run2.py:51-99`). Add the token budget the spike lacked.
- Machine reading: a trusted MIA function that reads fixed files under `/sys/class/hwmon` only (k10temp Tctl, amdgpu temps and fan1, asusec motherboard; `run2.py:55-85`); no reading → "can't feel it", never a value (FR-150).
- Fitting the window: history counted in tokens (characters/4 as `read_context` does), oldest out first; persona and newest messages always in.
- Graph runs need trusted code steps (`KOK/graph_run.py:205-232`). G-V4.GRAPHAPI.CODE is not built yet; if the prototype cannot run its steps on the graph path at the pin, record it as a finding and fall back to what the current core allows (no core change), and say so in the report.

## Rules for this run
- Own data folder and port; never the owner's live data, the release stack or `mia-live` (port 8686).
- **Before each model run:** `ListAgents` and a short message to running sessions (shared Ollama, no queue). Pace runs; keep the MIA WebGL wallpaper logged out (memory `gpu-hang-webgl-wallpaper`). Models: MP-light `gemma4:12b-it-qat` and the embedding model only; never `gemma4:26b`. `ollama pull` is denied to agents: if the embedding model is missing (`ollama list`), stop and ask the owner.
- Prototype cases are never eval cases and never holdout; no `eval/` edits; no protected files (`tests/acceptance`, `tests/helpers`, `tests/smoke`, `tests/integration`, `contracts/`, `benchmarks/`).
- Use the test venv `/home/maldun/prog/Python/venvs/mia312/bin/python`.
- New IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`.

## Finish
- Write `prototype/rounds/01/prototype-report.md` (template `~/.claude-work/skills/explore-phase/assets/prototype-report.md`): what works, prototype tests run once, findings, proposed TLS changes, carry-over table for the owner.
- Update `prototype/status.md` (parts `working` / `mock` / `not yet`).
- Prepare `prototype/rounds/01/validation.md` from `~/.claude-work/skills/explore-phase/assets/prototype-validation.md` (one row per item in scope, unsigned) and tell the owner how to start the prototype for the try.
- Commit on `prototype/g-v4-chatpipe` with named paths; then the main line needs the report link in the TLS's "Prototype decisions" (spec check PT2) through `goal/v4`.
