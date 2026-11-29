# Handover: G-V4.GRAPHAPI.RUN ready for Verify (2026-11-28)

Replaces `handover-2026-11-28-g-v4-run-verify-next.md` (kept as history). For a **fresh, independent** Verify session: it starts from the plan package and the branch, not from the implementation chat.

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run`, branch `goal/v4.graphapi.run`. Ways of working: decisions as a questionnaire (recommended option first, grep `specs/mia/review-log.md` for earlier decisions first); full absolute paths; the owner signs, ticks and pushes (`git push -4`); the agent never sets Approved.

## Done since the last handover
| Step | Result | Record |
|---|---|---|
| A-189, VIEW's agreement | every consumer of A-189 agrees (EDIT D-604, CONTEXT D-637, VIEW D-487); REQ-GTB-043 and REQ-GTB-060 Approved | `specs/mia/review-log.md` |
| "Unspecified behavior" rows | (1) variant run: specified as it is, REQ-RUN-048 with TC-RUN-050 by A-191; (2) silent fallback to the old runner: TD-96; (3) a stored graph without its result step: TD-97; both deferred to G-V4.GRAPHAPI.SWITCH | D-488, `specs/mia/amendments/A-191-note.md` |
| Open questions of the log | `--select req:<ID>` dropped from `plan.md` (no case has a `req:` tag; the criterion line's `select=` rules); old baselines without `split:dev`: Verify decides REQ-WFM-110 to 114 by their threshold rules and repeats the per-case count as evidence, new baselines at Commit; `tests/plain_modules.py` stays (TD-98) | D-489 |
| A-191 install | run by the owner with `tools/apply_amendment_a191.sh --do`; `tests/acceptance/test_stored_graph_run.py` 8 tests OK (2026-11-28) | see "Waiting for the owner" |
| F-8 | closed: the owner built the image once with network (tag `localhost/mia:f8-cache`), then `tests/test_delivery_on_stack.py` green on the 3.12 venv with Ollama up | implementation log, F-8 row |

## Waiting for the owner (before Verify starts)
- [ ] Commit the A-191 install (uncommitted in the worktree: `specs/mia/deferred.md`, the goal's `requirements.md`, `test-spec.md`, `test-requirements.md`, `tests/acceptance/test_stored_graph_run.py`):
  `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run && git add specs/mia/deferred.md specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md specs/mia/goals/G-V4.GRAPHAPI.RUN/test-spec.md specs/mia/goals/G-V4.GRAPHAPI.RUN/test-requirements.md tests/acceptance/test_stored_graph_run.py && git commit -m "plan: A-191 installed"`
- [ ] Approve REQ-RUN-048 (Status line, now Draft) and tick the sign-offs of TD-96, TD-97, TD-98 in `specs/mia/deferred.md`.
- [ ] Push: `cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run && git push -4`
- [ ] Optional after Verify: `podman rmi localhost/mia:f8-cache` (keep it while Verify may re-run the stack test).

## Verify: inputs and points to know
Load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`.
- Plan package: `specs/mia/goals/G-V4.GRAPHAPI.RUN/` (`goal.md`, `high-level-spec.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, `plan.md`, `implementation-log.md`); amendments A-188 to A-191 (`specs/mia/amendments/`).
- Code: tasks T-01 to T-05, commits `2379dc0a`, `4f8a9c56`, `551c414b`, `66a49249` + `fcf37362`, `259a64b8`; `goal/v4` merged in at `56c4894f` (TRANSFER).
- Dev eval runs (feedback, not verification): `eval/runs/*__stored__*.jsonl`, R-01 to R-06 in the implementation log; all five criteria PASS on dev.
- Eval criteria REQ-WFM-110 to 114 are decided in Verify on MP-light (`gemma4:12b-it-qat`, digest in `eval-spec.md`), 3 repeats, by the criterion lines and the command in `plan.md` (no `--select`, D-489); the holdout stays relaxed by TD-88. A failing criterion is re-run once with fresh seeds, never more.
- Model runs: Ollama is stopped; start it only on the owner's word. Before any run, `ListAgents` and a message to every running session (the Ollama server is shared). Expected time of the five suites: about 36 min, research_compound about 6 min.
- Known reds outside RUN: acceptance scripts `decide_guard` and `judge_calibration` (known before RUN).
- Deferred, not findings: TD-96, TD-97 (SWITCH), TD-98; TD-88 (holdout).
- IF-301 v6 (A-225, CONTEXT) is drafted on RUN's v5 and is applied after RUN's merge; it is not part of this Verify.

## Next free numbers (RUN)
Decisions D-490; amendments A-192; deferrals TD-99 (CONTEXT was told); checks TC-IF-301-40, TC-GTB-054, TC-WFM-188, TC-RUN-051; test requirements TR-RUN-013; findings F-9.

## Start prompt for the new session
> Verify G-V4.GRAPHAPI.RUN. Work in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-run` (branch `goal/v4.graphapi.run`). Read `CLAUDE.md` and `specs/mia/handover-2026-11-28-g-v4-run-verify-ready.md`; load `dev-workflow`, `verify-phase`, `agent-app`, `agent-app-verify`. You are an independent reviewer: start from the plan package and the branch, not from the implementation chat. Ask the owner before starting Ollama; message every running session before a model run. Do not push; hand the owner `git push -4`.
