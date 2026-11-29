# Handover: G-V4.CONTEXT T-04, the API's context entries (2026-11-29)

Follows `handover-2026-11-29-g-v4-context-t03.md`. Branch `goal/v4.context`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context`. Supervised; one task per session. Rewritten 2026-11-29 after EDIT's merge, the merge of `goal/v4` into this branch and D-655, D-656 (the earlier version is in git history).

## Done before T-04
- T-01 to T-03 (`a2da1aa5`, `95726791`, `c115bffc`): IF-301 v6 in the graph tables, the eight context rules, the graph model keeps the header (`CONTEXT_HEADER`, `_header(graph, kind)`; REQ-WFM-169 to 171).
- EDIT merged into `goal/v4` (`25bf33b6`); `goal/v4` merged into this branch (`4d48f26c`): `read_graph` keeps EDIT's `_member_tables`/`_pinned`/unknown-kind line and T-03's `_header`. Logged in `implementation-log.md` (`589cc78f`).
- **D-655:** since that merge 12 of EDIT's protected checks are red **as planned** (11 cases of `tests/acceptance/contract/test_if_104_v3_graph_api.py`, TC-API-075 in `tests/acceptance/test_edit_backend.py`): EDIT's fixture `ctx.one` has no context header and source notes and the eight rules refuse it; golden 13 ("before CONTEXT's merge": `not_editable`) gives way to golden 16. Fixed by amendment **A-230** (Plan step 4 part 2).
- **D-656:** TD-120's target is built in CONTEXT: route 8 (check) also reports the record check's refusal, so the page withholds Keep. Its checks are in A-230 (TC-API-070 / TC-GA-043, or a new check); **T-04 implements it**; TD-120 closes at CONTEXT's merge.

## Precondition (stop if not met)
Plan step 4 part 2 is done and **A-230 is installed by the owner** (commit "plan: CONTEXT red tests, page" or "A-230 installed"): TC-API-069, 070 (and TD-120's check) exist and are red; EDIT's 12 checks are green again where they do not need T-04's code (A-230's note lists which stay red until T-04). Handover of that step: `handover-2026-11-29-g-v4-context-red-tests-page.md`; it was started in the background on 2026-11-29.

## T-04 (plan.md; amended by D-656)
- **Implements** REQ-API-067 (the `context` entry of the `kinds` answer: `editable` true, `types_from` `"header"`, `node_fields` with the required text `source`, `connection_fields` with the required choice `relation` (`list` `"relations"`) and the required text `source`, `rules` those of REQ-GTB-035), REQ-API-068 (check and save of IF-104 v3 take `categories`, `relations`, `budget` when sent and keep the stored ones when not sent) and **TD-120's target** (D-656: route 8 reports the record check's refusal, `refused` with rule and part, as A-230's check states).
- **Where** (on this branch, after EDIT's merge):
  - `graph_profiles.py:40`: `_CONTEXT = {"editable": False, "reason": CONTEXT_LATER, …}` (REQ-API-072, D-602: "fixed until G-V4.CONTEXT replaces it"); `CONTEXT_LATER` at line 15. Replace the `context` entry only; the workflow profile stays.
  - `graph_api_v2.py`: `check` (line ~311) and `save` (line ~324) of the backend class, routes at ~470 and ~474. "Keep the stored ones when not sent" is the route's job: T-03's model stores exactly the keys it is given, so the route fills missing header keys from the newest stored version before `save_graph` / the check. TD-120: route 8 runs the model's record check (`GraphModel._first_refusal` or a public wrapper of it, through the same `graph_tables.check_record` with `category_schemas` of the graph's own header) after the rule report and reports its refusal in the answer shape A-230 fixes.
  - The IF-104 v3 interpretation of A-213 holds: a `change_header` entry plays back only for `description` or a header field of the stored kind, from its stored `before`; with several header fields, the first in the order `categories`, `relations`, `budget` is named.
- **Must not touch:** protected material; EDIT's record of changes and `change_header` (D-646 (1)); the workflow profile; the page (T-05).
- **Tests to turn green:** TC-API-069, 070 and TD-120's check (A-230); EDIT's checks that A-230's note says wait for T-04.
- **Done when:** those green; IF-104 v1 to v3 contract suites green (files, mock, postgres); `tests/acceptance/test_edit_backend.py` green; CORE, RULES, CONTEXT backend suites and the IF-301 suites still green; node suite; unit suite alone. Log T-04 in `implementation-log.md` (with TD-120: the check, and that its record closes at the merge).

## Open question for Phase 4 (from T-03, logged)
TC-WFM-191 turned green with T-02 (the rule `category` refuses first), so the model's own check is reached only directly in its unit test. With D-656 route 8 now calls that check itself: T-04's TD-120 check gives REQ-WFM-171 a path through the API as well; note it in the log.

## Notes
- Venv `/home/maldun/prog/Python/venvs/mia312/bin/python` for every test; don't run the acceptance loop and the unit suite at the same time (`mia.log`).
- Known reds, not CONTEXT's: `tests/acceptance/test_decide_guard.py`, `test_judge_calibration.py`.
- Other sessions: the MIGRATION worktree runs `tools/regress.sh`; on a PostgreSQL port or container clash re-run that test alone once. The shared Ollama is not needed for T-04.
- The living MVP (port 8686/8687) follows `goal/v4`, not this branch; it shows CONTEXT only after CONTEXT's merge.
- Numbers: next decision D-657 (CONTEXT stays below D-660); amendments after A-230: ask the owner; no TD block of CONTEXT's own (TD-120 is EDIT's and closes here).

## Start prompt
```
Implement G-V4.CONTEXT T-04 in /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context.
Read CLAUDE.md, specs/mia/handover-2026-11-29-g-v4-context-t04.md, specs/mia/goals/G-V4.CONTEXT/plan.md (T-04),
specs/mia/amendments/A-230-note.md and implementation-log.md; load dev-workflow and implement-phase.
Check first that A-230 is installed and TC-API-069, 070 and TD-120's check are red; stop if not.
Next free decision D-657. Do not push.
```
