# A-253: The confirmed-by line stays in a playback (G-V4.REPLAY, D-849, Verify F-3)

Status: drafted; for the owner's install.

- From: Verify finding F-3 of `specs/mia/goals/G-V4.REPLAY/verification-report.md`. The "confirmed by" line (BUILDER's REQ-GA-206, shown on a click of a step with a confirmed mark) disappears when a playback or comparison redraws the selection; the requirements were silent. Decided by D-849 (owner, 2026-12-06, "fix both", the main session's proposal): the line stays visible while a playback or comparison redraws the selection, as long as the selected step is in the picture shown.
- What: new REQ-GA-135 (Status Draft, group LY) and new TC-GA-112 in `test-spec.md` (row and scenario), and the model lines of REQ-GA-135 in `architecture.sysml`. Staged as copies under `specs/mia/amendments/A-253/`. No protected file is touched: TC-GA-112 is proposed as an unprotected JS test.
- Not changed: REQ-GA-120 (the left column keeps the selection) and REQ-GA-206 (BUILDER's); a step missing in the picture still shows "Nothing selected." (REQ-GA-120, REQ-GA-044). F-1 (a multi-selection in a playback) is another finding and not part of this amendment.

## The files
| Installed path | Change |
|---|---|
| `specs/mia/goals/G-V4.REPLAY/requirements.md` | group row 6 (LY) lists REQ-GA-135; new REQ-GA-135, Status Draft, with its History line (as A-252 marks a draft: "draft, Status unchanged"). No existing Status line touched |
| `specs/mia/goals/G-V4.REPLAY/test-spec.md` | TC-GA-112 row (after TC-GA-111) and scenario; the header range reads "REQ-GA-091 to REQ-GA-135, REQ-GA-135 a draft". The Status line of the file is untouched |
| `specs/mia/architecture.sysml` | `requirement def <'REQ-GA-135'> ..._Ga135` after REQ-GA-134 and `requirement r_req_ga_135 : ...` in the usage list, same form as REQ-GA-120 and REQ-GA-134 (a doc and a `verifiedBy = test` Trace; there is no satisfy line for the REQ-GA-12x/13x items) |

## Proposed text for the owner's review-log line (review-log.md is not edited here)
D-849 | **G-V4.REPLAY Verify F-3, the "confirmed by" line in a playback, owner maldun, 2026-12-06 (relayed by the main session), "fix both" as proposed.** While a playback or comparison redraws the selection, the left column keeps the REQ-GA-206 "confirmed by" line of the selected step as long as the step is in the picture shown. New REQ-GA-135 (Draft) and TC-GA-112 by A-253; the fix in `graph_app/viewer.js` by Implement. Not chosen: leaving the line out inside a playback (two looks for one selected step); a change of REQ-GA-120 itself (BUILDER's line stays REQ-GA-206's).

## Unclear (for the owner)
- `architecture.sysml`: only the requirement def and usage are added. I found no satisfy or dependency line for REQ-GA-12x or 13x in the file, so I added none. The status of the `@Implementation` of `graphApp`/`viewer` is not touched. Whether the trace check wants the TC in the model is not known; run `bash tools/check_sysml.sh` and `python3 -I tools/check_sysml_model.py .` after the install. I checked the staged `.sysml` only by the model check started in the background (result in the main session's report).
- Number of the TR: TC-GA-112 has no TR-REPLAY row of `test-requirements.md` (protected). TC-GA-099 (REQ-GA-120) is the closest; if the trace check asks for a TR, the owner adds it.
- The "A-252 convention" for the History line of a new item: A-252 changed only existing items. The new item's line follows the form of its neighbours with "draft, Status unchanged".

## For Implement (test first; unprotected tests and code)
- `tests/js/replay_confirmed_line.test.mjs` (new, failing first; as `tests/js/replay_multiselect.test.mjs` sets up the viewer, the replay part and a stand-in api, with `api.changes` answering a record in which step `a`'s proposed mark is removed by someone at a time, a context graph): (1) select `a` (the line shows), Start a playback and Forward until `a` is in the picture: `[data-confirmed-by]` and `[data-confirmed-at]` show; (2) the same for a step `b` with no confirmed entry: none; (3) a step that the picture does not have: the left column shows "Nothing selected."; (4) a step that is proposed (`data.proposed`) shows no line, as outside a playback; a stale answer (the selection changed while `api.changes` is awaited) is dropped.
- `graph_app/viewer.js`: `showSelected` (line 225) draws the remembered step through `showStep` (line 240), which does not call `confirmedLine` (line 296); only `selectStep` (line 369 to 380) does, with its guards (`!step.data?.proposed`, `shown?.graph.kind === 'context'`, the `h3` check that the selection is unchanged). Move that block into a helper (for example `addConfirmedLine(id, step)`) that `selectStep` and the step branch of `showSelected` both call. `records` is read once per opened graph (`records ??=`): check in the test that a playback of a span does not read it again for every step, and that `kind` is read from `graphShown()` during a playback (the played graph) as well as from `shown.graph`. Because `showSelected` is not async, the line is added after the answer, with the same `h3` check. Bump the version of the part (REQ-GA-135, `viewer.js`) and note it in `implementation-log.md` (finding F-3).

## How to install
```
bash tools/apply_amendment_a253.sh            # look: 3 files DIFFER; --report readable, --full uncut
bash tools/apply_amendment_a253.sh --do       # install
git add specs/mia/goals/G-V4.REPLAY/requirements.md specs/mia/goals/G-V4.REPLAY/test-spec.md specs/mia/architecture.sysml
git commit -m "plan: A-253 installed (the confirmed-by line stays in a playback, D-849)"
```

- Approval: [ ] the owner
