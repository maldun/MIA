# Handover: G-V4.BUILDER, T-02 done, T-03 next (2026-12-01)

Replaces `handover-2026-11-29-g-v4-builder-implement.md` (kept as history; its "Design in five lines", the plan package list and the rules still hold). Read `CLAUDE.md` (it has a new section "Model use (cost)"), this file and `specs/mia/goals/G-V4.BUILDER/plan.md`.

## Where
- Line of work `goal/v4.builder`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder`. Last commits: `a6376982` plan: A-297 installed, `03960770` A-297 drafted, `7203e68a` T-02. Working tree clean. Nothing pushed (the owner pushes).
- Model: this phase runs on **Sonnet** (`CLAUDE.md`, "Model use"); Opus only for Explore. Subagents `mia-implementer`, `mia-drafter` (Sonnet) and `mia-scout` (Haiku) exist in `.claude/agents/` on master; this worktree gets them after a merge of master.
- Skills to load: `dev-workflow`, `implement-phase`, `agent-app`, `agent-app-implement`.

## Done
- **T-01** (D-882): items and relations reproduce 13 of 13; definitions and facts not (sample A does not carry over).
- **T-02** (`7203e68a`): `context_builder.py` has `read_document`, `chunk`, `ask_items`, `ask_definitions`, `check`, `checked` (option 1 ported unchanged; IF-107 reason codes; a reply that does not fit the schema refuses its chunk as `bad_reply`). Green: TC-CGB-005 to 011, 013 to 016, 052 (with its A-297 edge case); own unit tests `tests/test_context_builder.py`. TC-CGB-012 stays red until `build` exists (T-03).
- **A-297** installed: TC-CGB-052 edge case (a quote from another chunk). `tools/plant_defects.py specs/mia/goals/G-V4.BUILDER/defects/t02-checks.json --python <venv python>` now catches all five planted defects of T-02 (the chunk one by TC-CGB-012 and the A-297 test).
- Log: `specs/mia/goals/G-V4.BUILDER/implementation-log.md` (T-02 row says "this commit"; put `7203e68a` there with the next log update).

## First thing: the open decision D-884 (definitions and facts)
Cache experiment run 2026-12-01 (scratchpad `cache_exp.py`, 3 rounds, one chunk of `arxiv_2005.11401`, definitions step, MP-light):
- the first request after a model load gives a different output than every later one; each state is repeatable (cold `e5f4…` 3 of 3, warm `e637…` 6 of 6, after the same or an unrelated request alike);
- the difference is only the restated wording of 4 of 12 proposals; quotes and terms are identical;
- A2's `arxiv_2005.11401` was the first document of its run (cold), T-01's was warm; the second flip (`arxiv_2312.10997_intro`) is unexplained (maybe a model reload mid-run).
- Memory note: `ollama-cold-vs-warm-output.md`.

My recommendation to the owner (not yet answered; put it as a questionnaire): **both** (1) a fixed warm-up request before the first chunk of a run, proved by running the definitions part of T-01 twice with it, once right after a model unload (about 2 x 25 min, sessions told first); it adds a model call no requirement names, so it probably needs a small amendment (REQ-CGB-010/012 and the call-counting tests): look in T-03 where `build` is written; (2) carry marks per proposal by (kind, term, quote) instead of per document (amendment to REQ-CGB-028/029, eval-spec, tests). Options (b) mark A2 anyway and (c) take definitions and facts out of the goal remain. Until decided, definitions and facts stay unmeasured (D-882) and the definitions step does not run.

## Next: T-03 (`plan.md`)
The record of a run: `build` (merge after the checks, limits with the time gate, flag with the sentence around each phrase, measured pairs, unmeasured kinds) and `saved_version`; the shared phrase list of `web_tools.py` gains the builder's phrases (D-874). Tests: TC-CGB-017 to 023, 025, 026, 044 to 048, TC-CGB-012 and 003 (record fields); TC-IF-107 real side. Interface: `tests/acceptance/builder_common.py`. Set `context_builder.MEASURED` to (MP-light, items and relations) only (A-296 is installed) and `DEFAULTS` to 300 proposals and 600 s. `checked(...)` already takes `kinds=` so the definitions step can be skipped when unmeasured (REQ-CGB-032). Candidates for `mia-implementer`: the pieces of T-03 with exact tests, briefed fully; the main session decides the open design points and commits.
- The reds left after T-02 belong to later tasks: checks, limits, red team, workflow (T-03, T-04), reading (T-05), route (T-06), command (T-07).
- T-05, T-06, T-08 need CONTEXT merged into `goal/v4` and `goal/v4` merged into this line: **ask the owner before that merge**; then write A-294.

## Rules (still valid)
- Protected files change only by an amendment the owner installs (`bash tools/apply_amendment_aNNN.sh --do`); check drafts in a scratch copy first, `test_doc_check.py --tests-dir <folder>`. Free numbers: decisions D-885 to D-889, amendments A-294 (reserved) and A-298, A-299.
- Model runs: `ListAgents`, tell running sessions, then run. Ollama had no other sessions on 2026-12-01.
- Name paths in every `git add`; no `git add -A`. Commit messages end with the attribution line from the system reminder.

## Start prompt
```
Continue Phase 3 (Implement) of G-V4.BUILDER on Sonnet. Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-builder/specs/mia/handover-2026-12-01-g-v4-builder-t03-next.md,
then specs/mia/goals/G-V4.BUILDER/plan.md. Work only in .claude/worktrees/goal-v4-builder. Load dev-workflow, implement-phase,
agent-app and agent-app-implement. First put the open decision of D-884 to the owner as a questionnaire (results of the cache
experiment are in the handover), then do T-03, test first. Ask before merging goal/v4. Tell running sessions before model runs. Do not push.
```
