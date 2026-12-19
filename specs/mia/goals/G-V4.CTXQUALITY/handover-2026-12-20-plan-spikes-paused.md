# Handover: G-V4.CTXQUALITY, Plan step 0 done, spikes paused (2026-12-20)

For a fresh session on Sonnet. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. Nothing is pushed (the owner pushes: `git push -4 -u origin goal/v4.ctxquality`). Previous handover: `handover-2026-12-19-explore-done.md` (still valid for decisions, inputs and rules).

## State
- **Step 0 done:** `goal.md` agreed by the owner (ticked in Emacs 2026-12-19, here and in `../G-V4/goal.md`), committed `b48c58e6`. OC-1 to OC-14 by slice (S1: OC-1 to 5, S2: OC-6 to 12, S3: OC-13, 14).
- `goal_check.py` errors GL3/GL10 for this goal come from the check reading only `specs/mia/top-level-spec.md`, not the goal-local TLS (REVIEWCTX shows the same); not fixed, not a blocker.
- Correction to the old handover: `goal/v4.reviewctx` **is** merged into `goal/v4` (`cfa9e15b`, `3f287b58`), and `goal/v4` is merged into this branch (`c0b17ba8`).
- No `spikes.md` yet; no HLS.

## Spike (a): judge model, paused
Script `spikes/judge_spike.py` (committed). Output `/home/maldun/.local/state/mia-live/slice1/spike-a/*.jsonl` (private, passages inside). The owner's labels are read only by `report`, never by `run`.
- Prompt: the owner's bar from the TLS quality notion, five letters F/S/O/V/?; temperature 0, seeds 11/12/13, `num_ctx` 8192, think off (gpt-oss: think low), JSON schema output.
- Pins (digests): gemma4:12b-it-qat `38044be4f923e5a5…`, gemma4:26b `001e5dafc3c77684…`, gpt-oss:20b `f38aa0c53da5f8c4…` (full digests via `curl -s localhost:11434/api/tags`).
- **gemma4:12b-it-qat, done (180 calls):** owner-rated items 56 (4 owner "?" left out), F/not-F agreement 43/56, **kappa 0.55**, judge **stricter 12** (items 11 12 13 22 24 31 32 37 38 39 52 54), **more lenient 1** (item 35), exact 5-class 36/56, **0 items flip between repeats** (temperature 0: the three seeds give identical answers), median 1.0 s per call. Owner "?" rows: 33→S, 44→V, 45→V, 60→F.
- **gemma4:26b, 9 of 180 calls** (stopped at the owner's request). Spills ~20 % to CPU: 12 to 20 s per call when the CPU is free, 35 s and more with Docling running. Remaining ~171 calls ≈ 50 min on a free CPU.
- **gpt-oss:20b, not started.** One smoke call: 99 s including the model load.
- Resume (skips done calls): after `ListAgents` and a note to running sessions,
  `cd specs/mia/goals/G-V4.CTXQUALITY/spikes && python3 -I judge_spike.py run /home/maldun/.local/state/mia-live/slice1/spike-a /home/maldun/.local/state/mia-live/slice1/sample60.json gemma4:26b gpt-oss:20b`
  then `python3 -I judge_spike.py report /home/maldun/.local/state/mia-live/slice1/spike-a /home/maldun/.local/state/mia-live/slice1/sample60-rating.org`.
- Open for the next session to decide (and say so in `spikes.md`): the repeats at temperature 0 add nothing; either keep them as the measured determinism (0 flips is a finding) or ask the owner whether a temperature > 0 round is wanted. Don't change the prompt to fit the labels: the sample is spike material, seen while designing.
- The 12 "stricter" items are the second-look list (D-1004): the owner may correct his own rating or accept the judge's.

## Spike (b): document reader, partly done
Script `spikes/reader_spike.py` (committed). Output `/home/maldun/.local/state/mia-live/spike-b/<reader>/` (private). The gold review amaro-2025 is never read (the script skips it).
- Installed at the owner's request (2026-12-19, "Both", "agent may fetch"): podman image `docker.io/lfoppiano/grobid:0.8.2` (CPU); throwaway venv `/home/maldun/prog/Python/venvs/docling-spike` (Docling with CPU-only torch). Neither is a project dependency; the HLS decides that with the owner.
- **pypdf and GROBID done**, metrics (`reader_spike.py metrics OUT_DIR`): citation lines left in the text / repeated short lines (headers) / broken words:

  | Document | pypdf | GROBID |
  |---|---|---|
  | amaro metrics KPIs MLR | 82 / 77 / 163 | 1 / 0 / 0 |
  | arxiv-1909.05409 | 14 / 28 / 43 | 0 / 0 / 0 |
  | arxiv-2211.04101 | 21 / 0 / 82 | 0 / 0 / 0 |
  | DORA 2024 | 4 / 565 / 25 | 0 / 69 / 1, **0 tables** |

  GROBID: 2 to 26 s per document, the bibliography split off (38 to 219 entries). **Not checked yet:** whether GROBID lost body text (its text is 60 to 80 % of pypdf's; the reference share explains 10 to 29 %) and what the 69 repeated lines in DORA are. Check by sampling sections against the PDF.
- **Docling not run** (stopped before its first document finished; no output). Run: `/home/maldun/prog/Python/venvs/docling-spike/bin/python -I reader_spike.py docling /home/maldun/Documents/mia-reviews/devops-sources-2026-12-19 /home/maldun/.local/state/mia-live/spike-b` (CPU heavy for minutes per document; don't run it beside gemma4:26b, it slows the judge about 2x). GROBID: `podman run -d --rm --name grobid-spike -p 127.0.0.1:8070:8070 docker.io/lfoppiano/grobid:0.8.2`, stop it afterwards.

## Next, in this order
1. Finish spike (a) (26b, gpt-oss) and spike (b) (Docling, content-loss check of GROBID, DORA tables).
2. `spikes.md` with both results; results become `ASM-` entries (IDs via `id_registry.py`), the judge pin and the reader are proposals for the HLS.
3. HLS (step 1a): technology, the two new dependencies (owner approves each), a measure per outcome, hard bounds; split proposal (is the measure its own node?).
4. S1 eval spec and baseline (handover of 2026-12-19, step 4).

## Rules (unchanged)
IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`; D-1006 onwards (block D-1000 to 1019), A-340 to 349, TD-180 to 189. `ListAgents` and a message before any real model run. Never `ollama pull`/`rm`, never `git push`, never edit protected material, never touch the living MVP's volume.

## Start prompt
```
Continue Plan of G-V4.CTXQUALITY in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality (branch goal/v4.ctxquality).
Read CLAUDE.md, then specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-20-plan-spikes-paused.md, goal.md and top-level-spec.md.
Load dev-workflow, agent-app, plan-phase, agent-app-plan. Finish spikes (a) and (b), write spikes.md, then the HLS.
Do not push; do not touch the living MVP's volume.
```
