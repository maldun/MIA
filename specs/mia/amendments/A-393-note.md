# A-393 (G-V4.KOKORO, Verify F-12): the checks count the core's skills and nodes beside MIA's

Proposed by the agent 2026-12-26. Status: proposed (the owner installs).

**Why.** T-24 moved six skills and forty nodes into the core. MIA runs them, but five checks and tools still list only MIA's `skills/` and `library/nodes`, so a later fault in a core file would pass unseen (parent Verify F-12, route accepted: D-1063).

**Change.**
| Where | What |
|---|---|
| TC-WFM-060 (`tests/acceptance/test_skill_conversion.py`) | the record check covers the skill files of both folders |
| REQ-WFM-060, its acceptance criterion, TC-WFM-060 in the test spec, `architecture.sysml` | "the skills folder" becomes "the skills folder and the core's skills folder" |
| TC-WFM-056 (`tests/acceptance/test_toolbox.py`), TR-TOOLBOX-004 | the checkout check seeds MIA's and the core's nodes (`with_core=True`) |
| TC-RUN-001, TC-RUN-013 (`tests/test_runner_*.py`) | the skills of both folders |
| `tools/make_core_fixtures.py` | converts the skills of both folders; MIA's file replaces the core's of the same name |

No program file of MIA or of the core changes. Each change widens what is checked; nothing is loosened.

**Tried in a scratch clone.** The four test files pass (13, 17, 8 and 9 tests). With one fault planted in a temporary copy of the core's folders, each changed test fails. `check_sysml_model.py` and `check_sysml.sh` are clean; `trace_check.py` has as many errors as before (620). The fixture tool writes the same 18 graphs as before T-24.

**Not covered.** `make_core_fixtures.py --check` reports six differing fixtures. It reported the same six before T-24 (`737f0c51`), so the fixtures are older than the current skills; A-393 does not change them.
