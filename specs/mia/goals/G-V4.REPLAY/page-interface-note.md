# Interface note: the replay part in the graph app for the page, contract and browser checks (proposal for Plan step 4, G-V4.REPLAY)

Status: **approved** by the owner (2026-11-29, D-718, Q-1, as named). The red tests of A-250 use these names. Inside the node N-5 (page code and test hooks); no contract in `contracts/` (D-691: no interface change). Pattern: `../G-V4.VIEW/page-interface-note.md` (D-443) and `../G-V4.EDIT/page-interface-note.md` (D-668), which stay in force; this note adds to them. A change after approval is a plan amendment.

## Why
The scenarios of `test-spec.md` say what the replay part shows; the checks need the modules a node test and the contract runner load, the controller REPLAY's part returns, which elements a check reads, what the page hands to the drawing, and a read-only browser hook. TR-REPLAY-007: page checks read DOM text, attributes, the controller's `state()` and what the page hands to the drawing; TR-REPLAY-009: the contract check runs the same module files under Node; TR-REPLAY-010: browser checks wait on page state.

## 1. Modules (`graph_app/`, plain ES modules, no build step, REQ-GA-009)
| Module | Export | What it does |
|---|---|---|
| `playback.js` (new; from round 02's `replay.js`, written again test-first) | `applyEntry(graph, entry)` | the graph after one entry, as `apply_change` of `graph_api_v2.py` plays it (the term *fits*, A-213 for `change_header`); throws an `Error` when the entry does not fit; never changes `graph` (REQ-GA-108, 128) |
| | `playSpan({records, contents, from, to})` | the steps of a span: `records` route 7's items, `contents` route 4's `graph` per version number (`contents[v]`). Returns `{steps, boundaries}`: each step `{kind: 'entry' \| 'jump', version, n?, op?, target?, jump?, graph, ...}` (`graph` the played graph after the step; `jump` one of `before_the_record`, `restore`, `mismatch` (an entry that does not fit, REQ-GA-109; `n`, `op`, `target` name it), `differs` (a boundary not identical, REQ-GA-111)); each boundary `{version, identical}` for every version after `from`, `identical` false for a version whose entries did not give the kept version, true after a `mismatch` jump (the jump brings the kept version, D-842) (REQ-GA-104 to 111, 130). Pure; the runner and the page call the same function |
| `comparison.js` (new; from round 02's `compare.js`) | `difference(before, after)` | the entries `derive` of `graph_api_v2.py` gives, in its order (`op`, `target`, `before`, `after`, `connections` of a removed step) (REQ-GA-113, 129) |
| `replay.js` (new) | `createReplay({document, viewer, api})` | adds the replay part to a viewer (section 3) and returns the controller below; created after the editor |
| `api.js` (changed) | `httpApi(fetchFn, base)` | adds `changes(id)` (GET route 7); the rest unchanged |
| `viewer.js` (changed) | `createViewer(...)` | unchanged arguments; the viewer interface gets what the replay part needs to draw a played graph or a comparison with marks, to keep places and the selection (REQ-GA-100, 115, 120 to 122); the names of these additions are Implement's (no check calls them) |
| `app.js` (changed) | – | `createReplay({document, viewer, api})` after `createEditor` |

### Replay controller (returned by `createReplay`)
| Method | Effect |
|---|---|
| `state()` | read-only: `{mode, step, steps, from, to, graph}`: `mode` `record` \| `playback` \| `comparison`; `step` the steps taken (0 at the start); `steps` as `playSpan` gives them, each `{kind, version, n, jump, op, target}`; `graph` the played graph in a playback (the start version's content at step 0), else `null` |

The checks drive the part through its controls (section 3), not through methods: a click, then the page settles.

## 2. What the page hands to the drawing (additions to VIEW's section 3)
- A marked step or connection carries `change: 'added' | 'removed' | 'changed'` in what `show` receives, and the word in its `label` (a connection's `label` is the word) (REQ-GA-100, 116).
- A removed step or connection stays in the picture, marked `removed`, until the next step (D-702); the comparison hands the later version's steps and connections plus the removed ones (REQ-GA-115).
- Places: steps of the span's start version keep the places they had (the saved arrangement first); a step the start version does not have is placed without moving the others, the same way in every play (REQ-GA-121, 122).

## 3. Hooks in the page (attributes; the checks read only these and visible text)
- Replay part: `[data-replay]` inside `[data-area=history-row]`, beside the unchanged `[data-later=REPLAY]` line (D-695). Its only controls: `select[data-replay-from]`, `select[data-replay-to]` (option `value` = version number), `#replay-start`, `#replay-back`, `#replay-forward`, `#replay-end`, `#replay-compare`; a control not offered carries `disabled` (REQ-GA-099, 103, 125, 127).
- `[data-replay-line]`: one line; in a playback the line of the current step (the start: step count and end version; an entry: version, entry number, the entry's words, at a boundary `identical` or `not identical`; a jump: its version and kind (`before the record`, the restored version, the mismatching entry with `op` and target, or `not identical`)); in a comparison `Version a and version b do not differ.` when there is no difference (REQ-GA-097, 101, 105, 106, 109 to 111, 117). The checks test named parts (D-709).
- `[data-replay-error]`: present only after route 4, 5 or 7 failed: "The record was not loaded: <reason>", the reason the error code of an answer (`internal`) or the message of a request without an answer (REQ-GA-112).
- `[data-replay-list]`: in record mode the shown version's record: `[data-record-head="<v>"]` (one line: account, time as the status bar writes it, `from version <f>`; inside it `[data-record-kind]` with the words of a record that is not `editor`, REQ-GA-095), then one `[data-entry="<v>.<n>"]` per entry in the order of `n`, each with `[data-entry-text]` (e.g. `changed step step.write: toolbox_id: "t4" → "t5"`, `removed connection e2: step.write → var.out`, `changed the description: "a" → "b"`) and `[data-reason]` (the reason or `no reason given`) (REQ-GA-091 to 094). In a playback every version of the span: its head and entries, or `[data-jump="<v>"]`; the current step's item has `aria-current="step"` (REQ-GA-105, 119). In a comparison one `[data-difference="<i>"]` per line, with `[data-entry-text]` (REQ-GA-113, 114). Everything as text (REQ-GA-096).
- Test hook (browser only, read-only): `window.graphReplayTest = {state(), marks(), markColours()}`: `state()` as the controller's; `marks()` `{<step or connection ID>: word}` of the shown picture; `markColours()` `{added, removed, changed}`, the colours the drawing uses for the three marks as the browser resolves them (TC-GA-095, 110).

## 4. Stand-ins and runners
- `tests/helpers/replay_page.mjs` (protected, new): `replayMock()` (the v3 JS mock with cp2.multi, `owner` logged in), `keepSequence(mock, name)`, `replayPageWith({mock})` / `openedAt(mock, version)` (viewer, editor and replay part as app.js creates them), the hook readers.
- `tests/helpers/replay_sequences.json`: the sequences of TR-REPLAY-002, read by the page, contract and browser checks; `replay_sequences.py` keeps them through routes 9 and 10.
- `tests/helpers/replay_faults.mjs` and `replay_faults.py`: REPLAY's fault wrapper (TR-REPLAY-008, D-714).
- `tests/helpers/replay_contract_runner.mjs`, `replay_contract.py`, `replay_generator.py`: the JavaScript side, the shared parts and the seeded generator of the contract checks.
- Checks: `tests/acceptance/graph_replay_page.test.mjs` (page), `test_replay_contract.py` and `test_replay_move.py` (contract), `test_graph_replay_browser.py` (browser), `tests/smoke/smoke_replay.py` (SMOKE-REPLAY-001).

## Stub for step 4
None in the product: every page check fails at its first call with "graph_app/replay.js with createReplay is not written yet" (or `playback.js`), the contract checks with the runner's "graph_app/playback.js is not written yet", the browser checks at their first hook lookup. No check fails on import or collection.

## Open questions (with my proposal)
1. Names of modules, controller, hooks and the drawing's `change` field as above? Proposal: yes; Implement writes the page against them.
2. `[data-replay-error]`'s reason: the error code for an answer, the message for a request without one (section 3)? Proposal: yes; TR-REPLAY-001 lets the reason be checked by "contains".

## History
- 2026-11-29: proposal written with the red tests of A-250 (Plan step 4).
- 2026-11-29: approved by the owner as named (D-718, Q-1); the reason of `[data-replay-error]` as proposed (open question 2).
