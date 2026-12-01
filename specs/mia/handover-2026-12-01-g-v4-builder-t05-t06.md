# Handover: G-V4.BUILDER, T-05 half done, T-06 done (2026-12-01, evening)

Replaces `handover-2026-12-01-g-v4-builder-t03-next.md` (kept as history; its rules still hold). Read `CLAUDE.md` and `specs/mia/goals/G-V4.BUILDER/plan.md`.

## Where
- Line of work `goal/v4.builder`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`. Nothing pushed (the owner pushes). Model: Sonnet.
- Commits since the old handover: T-03 `67a818d0`, A-298/A-299 installed, T-04 `db22117c`, T-07 `1663841c`, A-300 installed `cc5d4550`, merge of `goal/v4` `b46e1d80`, **A-294 installed `a1413c8e`** (owner ran `--do`; the eight editor tests TC-GA-200 to 207 are red until T-08), **T-05 function `2f524b6f`**, **T-06 `38c526d4`**.
- Done: T-01 to T-04, T-06, T-07; T-05 only the pure function. Full suite after T-06: 2763 tests OK (4 skipped, 2 expected failures). No run or agent is active.

## T-05: half done
- `context_builder.read_context(store, descriptor, question)` is built (REQ-CGB-033 to 038); TC-CGB-027 to 030 and all other builder tests green.
- **Open, needs the owner's decision (new interface, CLAUDE.md "stop and report"):** the library node `code.read_context` and TC-CGB-050 (a workflow whose model step names `{{context}}`). Fixed by nothing yet: the node's inputs and outputs, how it reaches the store, how `{{context}}` is filled. Proposal: inputs `{descriptor, question}`, output `{items, event}`; store through `graph_model.read_graph` / `graph_versions` behind a small adapter with `read` and `versions`; `{{context}}` = one line per item, in the order given. If accepted: write the node file `library/nodes/code.read_context/1.json`, register it in `context_builder.FUNCTIONS`, then write TC-CGB-050 as an amendment (A-301) for the owner to install.

## T-06: the build route, committed (see `git log`)
- `graph_api_v2.create_builder_blueprint` (`POST /api/builder/runs`, `GET /api/builder/runs/<run>`), registered by `create_app(..., build=)`. `test_builder_route.py` 6 of 6 and the neighbouring API suites green. Full suite green (2763 tests, 12 min).
- Decisions no requirement covers (log them under "Unspecified behavior"): own guard, owner only, also on GET (REQ-API-095); refusal order document, graph, model; runs are daemon threads with state in memory (lost on restart); the route overwrites the record's sha256 with the uploaded bytes' hash; a failed build or refused save gives `failed`, no version; the save goes to `backend`, not through the `live` writer (graph copy not wired).
- **Gap, needs the owner's decision (task or new interface):** without `build=` a run fails `no_builder`. The real app is not wired: `web_app.py` (about lines 793 and 795) needs `graph_api_v2.create_builder_blueprint(<write store>, accounts.owner_check(cfg, _votes_store), lambda: allowed_origins, build)` with `build = lambda name, data, items, model: context_builder.build(name, data, pipeline_model.chat, model, items)` (or the stored workflow, REQ-CGB-001). TC-IF-106 real side and the command (T-07) need it live. Outside the task's files, so it was not done.

## Next
1. Owner decisions: (a) the `code.read_context` node design (T-05), (b) where the `web_app.py` wiring of the build route belongs (T-06 gap, T-07 needs it live); then do them. The owner wanted these talked through with a stronger model. 3. T-08 (editor, `tests/acceptance/builder_edit_page.test.mjs`, run `node --test`). 4. T-09 (end to end, smoke; written first as an amendment). 5. Update `implementation-log.md` (T-03 to T-07 rows still say "this commit" or are missing) and `plan.md` status.

## Rules
- Protected files change only by an amendment the owner installs. Free numbers: A-301 on, decisions from D-889.
- Name paths in every `git add`; no `git add -A`. Real model runs: `ListAgents` first. Do not push.

## Start prompt
```
Continue Phase 3 (Implement) of G-V4.BUILDER on Sonnet. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-t05-t06.md,
then specs/mia/goals/G-V4.BUILDER/plan.md. Work only in .claude/worktrees/goal-v4-builder. Load dev-workflow,
implement-phase, agent-app and agent-app-implement. First put the two open decisions (read_context node design, web_app wiring
of the build route) to the owner. Do not push.
```
