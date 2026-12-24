# A-384 (proposed): TC-DEPS-008 looks up socket.io-parser by its normalised name (REQ-DEPS-017)

Proposed by the agent, 2026-12-24 (task T-04). Change of the fixed set: none.

| File | Change |
|---|---|
| `tests/acceptance/deps/test_deps_flaw_check.py` (protected) | one key: `("npm", "socket.io-parser")` -> `("npm", "socket-io-parser")` |

Why: the test's own `parts()` indexes the report by `norm(name)`, which writes every `.` as `-`, so no report of any tool has the key with the dot:
the test fails with `KeyError` whatever the tool prints. What the line checks (the part is flawed) stays. The expected result is unchanged.

Evidence: with that one key changed in memory, all 10 cases of the file pass against `tools/flaw_check.py`; unchanged, 9 pass and this one raises `KeyError`.

Run: `bash specs/mia/amendments/A-384/apply.sh` (the owner; it commits nothing).
