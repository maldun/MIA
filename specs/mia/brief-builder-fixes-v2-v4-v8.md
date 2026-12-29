# Brief for `mia-implementer` (Sonnet): G-V4.BUILDER fixes from the Verify draft (V-2, V-4, V-8)

You do not see the chat. Everything you need is here. Leave all changes uncommitted; report; the main session reviews and commits. Do not push. Do not verify your own work as a Verify (a fresh session does that).

## Where
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`, branch `goal/v4.builder`. Do not touch other worktrees. Never create a venv.
- Python: `/home/maldun/prog/Python/venvs/mia312/bin/python`. JavaScript: `node --test "tests/js/*.test.mjs"`.
- Read first: `CLAUDE.md`, the findings in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/goals/G-V4.BUILDER/verification-report.md` (V-2, V-4, V-8), decision D-945 in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/review-log.md`, and `specs/mia/goals/G-V4.BUILDER/requirements.md`.

## Rules that apply
- Test first: every fix gets a failing test in `tests/` (unprotected: `tests/test_*.py`, `tests/js/*.test.mjs`) before the code. Show it red, then green.
- Never edit `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `eval/suites/`, `eval/baselines/`, `benchmarks/`. If a protected test seems wrong, stop and report. Amendments A-306 to A-308 are drafted by another agent under `specs/mia/amendments/`; do not touch them.
- No new dependency, part, interface or model. Stop and report if the fix needs one.
- New IDs only through `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.BUILDER --what "..."`. You should need none.
- Same test failing after 3 serious attempts: stop and report.
- Name paths in every `git add` (you do not commit). Keep output small.
- No real model runs (Ollama is shared). Use scripted replies as the existing tests do.

## Task 1: V-2 (REQ-CGB-003, OC-5, REQ-CGB-037) - a build leaves a run record
Finding: the build route (`graph_api_v2.py`, `run_build` in `create_builder_blueprint`, wired in `web_app.py` around line 798 as `lambda name, data, items, model: context_builder.build(...)`) and `tools/build_context.py` call `context_builder.build()` directly. The stored workflow `context.build@1` (`context_builder.py`, `WORKFLOW = "context.build"`, nodes from line ~473) runs only in tests. Decided (D-945 (2)): run the stored workflow through Core, so the run is logged and replayable.
- First a failing test: a build through the route (scripted model, real `Core` over a throw-away runs dir, as the existing builder tests wire it) writes a run record that names workflow `context.build`, and in a converted run `common_operations.run_events()` holds the REQ-CGB-037 event (the report says it stays `[]`; reproduce that). A refusal before any run starts (REQ-CGB-007, 008) still leaves no record, as IF-106 says.
- Then wire the seam in `web_app.py` (and `tools/build_context.py` if it has its own path) to run the workflow through `Core`; keep the route's contract (IF-106, IF-107 contract suites must stay green), state, limits, the 600 s limit.
- Known trap from the log: the stored workflow's graph id is `context.build@1` in the checks' store while the run record says `context.build`; keep both consistent, and say in the report what you chose.
- `core.py` and `common_operations.py` are shared parts: keep changes small.

## Task 2: V-4 and V-8 (editor, `graph_app/`)
- V-4: protected `tests/acceptance/test_graph_edit_browser.py` TC-GA-066 expects seven `[data-part]` in the side panel at rest; the builder added an eighth, `proposed`. Decided (D-945 (4)): fix in code, TC-GA-066 stays unchanged: create the `proposed` part only while it is needed (it must not be in the DOM at rest).
- V-8: a build whose relations join already confirmed items leaves marked connections that the page cannot clear, because `renderProposed` hides the panel and `#confirm-all-proposed` unless an item is marked. Decided (D-945 (5)): show the `proposed` part and the control while an item OR a connection is marked proposed. First a failing JS test in `tests/js/` for exactly that case (two confirmed items, a marked connection between them, the control is offered and clears the mark; the part is absent when nothing is marked).
- Check with Firefox only if the existing acceptance script already does (TC-GA-066 runs as a script); do not alter it.
- EDITPLUS also touches `graph_app/`: keep the diff small and local to the proposed part.

## Not in your task
V-1 (amendment A-306), V-3 (A-307), V-7 and the file-ending case (A-308, wait for the owner to install them), V-5, V-6, V-9 to V-11.

## Commands to run before you report
- The tests you wrote, then `tests/test_build_context.py`, the builder unit and integration tests under `tests/` (find them with `grep -l context_builder tests/test_*.py`), `node --test "tests/js/*.test.mjs"`.
- The acceptance modules that touch your area, one by one as scripts: `tests/acceptance/test_graph_edit_browser.py`, the IF-106 and IF-107 contract tests under `tests/acceptance/contract/`, `tests/acceptance/test_builder_end_to_end.py` (the end-to-end one needs scripted replies only, check its header). Do not start suites with `nohup ... &` (shutdown tests fail then).
- Do not run `discover -s tests/acceptance` (module-name clash).

## Report (small)
Per task: failing test names and where, files changed (full absolute paths), test results with counts, anything you stopped on, and any file outside the task you had to touch.
