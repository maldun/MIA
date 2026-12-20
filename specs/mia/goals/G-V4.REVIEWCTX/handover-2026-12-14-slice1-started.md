# Handover: G-V4.REVIEWCTX, slice 1 started, builder run stopped (2026-12-14)

For a fresh session. Read `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/CLAUDE.md` first, then `handover-2026-12-14-deploy-partial.md` (the state of Deploy; it is still valid). Work in the `goal-v4` worktree on `goal/v4`. Nothing of this session is committed.

## What was done
- Re-ran SMOKE-REVIEWCTX-001 on a fresh copy of the living MVP's store: still red, 0 graphs (7 missing).
- The owner asked the agent to do slice 1 and chose: documents from `~/Documents` (candidates picked by the agent, approved by the owner), target = the living MVP volume `mia-live-data-cfa9e15b-20261214-003327`.
- The builder route (`/api/builder/runs`) needs an owner login, which the agent does not have. So the agent wrote `specs/mia/goals/G-V4.REVIEWCTX/slice1_build.py` (new, uncommitted): it creates the graphs and the registry through `GraphModel` and runs `context_builder.build` (MP-light, `gemma4:12b-it-qat`, host Ollama `localhost:11434`) plus `saved_version` on each document, the same code the route runs. Usage: `python -I slice1_build.py <copy of the files store>` (the store copy needs the `db` content, see below).
- It ran on a scratch copy (`$CLAUDE_JOB_DIR/tmp/work_store`, will be deleted with the job) and was **stopped by the owner after one document**. Result in the scratch copy only: 7 graphs created (`ctx.none`, `ctx.fields`, `ctx.review`, `ctx.optimisation`, `ctx.signals`, `ctx.numerical_analysis`, `ctx.algebra`), `ctx.review` got 3 proposals from the DevOps review (version 2). No other document was read. **The live volume was not touched.**

## Approved source documents (all under `~/Documents`)
| Graph | Documents |
|---|---|
| `ctx.review` | `mia-reviews/2026-11-29-devops-impact/review-2026-11-29-what-is-the-impact-of-devops.md` (the only review there: a thin base) |
| `ctx.optimisation` | `skripten/Optimierung.pdf`, `skripten/nonlin-opt.pdf`, `skripten/Introduction to the Theory of Nonlinear Optimization, Jahn, Springer 2007.pdf` |
| `ctx.signals` | `skripten/zid_ebooks/A Student's Guide to Fourier Transforms/A Student's Guide to Fourier Transforms.pdf`, `skripten/Analysis/fourieranalysis.pdf` |
| `ctx.numerical_analysis` | `skripten/Numerik Skriptum.pdf`, `skripten/spektral_elements.pdf`, `skripten/PDE-Skriptum.pdf` |
| `ctx.algebra` | `skripten/Algebra_1+2_skript.pdf`, `skripten/Skriptum_Lineare_Algebra_1.pdf`, `skripten/Skriptum_Lineare_Algebra_2.pdf` |

`ctx.none` stays empty. `ctx.fields` is written by hand in the script: `other` first (no keywords, graph `ctx.none`), then the four fields with keywords the agent proposed (the owner confirms or changes them; the source note says so). Budgets: 800 for the five knowledge graphs and `ctx.none`, 400 for `ctx.fields`.

## Open, in this order
1. **Re-run the builder.** Each PDF can take up to 10 minutes (limit per document: 600 s, 300 proposals), so about an hour for all 11. First `ListAgents` and message running sessions ("real run for about an hour, please hold model tests"). Copy the store as in the Deploy handover (`podman unshare ... cp -r <volume>/_data/db/. <dir>/ && chown -R 0:0 <dir>`), run the script in the background, and check the log; it prints one line per finished document and `FAILED` lines for a document that could not be read (a scanned PDF may have no text).
2. **Look at the result in the copy** before anything goes to the live volume: `python tests/smoke/smoke_reviewctx.py --files <copy>` (proposed items are not findings, so it can be green with no confirmed knowledge).
3. **Bring the graphs into the living MVP.** The app holds the store while it runs; the open question is how to write there safely (copy only the new graph files into the volume, or import through the app with the owner's login). Decide with the owner; do not stop the MVP's containers without asking.
4. **The owner confirms or discards every proposal** in the graph editor (each item keeps its source note) and checks the registry keywords. The agent cannot confirm items.
5. Then the steps of the Deploy handover: SMOKE-REVIEWCTX-001 green, SMOKE-REVIEWCTX-002 (real model, about 2 minutes, hold message first), fill the two rows of `deployment-record.md`, commit with named paths, the owner ticks Deploy done in `goal.md`, then Validate (VAL-017 to 019, INFO-RCX-001).

## Things to know
- Uncommitted in the worktree: `slice1_build.py` and this handover. Name the paths in `git add`. The script is a helper, not part of the product; the owner decides whether it stays in the repo.
- The scripts and scratch stores of the job (`$CLAUDE_JOB_DIR/tmp`) go away with the job; the script copy in the goal folder is the durable one.
- The builder proposes only; every item stays marked proposed until the owner confirms it.
- IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`. Never edit protected folders or Status/sign-off lines; never `git push` (the owner: `git push -4`).
