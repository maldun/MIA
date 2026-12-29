# Brief: G-V4.BUILDER T-10 (Implement), 2026-12-05

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`, branch `goal/v4.builder`, start at `40126243`. Venv python `/home/maldun/prog/Python/venvs/mia312/bin/python`. Do not commit (the main session reviews and commits), do not push, never touch `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `eval/`, `benchmarks/`. New IDs only via `python3 -I /home/maldun/prog/Python/MIA/id_registry.py`. No real model runs (fake clients only).

## Task T-10 (the fixes after Verify round two; test first)
Requirements (all in `specs/mia/goals/G-V4.BUILDER/requirements.md`, tests in `test-spec.md`): REQ-CGB-048, 049 (quote check; Draft), REQ-CGB-050 (a dropped connection fails the run; Draft), REQ-GA-210, 211 (editor shows changed passages, on items and connections; Draft), REQ-CGB-037 (event kind `context_read`, approved). Contracts: `contracts/IF-107-builder-result.md` v1 (`passage_match`), `contracts/IF-106-builder-routes.md` v1 (the mark holds it). Decisions: D-949 (shared fix of `pipeline_model._unreachable`, no retry), D-950, D-948.

### Parts
1. **A-313 / REQ-CGB-050, TC-CGB-059, 060:** `pipeline_model._unreachable` also names `RemoteProtocolError` and `ReadError` (shared fix; no builder-only change, no retry). A builder run through `Core` whose request ends in any of the connection errors ends failed with the sentence of REQ-RUN-003 and saves no version; a bad reply (not a connection error) still gives `bad_reply`. Check the chat and skills still pass their tests.
2. **A-312 / REQ-CGB-048, 049, TC-CGB-057, 058, IF-107 v1:** in `context_builder.py` next to `check`: a function giving the match of a passage (`verbatim` when equal after squashing white space; else `changed` with `changes` = pairs `{"document","passage"}` from a character diff, as `sample-054/classify.py` `show` does; a passage with a word left out stays refused `quote_not_in_document`). Each proposal gets `passage_match`, parallel to `passages`, kept through the merge of chunks. One `quote_check` event per run through `common_operations` (as `context_read` is). Do not import from `sample-054/`.
3. **A-314 / the saved mark:** `saved_version.mark(p)` adds `passage_match` (deep copy); the IF-106 contract real side goes green.
4. **A-314, A-315 / REQ-GA-210, 211, TC-GA-211, 212:** `graph_app/edit-model.js` `sourceOf` returns `passageMatch` (`[]` when absent); `graph_app/viewer.js` `sourceParts` adds after each `[data-source-passage]` whose entry is `changed` a `<p data-passage-changed class="field">` with `changed: I → i, . → (nothing)` (hooks in `page-interface-note.md`, section 3); `selectConnection` inserts `sourceParts(edge)` before the stored text, as `selectStep` does.

### Tests to write first (unprotected, outside `tests/acceptance/`)
- TC-CGB-057 and 058, 059 and 060 as Python tests (e.g. `tests/test_builder_quote_check.py`, `tests/test_builder_connection_error.py`; fake clients/scripted replies), each marked with its TC id as the neighbours are.
- TC-GA-211, 212 as JS tests next to `tests/js/graph-edit-proposed-marked.test.mjs`, using the helper `builderGraph` from `tests/helpers/builder_editor_page.mjs` (read-only; build the marked edge/items inside the test).
Show each red before the code.

### Green when
`tests/acceptance/test_builder_workflow.py`, `test_builder_checks.py`, `test_builder_red_team.py` (red now: the real side lacks `passage_match`), `tests/acceptance/contract/test_if_106_builder_routes.py`, `test_if_107_builder_result.py` (real side, no skips left that the code can satisfy), your four new tests, `node --test "tests/js/*.test.mjs" tests/acceptance/builder_edit_page.test.mjs tests/acceptance/builder_edit_connections.test.mjs`, and the unit suite (`-m unittest discover -s tests`, foreground) show no new failure against `git stash`-free comparison (known: V-9 files do not start; V-13 MIGRATION tests are red on `goal/v4`, not yours).

### Stop and report when
a protected test seems wrong; `changes` as pairs vs a count turns out to clash with a test; a new dependency, part or interface is needed; the same test fails after 3 serious attempts.

### Report
Files changed, tests added (red first, then green), what is still red and why, in a few lines. Add a short T-10 entry to `implementation-log.md`. Bump the version of a skill/pipeline only if its prompt, schema, tools, budget or graph changed (the quote check and event are code nodes: say whether the stored workflow's graph changed).
