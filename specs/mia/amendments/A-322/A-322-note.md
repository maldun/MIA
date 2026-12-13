# A-322: the protected tests hand MIA's parts to the core explicitly (D-973)

**Status:** Draft, 2026-12-13 (G-V4.KOKORO, Plan step 5). Install: `bash tools/apply_amendment_a322.sh` (look), `--do` (install). The owner installs and commits.

## Why
D-973: the core holds no agent's parts in a module variable and falls back to no agent by module name. Today `Storage(backend)` loads MIA's tables by name, `common_operations.FUNCTIONS` and the harness targets hear MIA's registration. Without that default, a protected test that builds a bare `Storage(...)` or reads `FUNCTIONS` has no MIA tables, functions or targets.

## How it was found (measured, not read)
The prototype branch `prototype/g-v4.kokoro` (its code files overlaid on this branch's tree) was run with its two MIA defaults set to None (`agent_registry.DEFAULT_AGENT`, `storage.DEFAULT_AGENT_TABLES`), each protected acceptance and contract file as a script (117 files). Result: **36 files fail** without the defaults (the same 36 pass with them, except 7 that fail the same way in this scratch export with the defaults on and are not part of this).

## What changes (43 files, 135 changed lines, plus one new helper)
| Change | Files | Behaviour |
|---|---|---|
| new `tests/helpers/mia_agent.py`: `Storage`, `table_definitions`, `functions`, `Harness`, `tables`, `parts` | 1 new | the one place that knows both sides, as `mia_registrations.py` is for the product; calls follow IF-407 |
| `from storage import Storage` (and `table_definitions`) becomes `from mia_agent import …` | 38 | with the layer of today the helper does what the code does today; with a layer that has `TableSet` it passes MIA's tables explicitly |
| `H.Harness(` becomes `mia_agent.Harness(` | 3 (digest score, digest production, eval platform) | MIA's targets `text_rules` and `digest` are added by the helper |
| `ops.FUNCTIONS` becomes `mia_agent.functions()` | 2 (common operations, skill binding) | the core's functions and MIA's |
| contract.py's real storage adapter | 1 | builds the layer it loads by path with MIA's tables |
Left alone on purpose: `test_core_*`, `smoke_core_graphs.py`, `context_graphs.py` (they test the core on the core's tables only; they pass without the default).

## Checked both ways
**Today's code (old default):** after `--do` on a copy of this worktree the amended files still pass (common operations, skill binding, digest, eval platform, workflow library, context API, edit backend, IF-102, IF-203 v4) and the six IF-406..411 suites are unchanged. The amendment can be installed before SEAMS.

## Result on the scratch tree with the prototype code (defaults off)
36 failing files before; **21 fixed** by this amendment (15 left: 7 not related, 8 below).

## What the amendment cannot fix: 8 files that need MIA's wiring in the product code (SEAMS)
`test_editplus_backend`, `test_transfer_backend`, `test_view_backend`, `test_tiny_profile`, `test_skill_run_view_restart` and `test_skill_run_view_browser` start the backend as a subprocess (`python -m MIA`); `test_eval_platform` (the CommandLine test) runs `tools/eval.py`; `test_skill_binding` runs a rule through the old runner's function lookup. In each, the product builds its own `Storage`, `Harness` or registry. After D-973 MIA's own entry points (`web_app`, `tools/eval.py`, the old runner) pass her parts in; the protected tests then pass unchanged. That is a task of SEAMS (IF-406: `build(parts=…)`), and these 8 files are the acceptance check that MIA's wiring is complete. Not a test change; nothing to amend.

## Not covered (not protected)
The ordinary tests directly under `tests/` (not `tests/acceptance` and so on) build `Storage(...)` bare too; they are the agent's own and change inside the SEAMS tasks.

## After SEAMS
`mia_agent.py` follows IF-407; if SEAMS changes the constructor of `TableSet`, `AgentParts`, `Storage` or `Harness`, this one helper changes by a small amendment, not the 43 files.
