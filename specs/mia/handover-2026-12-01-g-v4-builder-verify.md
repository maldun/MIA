# Handover: G-V4.BUILDER Verify (2026-12-01, evening)

For a **fresh session on Sonnet** that never saw the implementation (CLAUDE.md: Verify runs in a fresh session, never Haiku). Replaces `handover-2026-12-01-g-v4-builder-t09.md` for BUILDER (kept as history). Read `CLAUDE.md`, then this file. Load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`.

## What to verify
- Line of work `goal/v4.builder`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`, head at the end of Implement (the commit of this handover). Base: tag `plan-baseline-builder` (plan gate, D-880). `goal/v4` was merged in once (`b46e1d80`, CONTEXT and the other lines); compare protected files against the tag **and** that merge.
- Plan package: `specs/mia/goals/G-V4.BUILDER/` – `goal.md` (OC-1 to OC-5), `high-level-spec.md` (HR-001 to 015), `requirements.md` (REQ-CGB-001 to 046, REQ-GA-200 to 209, REQ-API-090 to 095, IF-106, IF-107), `test-spec.md`, `test-requirements.md` (TR-BUILDER-001 to 010), `plan.md` (T-01 to T-09), `page-interface-note.md`, `implementation-log.md` (tasks, findings, stop conditions, unspecified behavior).
- Decisions of the goal: D-520 to D-539, D-870 to D-889, D-940 to D-944 in `specs/mia/review-log.md`.

## Amendments to check against the protected files
Installed after the plan gate, each by the owner (`plan: A-xxx installed` commits): A-294 (`a1413c8e`), A-296, A-297 (`a6376982`), A-298 (`2db57e04`), A-299 (`0fa16c98`), A-300 (`cc5d4550`), A-301 (`8c3fe49d`), A-302 (`72236e78`), A-303 (`151edf3e`), A-304 (`ad55d795`). Drafts under `specs/mia/amendments/A-2xx/`, `A-30x/`; apply scripts `tools/apply_amendment_a2xx.sh`, `a30x.sh` (look-first by default). A protected file must equal its last installed draft, or the state of `goal/v4` merged in; anything else is a finding. REQ-GA-209 was approved by the owner's word in the session and written by the agent (`598d1799`).

## Checks to re-run (clean environment)
- Unit: `/home/maldun/prog/Python/venvs/mia312/bin/python -m unittest discover -s tests` (about 12 min; at T-05 2768 OK, 4 skipped, 2 expected failures; more since).
- Builder acceptance: `tests/acceptance/test_builder_*.py` (the venv python; TC-CGB-049 needs Playwright's Firefox, in the venv).
- JS: `node --test "tests/js/*.test.mjs" "tests/acceptance/*.test.mjs"` (348 of 348 at the end).
- Traceability, SysML (`bash tools/check_sysml.sh`, `python3 -I tools/check_sysml_model.py .`), `agent_check.py` as CLAUDE.md names them.
- Real model (main session only, after `ListAgents` and a message to running sessions): TC-CGB-024 (equivalence with option 1 on MP-light and MP-full, `eval/suites/builder_equiv`, TR-BUILDER-004: warm-up first, one re-run in a fresh process for a difference), TC-CGB-051 (`MIA_BUILDER_NETCHECK=1 MIA_IMAGE=localhost/mia:g-v4-builder PODMAN=<wrapper>`; the owner's stack reaches Ollama at `host.containers.internal`, so the run maps `ollama` with `podman run --add-host ollama:host-gateway`, D-944; rebuild the image from the head first: `podman build --pull=never -f deploy/Containerfile -t localhost/mia:g-v4-builder .`). Implement's run of TC-CGB-051: green 2026-12-01 19:18 at `e599d34a`.
- Not in Verify: SMOKE-BUILDER-001 runs after the merge on the living MVP, started by the owner with the login (D-944); feedback slices with the owner (`specs/mia/deployment/feedback/builder-slices-protocol.md`).

## Points worth a close look (from Implement, not judged)
- The read stage's output `{event, text, items}` with the event first because the run log keeps 200 characters (D-941): is REQ-CGB-037 met in a real run record?
- `read_context` is an `APP_BUILT` name of `common_operations`; Core binds it for both runners (`core.py`).
- The app model adapter `context_builder.model_for` (D-943 bug 3): pins to profiles, `think` dropped from options, reply text read as JSON.
- `#confirm-all-proposed` is enabled only while an item is marked; a graph with only marked connections left cannot be cleared from the page (implementation log, Unspecified behavior).
- The stored workflow's id `context.build@1` in the checks' store vs `context.build` in the run record (A-304 note).
- The T-06 decisions under "Unspecified behavior" (own guard, runs in daemon threads with state in memory, the save goes to the live store, not through the graph copy).
- Feedback slice 1 was never held (implementation log, "Feedback slices").

## Rules
- Protected files change only by an amendment the owner installs; findings that need one: draft it, the owner installs.
- New IDs only from the shared register: `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.BUILDER --what "..."` (BUILDER's blocks: D-940 to 959, next D-945; A-300 to 309, next A-305; TD-150 to 159). Verify findings: V-1 and up.
- Name paths in every `git add`. Only the owner pushes (`git push -4`). The verdict box is the owner's: leave `[ ]`.

## Other lines (for context only)
- MIGRATION: ready for the owner's merge after `tools/apply_merge_g_v4_migration.sh` (in its worktree) and the Verified marks; see its `merge-request.md`.
- KOKORO: proposed (D-756), after all other subgoals; stage 2 repository `https://github.com/maldun/MIA-Kokoro.git`.

## Start prompt
```
Verify G-V4.BUILDER (Phase 4) as a fresh reviewer, on Sonnet. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-verify.md.
Work in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder. Load dev-workflow, verify-phase, agent-app, agent-app-verify.
Draft specs/mia/goals/G-V4.BUILDER/verification-report.md; leave the verdict box empty. Real model runs only after ListAgents. Do not push.
```
