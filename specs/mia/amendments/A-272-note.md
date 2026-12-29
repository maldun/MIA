# A-272: TC-GA-051 (CONTEXT) and TC-GA-201 (BUILDER) count the arrangement save after Keep (REQ-GA-143) (G-V4.EDITPLUS, 2026-12-11)

Status: **Installed** (Plan step 4, written by the agent outside any implementing session; staged under `specs/mia/amendments/A-272/`, nothing installed). The owner approves it and installs it with `tools/apply_amendment_a272.sh --do`; the consumers agree in G-V4's Joint amendments table (row A-272).

- From: T-04 (commit `091e0666`), REQ-GA-143 "Keep saves the places once": after a successful Keep, one route 11 request `PUT /api/v2/graphs/<id>/arrangement` follows route 9's answer. Same treatment as A-270 gave TC-GA-057 and TC-GA-072.
- Joint amendment (M35): two checks of other goals are changed; CONTEXT and BUILDER agree.

## What and why
Two protected checks list every request after Keep that is not a GET and not a `/check`, and expect exactly one `PUT`. With REQ-GA-143 built there are two: the version save and the arrangement save. Their requirements are not contradicted (REQ-GA-055 and REQ-GA-201 say Keep writes one version; it still does). Only the checks over-specify the request list.

1. `tests/acceptance/test_context_browser.py`, TC-GA-051 (CONTEXT), line 332: `assertEqual([m for m, u in writes], ["PUT"])` becomes an assertion that the writes are two PUTs, the first not ending in `/arrangement` (route 9), the second ending in `/arrangement` (route 11); the path is checked without its query. A comment names REQ-GA-143.
2. `tests/acceptance/builder_edit_page.test.mjs`, TC-GA-201 (BUILDER), line 108: `puts` is `[['PUT', '/api/v2/graphs/ctx.t'], ['PUT', '/api/v2/graphs/ctx.t/arrangement']]`.

Every other line of both files is byte-identical (the diff is three lines in all).

## Other Keep request-list assertions (scanned)
`context_edit_page.test.mjs`, `builder_edit_connections.test.mjs`, `builder_edit_page.test.mjs` (rest), `test_context_browser.py` (rest): none other lists the requests after Keep. The other `writes(mock)` assertions (`context_edit_page.test.mjs` line 224, `builder_edit_page.test.mjs` lines 102 and 293) are made before any Keep and stay. `builder_edit_connections.test.mjs` (TC-GA-209) and the Keep at `builder_edit_page.test.mjs` line 252 read the stored version only.

## Cause and lesson
The requirement checks of EDITPLUS's Plan compared requirements only. The cross-goal search of other goals' tests for assertions on the same behaviour was missing, so the two checks went unseen until T-04 turned them red. The plan-phase SKILL was updated on 2026-12-11 with a "Cross-goal check" item in Step 4.

## Evidence (`bash tools/apply_amendment_a272.sh --checks`: scratch copy of `HEAD` with the two files overlaid; venv mia312, node, Firefox; no model)
- `test_context_browser.py`: 2 tests OK (TC-GA-051 passes).
- `builder_edit_page.test.mjs`: TC-GA-201 passes.
- `test_graph_edit_browser.py`: 11 tests OK.
- `graph_edit_page.test.mjs` and `graph_editplus_page.test.mjs` together: 36 pass, 7 fail, 1 skipped; the 7 are TC-GA-075 and TC-GA-153 to 158, the known reds of T-06 and T-07. Nothing new fails.

## Install (the owner, on `goal/v4.editplus`)
```
bash tools/apply_amendment_a272.sh             # look
bash tools/apply_amendment_a272.sh --checks    # the checks on a scratch copy
bash tools/apply_amendment_a272.sh --do        # install
git add tests/acceptance/test_context_browser.py tests/acceptance/builder_edit_page.test.mjs
git commit -m "plan: A-272 TC-GA-051 and TC-GA-201 expect the arrangement save after Keep (REQ-GA-143)"
```

## Agreement (for G-V4's Joint amendments table)
| Consumer        | What it agrees to                                   | Box |
|-----------------|-----------------------------------------------------|-----|
| G-V4.CONTEXT    | TC-GA-051 expects the version save, then the arrangement save | [x] |
| G-V4.BUILDER    | TC-GA-201 expects the version save, then the arrangement save | [x] |

## Approval
- [x] A-272 approved by the owner (2026-12-12)
