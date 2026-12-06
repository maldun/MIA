# Brief for `mia-implementer` (Sonnet): G-V4.BUILDER, Implement round 2 (the code of A-306 to A-308)

You do not see the chat. Everything you need is here. Leave all changes uncommitted; report; the main session reviews and commits. Do not push. You do not verify (a fresh Sonnet session does that afterwards).

## Where
- Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`, branch `goal/v4.builder`, head `813a0e5b` or later. Never create a venv. Python `/home/maldun/prog/Python/venvs/mia312/bin/python`; JavaScript `node --test "tests/js/*.test.mjs"`.
- Read first: `CLAUDE.md`; the "Implement afterwards" items of `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/amendments/A-307-note.md` and `A-308-note.md`; the requirements REQ-CGB-007, REQ-CGB-036, REQ-GA-207, REQ-WFM-060 (now approved) in `specs/mia/goals/G-V4.BUILDER/requirements.md` and `specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`; the checks TC-CGB-055, TC-CGB-056, TC-GA-210 in `specs/mia/goals/G-V4.BUILDER/test-spec.md`; decisions D-945, D-946, D-947 in `specs/mia/review-log.md`.
- Already done, do not redo: V-2 (build runs through Core), V-4 and V-8 (`graph_app/editor.js`, `tests/js/graph-edit-proposed-part.test.mjs`), commit `0a7969b6`.

## Rules
- Test first, red before green, for each item. New tests live in unprotected places (`tests/test_*.py`, `tests/js/*.test.mjs`); mark them with the requirement and TC ID the way the surrounding tests do (`tests/helpers/markers.py`, `@mark.req("REQ-...")`; read, never edit).
- Never edit `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `eval/suites/`, `eval/baselines/`, `benchmarks/`. A protected test that seems wrong: stop and report.
- No new dependency, part, interface or model; no new IDs expected (if needed: `python3 -I /home/maldun/prog/Python/MIA/id_registry.py reserve <KIND> --owner G-V4.BUILDER --what "..."`; BUILDER's A-block is used up, so no A).
- Three serious attempts on one failing test: stop and report. No real model runs (Ollama is shared); scripted replies only. Keep output small.

## Item 1: REQ-WFM-060 / TC-WFM-060 (A-307): the record rule is general
The installed protected test `tests/acceptance/test_skill_conversion.py` (class `RecordOfTheCheck`, function `record_problems`) is red: today `conversion_records` in `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/skill_converter.py` (line ~264) gives every skill not in `SUITE_OF` the `UI_REASON`. Change the code, not the test:
- a skill not in `SUITE_OF` gets its reason from a table of reasons in `skill_converter.py`: the nine skills of the user interface keep `UI_REASON` (form `old`); `context_build` and `context_build_full` get form `converted` with the reason "new in G-V4.BUILDER, no earlier form to be equivalent to"; a skill in neither table gets `{"form": "old"}` with no reason (so the planted-skill test fails on it, as the protected test demands).
- Find the nine by looking at which skills had `UI_REASON` before this change (`skills/*.md` minus the six in `SUITE_OF`, minus the two context skills). Run the protected test as a script to see red then green: it must pass fully; do not weaken it.
- Unprotected tests in `tests/` that rely on the old behaviour (grep `conversion_records`, `UI_REASON`) are updated first.

## Item 2: REQ-CGB-036 / TC-CGB-055: round up
`context_builder.py`, `read_context` around line 592: `cost = len(_item_text(data)) // 4` becomes characters / 4 rounded up (an item of 1 to 3 characters costs 1; an empty text costs 0 or 1? an empty item cannot exist; keep `max(1, ...)` only if the requirement says so: it says rounded up, so use `-(-len // 4)` and say in the report what an empty text gives). Test first: budget 2, items whose text is 3, 4 and 5 characters: the first two are given (1 + 1 = 2), the third (2 tokens) is not; the event reads 2 items, 2 tokens (the TC-CGB-055 row of the test spec). The numbers of TC-CGB-029 (20, 30, 25 tokens) must not change: run the read-stage tests.

## Item 3: REQ-CGB-007 / TC-CGB-056: file endings without case
Unit test of the format check: `NOTES.MD`, `notes.TXT`, `a.Pdf` accepted; `notes.DOCX` refused as `unknown_format` with "accepted: .txt, .md, .pdf" and no run record. The code probably already does it (`.lower()`), so the test is green at once: say so in the test's docstring and the report; the route and the command use the same check (show it by calling `read_document` and, if cheap, the route).

## Item 4: REQ-GA-207 / TC-GA-210: the proposed part for marked connections
A test named TC-GA-210 in `tests/js/` (new file `tests/js/graph-edit-proposed.test.mjs`, in the style of `tests/js/graph-edit-proposed-part.test.mjs`): no item marked and one connection marked proposed; then one item and one connection marked; then none. The `proposed` part and the "confirm all proposed" control show while anything is marked and not when nothing is; the part exists only then. V-4/V-8's code (`graph_app/editor.js`) already does this: if the test is green at once, say so. If the test spec's row asks for a Firefox check (TC-GA-210 is "browser"), write the JS-level test and say in the report that the browser form is not written; do NOT edit `tests/acceptance/`.

## Commands before you report
- The new and changed tests; `node --test "tests/js/*.test.mjs"`; `tests/test_context_builder.py`, `tests/test_builder_run_record.py`, `tests/test_web_app_wiring.py`, `tests/test_build_context.py`; the acceptance modules as scripts, one by one: `tests/acceptance/test_skill_conversion.py`, `test_builder_steps.py`, `test_builder_reading.py`, `test_builder_read_stage.py`, `test_builder_route.py`, `test_builder_checks.py`, `test_builder_limits.py`, `test_builder_end_to_end.py`, `test_graph_edit_browser.py`, `contract/test_if_106_builder_routes.py`, `contract/test_if_107_builder_result.py`; also every unit module that mentions `conversion_records` or `read_context` (grep). Do not start suites with `nohup ... &` and do not use `discover -s tests/acceptance`.

## Not yours
A-306 has no code (the new sample for TC-CGB-054 is a real-model run for the main session and the owner). The one-line REQ-CGB-037 amendment (`context_read`) waits for a new A-block. V-6, V-9 to V-11 are deviations decided by the owner (D-946).

## Report (small)
Per item: the red test first (name and file), files changed (absolute paths), results with counts, anything green at once, what you stopped on, and any file outside the task you touched. Add one short block to `specs/mia/goals/G-V4.BUILDER/implementation-log.md` (round 2: what and which tests).
