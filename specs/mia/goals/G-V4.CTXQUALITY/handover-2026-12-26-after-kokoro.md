# Handover G-V4.CTXQUALITY, 2026-12-26: back after KOKORO

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. The state of the goal and its order of work are in `handover-2026-12-22-next-session.md`; this note says only what changed since, and what comes first.

## What changed outside this branch
- G-V4.KOKORO is closed and in `goal/v4` (pushed, `4e58e122`): the core is the installed package `mia-kokoro` from https://github.com/maldun/MIA-Kokoro, pinned at `7cf20eb` in `requirements.lock`; local clone `/home/maldun/prog/Python/MIA-Kokoro`.
- The core's modules at the root of MIA (`core.py`, `common_operations.py`, ...) are 15-line stand-ins that hand out the package's module.
- The core brings its own skills and library entries (context builder, extraction, verification).
- This branch is 100 commits ahead of and 313 behind `goal/v4` (merge base `6f70e86d`, 2026-12-19).
- The venv `mia312` already holds the pinned core. If it ever does not: `deploy/RUNBOOK.md`, "The lock" (`--force-reinstall`).

## First: merge `goal/v4` into this branch
Simulated with `git merge-tree`, not done. Five conflicts:

| File | Proposed resolution (not tried) |
|---|---|
| `core.py`, `common_operations.py` | take `goal/v4`'s stand-in; move this branch's change into MIA's registrations (below) |
| `specs/mia/architecture.sysml` | by hand; then `bash tools/check_sysml.sh specs/mia/architecture.sysml` and `python3 -I tools/check_sysml_model.py .` |
| `specs/mia/goals/G-V4/goal.md` | keep both sides' records |
| `tools/gen_node_requirements_model.py` | by hand; regenerate and compare with the model |

**The core change of this branch** only adds `review_steps_core.FUNCTIONS` (`review_search`, `review_snowball`, `review_order`) and `paper_reader.FUNCTIONS` (`read_paper`) to the core's function tables. Proposal: MIA hands them in through `mia_registrations.py` (`parts()`, the `functions` of her `AgentParts`), like any agent. Then MIA-Kokoro does not change and the pin does not move. The `code.review_*` and `code.read_paper` nodes do not call `ops.call`, so the process-wide table (TD-161) should not be needed. Both points are read from the code, not run.
If a part turns out to belong in the core, that is the owner's decision: a change in MIA-Kokoro (the owner pushes), then a new pin with a decision number (`deploy/RUNBOOK.md`, "The lock").

## Things likely to turn red after the merge (guesses, check first)
- Checks that count or list skills and library nodes: since A-393 they count MIA's plus the core's; this branch adds `review_core_term`, its node and pipelines.
- `tests/acceptance/test_skill_conversion.py`: was red already (no conversion record for `review_core_term`; one line in `skill_converter.py`, which is MIA's own file, not in the core).
- `tests/acceptance/test_reviewctx_routes.py` TC-RCX-013: red before KOKORO, not this goal's.
- Code that found core files by path (`mia_kokoro/...` or the root) in this branch's new tests and tools.
- `tests/test_tailscale.py` reaches the real `tailscale serve` and can hang: put a stub `tailscale` first in `PATH`.

A protected check that needs a change is an amendment the owner installs, not an edit. The A, D and TD blocks of this goal: A-340..349, D-1000..1019, TD-180..189; check each number in `/home/maldun/prog/Python/MIA/ID-REGISTRY.md` with `id_registry.py` (some may be used up).

## Then, in the old order
1. Conversion record for `review_core_term`.
2. Verify S1a in a fresh session (`handover-2026-12-21-s1a-verify.md`); it now verifies the merged tree.
3. S1: re-record the review corpus, then the comparison runs (about 7 hours each; `ListAgents` first).

## Where to start
Suggested first message of the new session: "Read `specs/mia/goals/G-V4.CTXQUALITY/handover-2026-12-26-after-kokoro.md` in the worktree `goal-v4-ctxquality` and do the merge and the conversion record."
