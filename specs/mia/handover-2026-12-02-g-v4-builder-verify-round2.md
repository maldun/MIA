# Handover: G-V4.BUILDER, Phase 4 (Verify), round two, in a fresh Sonnet session (2026-12-02)

For the verifying session. It must not be the session that fixed things. Read `CLAUDE.md`, load `dev-workflow`, `verify-phase` and `agent-app-verify`. Verify on Sonnet, never Haiku. Do not push. The verdict boxes are the owner's. History: `handover-2026-12-01-g-v4-builder-verify-report.md` and the first draft `specs/mia/goals/G-V4.BUILDER/verification-report.md` (verdict proposed "Not verified"; box 1 ticked by the owner: findings routed).

## State
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`, branch `goal/v4.builder`, head `f8fb2fee` (`goal/v4` merged in: MIGRATION, REPLAY-free; one conflict in `web_app.py` imports, resolved as the union), plan baseline tag `plan-baseline-builder`.
- Nothing pushed since `ecfa069c` (only the owner pushes, `git push -4`).
- Decisions of the owner on the first Verify: D-945 (routes V-1 to V-8), D-946 (V-6 to Deploy preflight, V-9 outside BUILDER, V-10 gitleaks later, V-11 slice 1 held with slice 2), D-947 (two skill files, event kind `context_read`), all in `specs/mia/review-log.md`.
- Amendments installed since the first Verify and committed (`1d6d7432`): **A-306** (V-1: REQ-CGB-028 now equality only on the same scripted replies, TC-CGB-052; REQ-CGB-029 now the quality of the shipped path on a NEW sample, owner's marks, new TC-CGB-054, inspection; TC-CGB-024 and TR-BUILDER-004 are a non-gating regression log), **A-307** (V-3: REQ-WFM-060 / TC-WFM-060 general), **A-308** (REQ-GA-207 line + TC-GA-210; REQ-CGB-036 rounds up + TC-CGB-055; REQ-CGB-007 ending without case + TC-CGB-056). Re-approved by the owner: REQ-CGB-028, 029, 007, 036, REQ-GA-207, REQ-WFM-060, REQ-GA-102 is REPLAY's.
- Fixes committed: `0a7969b6` (V-2 the build runs the stored workflow `context.build` through `Core` via `context_builder.core_build(core)`, the read event `context_read` in `common_operations.run_events()`; V-4 and V-8 in `graph_app/editor.js`; two skill files `skills/context_build.md` and `skills/context_build_full.md`), `882f1292` (round 2: `REASON_OF` table in `skill_converter.py`, read stage rounds up, tests TC-CGB-055, TC-CGB-056, TC-GA-210 at JS level in `tests/js/graph-edit-proposed-marked.test.mjs`), `f329cf64` (REQ-WFM-060 Approved).
- The implementer's own runs were green for all of these (feedback, not verification).

## What the first Verify found and where each stands
| # | Finding | Now |
|---|---|---|
| V-1 | TC-CGB-024 equality fails (`"tools": []` of the Python client) | decided (c): not required; replaced by the quality of the shipped path (TC-CGB-054). **Open: the new sample** (below) |
| V-2 | no run record | fixed (`core_build`); re-check it yourself: route and command leave a record naming workflow `context.build`, REQ-CGB-037's event is in the run's events, a refusal before the run leaves none |
| V-3 | TC-WFM-060 red | fixed by A-307 + code; check the protected test is green |
| V-4, V-8 | proposed part in the DOM at rest; marked connections not clearable | fixed in `editor.js`; TC-GA-066 unchanged and green; TC-GA-210 at JS level only (the Firefox form is not written) |
| V-5 | `c10f6e35` labelled refactor | owner wanted a relabel; history is pushed, so it stays as a noted deviation (not rewritten): say so in the report |
| V-6 | the record names the pin, not the profile's model | accepted, Deploy preflight check (D-946) |
| V-7 | read stage rounds down; ending without case | A-308: rounds up, TC-CGB-055, TC-CGB-056 (green at once) |
| V-9 to V-11 | outside BUILDER; gitleaks missing; slice 1 not held | accepted (D-946) |

## To do (verify-phase)
1. Protected material identical to the baseline except by installed amendments (A-294, A-296 to A-304, A-306 to A-308): `git diff plan-baseline-builder -- tests/acceptance tests/helpers tests/smoke eval benchmarks` against the amendment copies.
2. Re-run everything in a clean way. Acceptance **per module**: `for f in tests/acceptance/test_*.py tests/acceptance/contract/test_*.py; do /home/maldun/prog/Python/venvs/mia312/bin/python $f; done` (104 files, about 15 min; `discover -s tests/acceptance` clashes on module names). `node --test "tests/js/*.test.mjs" tests/acceptance/*.test.mjs tests/acceptance/contract/*.test.mjs`. Unit suite in the foreground (not `nohup &`: the shutdown tests send SIGINT; or re-run `tests/test_shutdown.py` and `tests/test_shutdown_database.py` afterwards). Known: `test_decide_guard.py`, `test_judge_calibration.py` do not start as scripts (V-9).
3. The two protected tests that were red (TC-WFM-060, TC-GA-066) green now; the implementer did not run all protected tests before the changes, so confirm.
4. Verification matrix of all REQ-CGB-, REQ-GA-200 to 209 against tests and markers (script from `requirements.md`, `test-spec.md`, markers; `trace_check.py` shows hundreds of known-kind errors on a goal branch: not a signal).
5. Code against the architecture and the spec in both directions; close looks: `core_build` and its context variable (model and graph items), `common_operations._late` event, `web_app.py` wiring and the merge resolution, the second skill file, `editor.js` `renderProposed`. Untrusted text: the document is data; the model step has no tools (RT-020 to 024 run in `test_builder_red_team.py`).
6. TC-CGB-051 (network check) again on the real stack after the changes: `MIA_BUILDER_NETCHECK=1 MIA_IMAGE=localhost/mia:g-v4-builder PODMAN=<wrapper> python tests/acceptance/test_builder_host_only.py`; the wrapper adds `--add-host ollama:host-gateway` to `podman run` (D-944; write it again, 4 lines); rebuild first: `podman build --pull=never -f deploy/Containerfile -t localhost/mia:g-v4-builder .`.
7. **TC-CGB-054 and the real model.** A real model run is started only after `ListAgents` and a message to a running session ("real run for about 20 minutes or longer, please hold model tests"). The plan: draw the new sample (at least 120 per kind, MP-light, seed fixed before any mark) from a logged run of the shipped path; the owner marks it alone; `score_marks.py` scores it (at most 4 invented, at least 91 right). That is the owner's evidence, not your test: prepare the run and the marking sheet, tell the owner, and record the state as "open" in the report if the marks are not there. Do not carry the n6 marks over by equality (V-1).
8. TC-CGB-024 as a regression log (about 6.5 min per case): optional, not gating; run `MIA_BUILDER_EQUIV_SELECT=req:REQ-CGB-028,pin:MP-light` only if the owner asks. Note its own asserts still demand equality under `MIA_BUILDER_EQUIV=1` (open point 1 of A-306: a later amendment relaxes or retires the file); never read its red as a verdict.
9. Static checks as far as the tools exist (`tool_env.sh` refuses without gitleaks, V-10: say so). VRAM and tokens per run were not measured in round one: measure if the model is up.
10. Update `specs/mia/goals/G-V4.BUILDER/verification-report.md` (findings with ids continuing at V-12; each a failing test first, never fixed by you); sign-off boxes stay empty for the owner (box 1 is ticked from round one).

## Known gaps, not yours
- REQ-CGB-037 names the event's fields, not its kind `context_read`: a one-line amendment waits for an A-block from the owner (BUILDER's A-block is used up).
- Feedback slices 1 and 2 (`specs/mia/deployment/feedback/builder-slices-protocol.md`) and SMOKE-BUILDER-001 come after the merge into `goal/v4`, on the living MVP, with the owner (D-944).
- Commit (phase 5) is after the owner's verdict.

## Rules and traps
- Protected files (`tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `eval/suites/`, `eval/baselines/`, `benchmarks/`, `test-requirements.md`) change only by an amendment the owner installs. Name paths in every `git add`. New IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.BUILDER --what "..."`.
- Never `pkill -f` with a pattern in your own command line. The untracked `eval/runs/builder_equiv__20261201T191608Z.jsonl` is round one's re-run log: keep it out of commits unless the owner says.

## Start prompt
```
Verify G-V4.BUILDER, round two (Phase 4), as a fresh reviewer. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-02-g-v4-builder-verify-round2.md,
then the report specs/mia/goals/G-V4.BUILDER/verification-report.md. Work in
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder. Load dev-workflow, verify-phase and agent-app-verify. Do not fix
anything; findings go in the report. Real model runs only after ListAgents and a message to running sessions. Do not push;
the verdict boxes are the owner's.
```
