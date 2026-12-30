# A-269: IF-104 v5 for CODE, and no_sandbox in IF-203 v6 (G-V4.GRAPHAPI.CODE, 2026-12-30)

Status: **Proposed** (written by the agent; nothing installed). Patch: `amendments/A-269.patch`. Basis: D-744, the owner's answers to the findings F-1 and F-2 of `../implementation-log.md`.

| Part | Change |
|---|---|
| IF-104 | what A-260 called v4 is v5: `trust_step` is route 16, `untrust_step` route 17, golden 18 to 20 are 21 to 23. Paths, bodies, answers, errors and the check IDs TC-IF-104-039 to 041 stay. The v4 mock and suite files are renamed to v5. v4 is CTXQUALITY's create route (A-400) |
| IF-203 v6 | `run_check(graph, sandbox_available=True)`; reasons in the order `malformed_code_step`, `no_sandbox`, `tool_untrusted`, `step_untrusted` (the order of `plan.md`); mock and suite follow; new check TC-IF-203-025, real side red until T-03 |
| Plan package | `plan.md`, `test-spec.md`, `test-requirements.md` (TR-CODE-001 also applies to TC-IF-203-025) name the new numbers |
| Joint table of G-V4 | row A-269 with empty boxes: the owner ticks for VIEW, EDIT, CONTEXT, REPLAY, EDITPLUS and CTXQUALITY |

At the merge of CODE and CTXQUALITY into `goal/v4`, `contracts/IF-104-graph-api.md` and `goals/G-V4/goal.md` still conflict and are merged by hand: both sections stay, v5 above v4.
