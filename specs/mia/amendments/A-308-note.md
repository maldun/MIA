# A-308: REQ-GA-207, REQ-CGB-036, REQ-CGB-007 and their checks (G-V4.BUILDER, 2026-12-01, D-945 (5), (6), Verify findings V-8 and V-7)

Status: **drafted; for the owner's install.**

- Findings: V-8, the `proposed` side-panel part and the 'confirm all proposed' control show only while an item is marked, so a build whose connections are marked but whose items are confirmed cannot be cleared; V-7, `read_context` computes characters // 4 (an item of under 4 characters costs 0 and always fits) and compares the file ending without case (`NOTES.MD`), neither written in a requirement. Decided (D-945 (5), (6)): a line in REQ-GA-207, the code fix as Implement; the rounding rule and the case rule are specified now.
- Change (copies in `A-308/specs/mia/goals/G-V4.BUILDER/`, built on A-306's drafts of the same files; no protected test file changes):
  - **REQ-GA-207**: one `Detail` line (EARS): "While an item or a connection of the working copy is marked proposed, the graph app shall show the `proposed` part of the side panel and the 'confirm all proposed' control"; acceptance criterion adds the case "no item, one connection marked"; Verified by adds **TC-GA-210** (new, browser). TC-GA-066 (seven parts at rest) and REQ-GA-079 stay unchanged, as decided (V-4 is a code fix).
  - **REQ-CGB-036**: "counted as characters / 4 rounded up, so that an item of 1 to 3 characters costs 1"; example: budget 2, items of 3, 4, 5 characters cost 1, 1, 2, the first two are given (floor would give all three); new **TC-CGB-055** (unit).
  - **REQ-CGB-007**: "the ending compared without regard to case"; `NOTES.MD` accepted, `notes.DOCX` refused; new **TC-CGB-056** (unit).
  - `test-requirements.md`: TR-BUILDER-006 applies also to TC-GA-210. The new TCs come from the register (TC-CGB-055, TC-CGB-056, TC-GA-210); TC-CGB-054 is A-306's.
- Install: **after A-306**: `bash tools/apply_amendment_a308.sh` (diff), then `--do` (refuses while A-306 is not installed); commit as "plan: A-308 installed".
- **Implement afterwards** (tests first, unprotected files):
  - TC-GA-210: a JS or Firefox test (as `tests/js/graph-edit-proposed.test.mjs`) red on today's page, then the fix in the page: the part and the control show while an item or a connection is marked, and are created only then (V-4 and V-8 together, D-945 (4), (5)).
  - TC-CGB-055: a unit test in `tests/test_context_builder.py` style, red on `// 4`, then `-(-len(text) // 4)` in `read_context`. TC-CGB-029's numbers (20, 30, 25 tokens) do not change.
  - TC-CGB-056: a unit test of the format check (`context_builder.py` lines using `.lower()` already do this, so the test is green at once: it fixes the behaviour); the route and the command use the same check, say so in the test.

## Open points for the owner
1. **Rounding direction**: round up is drafted (an item always costs at least 1). Alternative: round down and say so (the old behaviour; an item under 4 characters costs 0).
2. The REQ-GA-207 line is a `Detail` line (as in N-5); if the owner wants it as a second sentence of the Text or a new requirement, say so.
3. The `proposed` part "created only while needed" (V-4's fix) is stated in the Detail line's parenthesis, not as its own requirement; REQ-GA-079 stays at seven parts.
4. TC-CGB-056 is green on today's code (the behaviour exists); it is a specification check, not a red test.
5. The changed requirements 007, 036, 207 are still `Approved` in the drafts (no Status line touched) and need the owner's approval again (History says so).
