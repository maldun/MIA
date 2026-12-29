# Test requirements: G-V4.GRAPHAPI.CODE

**Test spec:** `test-spec.md`   **Status:** Approved (2026-12-29, written by the agent, for the owner's review by group)

At the merge TR-CODE-001 to 006 go unchanged into the protected `specs/mia/test-requirements.md` (new section at the end, groups as rows of its `## Groups` table), through an owner's script as for RUN.

<!-- Requirements on the checks, apart from the product requirements: under which conditions a measurement counts. Setup kind: the verdict depends on the setup; written out and reviewed in detail. Unit kind: exact expected values; grouped and signed off as a group. -->

## Groups
| Order | Group | What it covers | Test requirements |
|---|---|---|---|
| 1 | EX | Exact values: fingerprints, marks, flags, counts, refusal texts, signed off as a group | TR-CODE-001 |
| 2 | SB | The sandbox: the fake for the fast stages, the real one for hostile code | TR-CODE-002, TR-CODE-003 |
| 3 | ID | The owner and the second account, on every route | TR-CODE-004 |
| 4 | ST | Storage and the existing checks that must stay as they are | TR-CODE-005, TR-CODE-006 |

### TR-CODE-001 – Exact values
- Applies to: TC-CODE-003, TC-CODE-004, TC-CODE-005, TC-CODE-006, TC-CODE-007, TC-CODE-008, TC-CODE-009, TC-CODE-014, TC-CODE-016, TC-CODE-020, TC-IF-104-040, TC-IF-104-041, TC-IF-203-023
- Requirement: REQ-CODE-003
- Group: EX
- Kind: unit
- Text: The expected values of these checks shall be exact values: a fingerprint written out in hex, a flag, a count, a step ID, a stored record; no tolerance and no check by "contains". The expected fingerprint of TC-CODE-003 shall be recomputed by a route that does not use the product (SHA-256 of the five parts joined as the requirement says, computed in the test's own helper and once by hand with `sha256sum`).
- Rationale: every outcome is an ID, a flag or an equality; a check that accepted any text for a fingerprint or ignored a missing name in a refusal would pass a runner that refuses for the wrong reason.
- Credibility aspect: reference accuracy
- Verified by: known answer
- Sign-off: skimmed as a group
- Status: Approved

### TR-CODE-002 – The fake sandbox is as strict as the real one
- Applies to: TC-CODE-009, TC-CODE-010, TC-CODE-011, TC-CODE-013, TC-CODE-015, TC-CODE-016
- Requirement: REQ-CODE-011
- Group: SB
- Kind: setup
- Text: The fake sandbox of the fast stages shall have the interface of `sandbox.run` (code text and inputs in, output or a stop reason out, an `available` flag), count its calls, and run no code of the step in the test's own process; the fake shall be checked against the real sandbox by one case that both answer the same (the doubling step of TC-CODE-011).
- Rationale: a fake that ran the code in the runner's process would make REQ-CODE-011 pass while the runner runs code itself; the shared case keeps the fake honest.
- Credibility aspect: fidelity of fakes
- Verified by: comparison with the real sandbox (stage 2 case)
- Status: Approved

### TR-CODE-003 – Hostile code runs on the real sandbox, each case alone
- Applies to: TC-CODE-012, SMOKE-CODE-001
- Requirement: REQ-CODE-012
- Group: SB
- Kind: setup
- Text: Each of the five hostile cases shall run as its own test with the host's bubblewrap, the effect looked for outside the space (a marker file that must stay unread and unwritten, a listening socket that must see no connection, the process table after the run, the wall time against the limit plus 5 s), and each case shall be shown able to fail by running it once with the sandbox replaced by a plain subprocess (the case must go red). Without bubblewrap the cases are skipped and reported as skipped, never as passed.
- Rationale: "no access" is shown only by looking where access would leave a trace; a case never seen failing proves nothing; a silent skip must not read as green.
- Credibility aspect: ability to fail
- Verified by: planted defect (`tools/plant_defects.py`: sandbox replaced by a subprocess)
- Status: Approved

### TR-CODE-004 – Owner and second account on every route
- Applies to: TC-CODE-001, TC-CODE-002, TC-CODE-017, TC-CODE-018, TC-IF-104-039, TC-IF-203-024
- Requirement: REQ-CODE-002
- Group: ID
- Kind: setup
- Text: Each of these checks shall run with two account fixtures, the owner and a second account that is not the owner, through the service, the API route (with a foreign Origin as one extra case) and the page action's call; after every refused call the stored records shall be compared with those before the call and be equal.
- Rationale: the owner rule is easy to enforce on one route and forget on another; "nothing changed" must be looked at in the store, not read from the answer.
- Credibility aspect: coverage of entry points
- Verified by: planted defect (the owner check removed from one route; each route's case must go red)
- Status: Approved

### TR-CODE-005 – Both storage backends
- Applies to: TC-CODE-001, TC-CODE-004, TC-CODE-019, TC-IF-302-016, TC-IF-302-017
- Requirement: REQ-CODE-001
- Group: ST
- Kind: setup
- Text: The checks on stored step trust shall run on the fake storage in stage 1 and on a throw-away PostgreSQL (`tools/contract_postgres.sh`, the image local, no pull) in stage 2, and give the same answers on both; a run where PostgreSQL is missing is reported as skipped for that backend.
- Rationale: IF-302 has two backends and `move_store` crosses them (REQ-CODE-019); a table that works only on the fake would pass in the fast stage and fail in use.
- Credibility aspect: fidelity of stand-ins
- Verified by: contract suite on both backends
- Status: Approved

### TR-CODE-006 – What must stay as it is
- Applies to: TC-CODE-006, TC-CODE-007, TC-CODE-008, TC-CODE-020
- Requirement: REQ-CODE-006
- Group: ST
- Kind: setup
- Text: The regression named in the test spec (TC-RUN-016 to 019 and 030 to 039, TC-KOK-012, the IF-104 v2 suite except the golden of TC-IF-104-19, the signature and option keys pinned by `test_kokoro_parent_behaviour.py` and `test_core_characterization.py`) shall run in the same stage run as the new checks, and its files shall be unchanged against `goal/v4` except the amended contract and mock files named in A-260.
- Rationale: CODE adds a check to the run path and a field to the API; the cross-goal check found no other conflict, and this requirement keeps it that way (a step trust argument on `Toolbox` would turn two protected checks red).
- Credibility aspect: reference accuracy
- Verified by: diff of protected files against `goal/v4` and the stage run
- Status: Approved
