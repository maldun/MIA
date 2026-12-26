# A-394 (G-V4.KOKORO, Verify F-17): one copy of the core's requirements, test cases and test requirements

Proposed by the agent 2026-12-26. Status: proposed (the owner installs).

**Why.** A-391 copied REQ-KOK-001 to 053 and their test cases into node N-7, and TR-KOKORO-001 to 016 into `specs/mia/test-requirements.md`. Nothing keeps the copies equal. F-17 was accepted only until the merge into `goal/v4` (D-1063), which is done (`caa959c8`).

**Which copy stays: the node's and the global file's.** The trace check reads those. Without the N-7 copy it reports 782 errors instead of 620.

**Change.**
| File | What |
|---|---|
| `goals/G-V4.KOKORO/requirements.md`, `test-spec.md`, `test-requirements.md` | become a few lines that say where the text now is; the old text stays in git |
| `nodes/N-7-kokoro-core/requirements.md` | takes over the `Terms` and `Groups` tables, which only the goal file held; points to the top-level and high-level spec |
| `nodes/N-7-kokoro-core/test-spec.md` | title and header corrected (001 to 053, full paths) |
| `specs/mia/test-requirements.md` | one sentence: this is now their one place |

No requirement, test case or test requirement changes its text, status or ID. No test or program file changes.

**Tried in a scratch clone.** `trace_check.py` 620, `goal_check.py` 558 and `decomp_check.py` 649 errors, each the same as before; no `KOK` or `KOKORO` ID is defined twice; `check_sysml_model.py` is clean; 30 test modules that read the specs pass.

**What this does not fix.** `decomp_check.py` and `goal_check.py` keep the errors that F-17 counted: they come from low-level requirements sitting in a high-level node, not from the duplicate. That needs child nodes for the core, which is a plan of its own.

**Not touched.** The copy in the core's repository (`MIA-Kokoro/specs/`, the owner's wish that the core holds its requirements) stays, and can drift from N-7.
