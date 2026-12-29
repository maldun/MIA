# A-252: End stays in the playback (G-V4.REPLAY, D-848, FB-016)

Status: drafted; for the owner's install.

- From: the acceptance walk (FB-016 in `specs/mia/goals/G-V4.REPLAY/feedback-acceptance-walks.md`), decided by D-848 (3): End goes to the last step of the playback and stays in it, so the owner can step back. Leaving a playback stays as REQ-GA-102 has it for another version shown, and a new Start or Compare ends it. No new control: the seven controls stay (a Stop control is noted for a later goal only).
- What: the wording of REQ-GA-102 and REQ-GA-124 (and one word in REQ-GA-126's criterion), TC-GA-084 and TC-GA-101 in `test-spec.md` (row and scenario; TC-GA-103 and TC-GA-102 only say "presses End"), and two protected checks. Staged as copies under `specs/mia/amendments/A-252/`.
- Not changed: REQ-GA-099 (no Forward at its end; End now reaches that state), REQ-GA-118 and REQ-GA-125 and TC-GA-097, TC-GA-102, TC-GA-111 (the list of seven controls), `test-requirements.md` (TR-REPLAY-013's "a save sent on End" still reads true).

## The files
| Installed path | Change |
|---|---|
| `specs/mia/goals/G-V4.REPLAY/requirements.md` | REQ-GA-102: title "The end of a playback, and leaving it", text, rationale, criterion, History line; REQ-GA-124 text and criterion; REQ-GA-126 criterion (REQ-GA-125 needs no change: it lists the controls, which stay) ("pressing End"). Status lines untouched |
| `specs/mia/goals/G-V4.REPLAY/test-spec.md` | TC-GA-084 (row and scenario), TC-GA-101 (row and scenario), TC-GA-103 scenario word |
| `tests/acceptance/graph_replay_page.test.mjs` (protected) | TC-GA-084 rewritten: End at step 2 gives mode playback, step 3 of 3, graph = version 5, drawing = version 5, Back on, Forward and End off; Back gives step 2 and End on; Start gives step 0; Forward twice, Compare gives mode comparison with End off; version 3 chosen gives version 3, no mark, mode record |
| `tests/acceptance/test_graph_replay_browser.py` (protected) | `wait_step`: End waits for mode playback at the last step (step = steps.length, > 0), Start waits for playback at step 0 (a Start after End finds the mode already playback); TC-GA-101 expects mode playback, step 3 of 3 after End, End disabled there, then Compare, End disabled in the comparison; docstring example. TC-GA-100: the End press after the last Forward is removed (End is disabled at the last step; the next Start begins a new playback anyway). TC-GA-102 and TC-GA-103 press End only in a playback before its last step, so they stay |

## Checked on a scratch copy (nothing here changed)
- The page checks with the staged TC-GA-084 and the installed `replay.js`: 22 pass, TC-GA-084 red. With a throw-away End handler (`if (mode === 'playback') { step = steps.length; drawStep(); render(); return; }`) and `offer(end, mode === 'playback' && step < steps.length)`: 23 of 23 green. With the handler but the old `offer(end, mode !== 'record')`: TC-GA-084 red (End offered at the last step).
- The browser checks (Firefox): with the installed `replay.js` TC-GA-101 red; with both stand-ins 9 of 9 green.

## For Implement (test first; unprotected tests and code)
- `tests/js/graph-replay-play.test.mjs` line 104 to 109 ("Forward twice, End -> drawing = version 2 ..., mode record, `state().graph` null"): new expectation: mode `playback`, step = steps.length, `state().graph` the last step's graph, Forward off, Back on; line 117 to 118 (`marks()` after End is `{}`) now keeps the last step's marks; line 89 (End pressed to clean up) may stay. Look also at `tests/js/graph-replay-compare.test.mjs`, `graph-replay-layout.test.mjs`, `graph-replay-list.test.mjs` where they press `#replay-end` (grep `replay-end`): each expectation of mode `record` after End changes.
- `graph_app/replay.js`: the End click handler (line 274): in a playback set `step = steps.length` and draw it as Forward does (`drawStep()`, `render()`); no `leave()`, no `viewer.drawPlayed(null)`. `render()`, `offer(end, mode !== 'record')` (line 157) becomes `offer(end, mode === 'playback' && step < steps.length)`: End is offered only in a playback that is not at its last step (disabled in a comparison, with no playback and at the last step; the owner's answers). `highlight()` then marks the last entry. Bump the version of the part (REQ-GA-102's wording changed) and note it in `implementation-log.md`.

## Decided by the owner (D-848)
- End is not offered in a comparison (disabled there).
- At the last step of a playback End is disabled, like Forward.
- End's behaviour stays inside REQ-GA-102 (no new REQ number); the picture after End carries the mark of the last entry (as arriving by Forward); the staged checks do not test those marks.

## How to install
```
bash tools/apply_amendment_a252.sh            # look: 4 files DIFFER; --report readable, --full uncut
bash tools/apply_amendment_a252.sh --do       # install
git add specs/mia/goals/G-V4.REPLAY/requirements.md specs/mia/goals/G-V4.REPLAY/test-spec.md \
        tests/acceptance/graph_replay_page.test.mjs tests/acceptance/test_graph_replay_browser.py
git commit -m "plan: A-252 installed (End stays in the playback, D-848)"
```

- Approval: [ ] the owner
