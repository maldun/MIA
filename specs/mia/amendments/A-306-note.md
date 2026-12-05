# A-306: REQ-CGB-028, REQ-CGB-029, TC-CGB-024, TC-CGB-054, TR-BUILDER-004 and 005 (G-V4.BUILDER, 2026-12-01, D-945 (1), Verify finding V-1)

Status: **drafted; for the owner's install.**

- Finding: the shipped path (the Python `ollama` client) sends `"tools": []`, the oracle's raw HTTP request does not; the replies differ, deterministically (V-1). The owner decided (D-945 (1)): the shipped path stays; equality with the oracle's real-model replies is not required; the quality is decided on a new marked sample from the shipped path (NFR-23). Nothing is implemented here.
- Change (copies of the goal's `requirements.md`, `test-spec.md`, `test-requirements.md` in `A-306/specs/mia/goals/G-V4.BUILDER/`; no protected test file changes):
  - **REQ-CGB-028**: equality only "given the same model replies" (the port of the checks and the merge), verified by TC-CGB-052 (scripted replies, already there); its Eval criterion line is removed; method Test.
  - **REQ-CGB-029**: now "the quality of the shipped path is decided on its own sample": a new sample of at least 120 per kind and pin, drawn with a seed fixed before any mark from a logged run of the shipped path, marked by the owner alone, scored by `score_marks.py` (at most 4 invented, at least 91 right); method Inspection; new check **TC-CGB-054** (reserved). Eval criterion line removed.
  - **TC-CGB-024** no longer verifies a requirement: it is a regression log of the 78 cases (oracle against shipped path), no limit, not gating. **TR-BUILDER-004** becomes "The regression run" (decides nothing; a difference is logged, not re-run); **TR-BUILDER-005** applies also to TC-CGB-054 and REQ-CGB-029. TR-BUILDER-001 and the "Statistical checks" paragraph follow.
  - The n6 and sample A marks stay as records of the spike; they are not carried over by equality.
- Install: `bash tools/apply_amendment_a306.sh` (diff), then `--do`; commit as "plan: A-306 installed". **Before A-308** (its drafts contain these changes; its `--do` refuses otherwise).
- Implement afterwards: nothing in code. Draw the new sample from a logged run of the shipped path (a run with the real model, started by the main session after `ListAgents`), mark it (the owner), score it, then set the measured pairs from the result (REQ-CGB-030). Until then MP-light items and relations stay measured only on the spike's marks, which is the open risk of V-1.

## Open points for the owner (the agent decided none)
1. **TC-CGB-024 and its file** `tests/acceptance/test_builder_equivalence.py`: keep it as the regression log (drafted so; the file is unchanged, but its own asserts still demand equality when `MIA_BUILDER_EQUIV=1` is set, so it would then fail by design: a later amendment must relax it) or retire it (then also TR-BUILDER-004, the suite `eval/suites/builder_equiv` and its 78 cases go; REQ-CGB-029's old cases with them). Proposed: keep as a log, relax the asserts.
2. **The 78 cases** as a non-gating regression log: proposed yes (what is measurable: how far the two transports differ). Or leave them unrun.
3. **REQ-CGB-028 kept for TC-CGB-052** (scripted equivalence) instead of being withdrawn: proposed, since it still catches a defect of the port; the alternative is to withdraw 028 and let 052 verify REQ-CGB-021 only.
4. **REQ-CGB-029's sample** is on MP-light only (as sample n6); MP-full stays unmeasured (D-882) unless the owner wants a sample B from the shipped path too.
5. **Status:** the changed requirements 028 and 029 are still `Approved` in the drafts (no Status line was touched); they need the owner's approval again (History says so).
