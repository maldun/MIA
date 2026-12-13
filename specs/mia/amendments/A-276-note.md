# A-276: SMOKE-EDITPLUS-002 expects the arrangement save after Keep (REQ-GA-143) besides the button's, three requests (TR-EDITPLUS-009) (G-V4.EDITPLUS, 2026-12-13)

Status: **Proposed** (Deploy, written by the agent outside any implementing session; staged under `specs/mia/amendments/A-276/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a276.sh --do`. EDITPLUS's own check, so no agreement table. Same kind as A-272 (checks that did not count the arrangement save after Keep).

- From: second run of SMOKE-EDITPLUS-002 on the owner's host (2026-12-13, after A-275, `https://localhost:8687`): store answer `live` PASS, release checksum unchanged PASS, new version of `cp2.multi` in the MVP's volume PASS (4 to 5), but "exactly the Keep and the arrangement save were sent and answered" FAIL, exit 1.
- Requirement: REQ-GA-143 and REQ-OPR-013 stand; only the smoke is changed.

## What and why
The request log of `mia-live_mia_1` for that run shows the page's writes in this order, each answered 200: `PUT /api/v2/graphs/cp2.multi` (route 9, the Keep), `PUT /api/v2/graphs/cp2.multi/arrangement` (route 11, sent by the page right after the Keep answered), `PUT /api/v2/graphs/cp2.multi/arrangement` (the click on "Save arrangement"). REQ-GA-143 says: when a Keep succeeds, the Graph app sends the places of all drawn steps of the kept version in one route 11 request; A-270 staged the smoke before that was counted and it still expects two requests. The product behaves as specified; the smoke's list is stale.

Change (3 places, docstring included): the expected list gets the second `PUT .../arrangement`; the docstring says three requests and why; the result text names the three. The owner's two actions (one Keep, one "Save arrangement"), the cookie rule, the checksum and the version count (+1: the arrangement saves write no graph version) are unchanged.

## Evidence (`bash tools/apply_amendment_a276.sh --checks`, no cookie)
- The draft compiles; without the cookie it says "cannot run" (exit 2).
- The expected list in the draft is the sequence seen in the log. The result of the amended smoke itself is the Deploy run after installation (the MVP's volume gets a sixth version of `cp2.multi`, which belongs to the run).

## Install (the owner, on `goal/v4`; each command on one line)
```
bash tools/apply_amendment_a276.sh             # look
bash tools/apply_amendment_a276.sh --checks    # compile and show the expected requests
bash tools/apply_amendment_a276.sh --do        # install
git add tests/smoke/smoke_editplus_mvp.py specs/mia/amendments/A-276-note.md specs/mia/amendments/A-276 tools/apply_amendment_a276.sh
git commit -m "plan: A-276 SMOKE-EDITPLUS-002 expects the arrangement save after Keep (TR-EDITPLUS-009)"
```

## Approval
- [X] A-276 approved by the owner
