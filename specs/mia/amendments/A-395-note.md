# A-395 (G-V4.KOKORO, Verify F-4, F-6, F-7, F-9): the amendment batch after the merge

Proposed by the agent 2026-12-26. Status: proposed (the owner installs it).

**Route:** D-1064. F-2 (the planted-defect lists) needs no protected file and is not in this patch.

| Finding | File | Change |
|---|---|---|
| F-4 | `specs/mia/deferred.md` | new record TD-161: MIA's `apply_rules` and `converse` stay in the core's process-wide table |
| F-6 | `tools/contract_postgres.sh` | the step runs the IF-411 suite after the IF-102 suite; a failure or a skip of either ends it |
| F-7 | `goals/G-V4.KOKORO/high-level-spec.md` | HR-012 and HR-017 name the exceptions of A-368 and A-370, as OC-3 and REQ-KOK-046 already do. **This relaxes their text** to match |
| F-9 | `tests/acceptance/kokoro/test_kokoro_defaults.py` | TC-KOK-008 also fails when a listed literal stands twice in one file |

**Tried in a scratch clone.** TC-KOK-008 passes (6 tests) and fails on a planted second `"MIA"` in `constants.py`. `contract_postgres.sh` on a throwaway postgres:16: IF-102 12 tests and IF-411 3 tests OK. `trace_check.py` 620, `goal_check.py` 544 and `decomp_check.py` 649 errors, the same lines as without the patch; `check_sysml_model.py` OK.

**New warnings.** `trace_check.py` adds TD-161 warnings (no date in the trigger, not listed in the node verification reports), as for other open deferrals.

**For you to tick.** TD-161 has `Sign-off: [ ]`.
