# Test requirements: G-V4.DEPS

**Test spec:** `test-spec.md`   **Status:** Approved (2026-12-24, Plan step 3, written by the agent)

At the Plan gate TR-DEPS-001 to 006 go into the protected `specs/mia/test-requirements.md` with the red tests (A-380). No test-requirement catalog in the repository: nothing adopted.

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values of the file checks | TR-DEPS-001 |
| 2 | ST | The stand-in of the flaw service and its recorded replies | TR-DEPS-002 |
| 3 | EN | Which image, venv and base commit a result counts for | TR-DEPS-003, TR-DEPS-004, TR-DEPS-005 |
| 4 | AB | The checks can fail | TR-DEPS-006 |

### TR-DEPS-001 – Exact values
- Applies to: TC-DEPS-001, TC-DEPS-002, TC-DEPS-003, TC-DEPS-005, TC-DEPS-007, TC-DEPS-010
- Requirement: REQ-DEPS-001
- Group: EX
- Kind: unit
- Text: Versions, hashes, part names and file names shall be compared as whole values, with package names normalised as PEP 503 says and no other tolerance.
- Rationale: a check that accepts a range of versions cannot show which version is delivered.
- Credibility aspect: reference accuracy
- Verified by: known answer
- Status: Draft

### TR-DEPS-002 – The stand-in of the service
- Applies to: TC-DEPS-007, TC-DEPS-008, TC-DEPS-009
- Requirement: REQ-DEPS-017
- Group: ST
- Kind: setup
- Text: The flaw check tests shall ask a server on the loopback address that answers with replies recorded from the public service, in a file that states their date, and shall open no other connection.
- Rationale: invented reply shapes would test the tool against itself; the list of the public service changes daily.
- Credibility aspect: fidelity of stand-ins
- Verified by: the recorded file; the live run of TC-DEPS-011 with the same tool
- Status: Draft

### TR-DEPS-003 – The image that counts
- Applies to: TC-DEPS-006
- Requirement: REQ-DEPS-012
- Group: EN
- Kind: setup
- Text: The image check shall count only for an image whose version label names the commit under test; a skipped run shall never count as passed in Verify.
- Rationale: older `localhost/mia` images stay on the host.
- Credibility aspect: validity domain
- Verified by: the check reads the label and fails on another commit
- Status: Draft

### TR-DEPS-004 – The venv that counts
- Applies to: TC-DEPS-004
- Requirement: REQ-DEPS-011
- Group: EN
- Kind: setup
- Text: The venv check shall count only on Python 3.12 in the venv `mia312`, state the interpreter's path in its output, and skip on any other Python version.
- Rationale: the system Python is 3.14 and holds other packages.
- Credibility aspect: validity domain
- Verified by: the printed path in the Verify log
- Status: Draft

### TR-DEPS-005 – Before and after
- Applies to: TC-DEPS-011, TC-DEPS-012
- Requirement: REQ-DEPS-025
- Group: EN
- Kind: setup
- Text: Both sides shall run on the owner's host, the old side before the first version change with the old packages, each red test listed by name, a suspected flaky one re-run once on both sides.
- Rationale: known red tests (`test_kokoro_quality` `audit`, TC-RCX-013) must not hide a new one.
- Credibility aspect: repeatability
- Verified by: the two logs
- Status: Draft

### TR-DEPS-006 – The checks can fail
- Applies to: TC-DEPS-001, TC-DEPS-002, TC-DEPS-003, TC-DEPS-004, TC-DEPS-005, TC-DEPS-006, TC-DEPS-008, TC-DEPS-009, TC-DEPS-010
- Requirement: REQ-DEPS-008
- Group: AB
- Kind: setup
- Text: Each check shall be shown to fail: red before its task, and in Verify with a planted defect of its own (`tools/plant_defects.py`).
- Rationale: a file check that reads nothing passes.
- Credibility aspect: ability to detect defects
- Verified by: the red run and the planted-defect run
- Status: Draft
