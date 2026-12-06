# A-254: Model lines of REQ-GA-135 and the TR items of TC-GA-112 (G-V4.REPLAY, Re-Verify N-1 and N-2)

Status: drafted; for the owner's install.

- From: Re-Verify of 2026-12-06 (`specs/mia/goals/G-V4.REPLAY/verification-report.md`, "Re-Verify 2026-12-06"), findings N-1 and N-2, both Low. A-253 installed REQ-GA-135 and TC-GA-112 but left two gaps.
- N-1: `python3 -I tools/check_sysml_model.py .` reports `PROBLEMS: generated r_req_ga_135: no satisfy`. A-253's note said there was no satisfy line for the REQ-GA-12x/13x items; that was wrong: REQ-GA-091 to REQ-GA-134 all have a satisfy, an allocate and dependency lines. Added for REQ-GA-135, in the form of REQ-GA-120 and REQ-GA-134: `satisfy r_req_ga_135 by mia.graphApp;`, `allocate r_req_ga_135 to mia.graphApp;` and `dependency from r_req_ga_135 to fr76 / fr78 / fr79;` (the same three as REQ-GA-120, the left column). The model has no verify line for a TC, so none is added. The part stays `mia.graphApp` (as REQ-GA-120: the model has no separate part for `viewer.js`).
- N-2: TC-GA-112 appeared in no `Applies to` line of `test-requirements.md` (protected). Added to two existing items, no new TR: TR-REPLAY-001 (exact values; TC-GA-099, the closest check, is there) and TR-REPLAY-007 (the page on fake DOM; TC-GA-099 is there). Each gets a History line in the form "Approved with the test requirements (2026-11-29); changed by amendment A-254 ...; Status unchanged". No Status line is touched.
- Not changed: REQ-GA-135, TC-GA-112 and their text; any other TR item.

## The files
| Installed path | Change |
|---|---|
| `specs/mia/architecture.sysml` | three lines after the REQ-GA-134 ones in the satisfy, allocate and dependency lists (5 lines in all) |
| `specs/mia/goals/G-V4.REPLAY/test-requirements.md` | `, TC-GA-112` at the end of Applies to of TR-REPLAY-001 and TR-REPLAY-007; one History line each |

## Unclear (for the owner)
- TR-REPLAY-007 says the checks run against the protected IF-104 v3 mock; A-253's plan for TC-GA-112 names a stand-in `api` in the test (as `tests/js/replay_multiselect.test.mjs`). If TC-GA-112 is not to run on the mock, leave TR-REPLAY-007 out of this amendment (then only TR-REPLAY-001).
- Not added, owner decides: TR-REPLAY-014 (protected material and byte-identity to the red commit; TC-GA-112 is written after that commit), TR-REPLAY-013 (a planted defect for TC-GA-112 would be one more item of its Text, a larger change), TR-REPLAY-002 (the sequences on the mock: TC-GA-112 uses a context graph record, not sequence A to E). No new TR id was needed or reserved.

## How to install
```
bash tools/apply_amendment_a254.sh            # look: 2 files DIFFER; --report readable, --full uncut
bash tools/apply_amendment_a254.sh --do       # install
git add specs/mia/architecture.sysml specs/mia/goals/G-V4.REPLAY/test-requirements.md
git commit -m "plan: A-254 installed (model lines of REQ-GA-135, TC-GA-112 in TR-REPLAY-001 and 007)"
```

- Approval: [X] the owner
