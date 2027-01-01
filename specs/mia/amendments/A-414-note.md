# A-414: the test requirement TR-CTQ-027 moves to the file where its checks are (G-V4.CTXQUALITY, slice S1b, 2027-01-01)

Status: proposed (the owner installs it; nothing is installed).
Patch: `specs/mia/amendments/A-414.patch`; installer: `tools/apply_amendment_a414.sh`.

- From: `verification-report-s1b.md`, second re-verification, F-15; the owner chose a small amendment on 2027-01-01 (D-1094).
- Cause: TC-IF-102-013 and 014 are in `specs/mia/test-spec.md`, A-413 put their test requirement into the goal's `test-requirements.md`. The trace check reads one folder at a time, so it reported both checks as without a test requirement.
- Change: TR-CTQ-027 is removed from the goal's file and added to `specs/mia/test-requirements.md`, group BK (Backends and data). Its text is the same.
- Its `Requirement:` line names only IF-102, as the rows of the two checks do. REQ-API-107 and REQ-API-111 are in the goal's folder and would give two new errors; other test requirements of the goal name both.
- Measured in a scratch copy, `trace_check.py --spec-dir specs/mia`: 622 errors before, 620 after; the goal's folder: 812 before, 809 after.
- No code and no check changes. TR-CTQ-027 stays Draft; its status is the owner's.
