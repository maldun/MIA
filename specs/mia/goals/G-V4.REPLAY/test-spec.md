# Test specification: G-V4.REPLAY

**Requirements:** `requirements.md` (REQ-GA-091 to REQ-GA-135, REQ-GA-135 a draft (A-253), the others approved by the owner, D-707, D-708)   **High-level spec:** HR-001 to HR-012 (no hard bound; measures HR-010 to HR-012), approved `c717dae4`   **Contract:** IF-104 v2 routes 4, 5, 7 with v3's entries (A-210, A-213), unchanged (D-691)   **Status:** Approved (2026-11-29, Plan step 3, written by the agent for the owner's review one check at a time)

Where they go at the merge: every TC-GA row and its scenario into `specs/mia/nodes/N-5-graph-app/test-spec.md` (a section "Test cases of G-V4.REPLAY"), SMOKE-REPLAY-001 into the root smoke tests beside SMOKE-VIEW-002; the test requirements TR-REPLAY-001 to 014 into `specs/mia/test-requirements.md` by an owner's script, as for VIEW and EDIT.

Every check is exact: the expected value is a list of entries in order, a text the page shows, a set of marked steps and connections, an enabled or disabled control, a place in whole pixels, a request list, or zero differences against the backend. No check is statistical (no model step, no noisy measurement; the seeded measure HR-010 is deterministic, D-699). Levels: *page* runs the real page modules of `graph_app/` under `node --test` on the fake DOM against the JS mock of IF-104 v3 (stage 1); *browser* runs the real page in headless Firefox against the real v3 backend (stage 2); *contract* runs the page's playback and difference modules under Node against `apply_change`, `derive` and `content` of `graph_api_v2.py` on the real backend (stage 1, the move stage 2). The sequences A to E, the faults and the stores named below are fixed in `test-requirements.md` (TR-REPLAY-002 to 006).

**Needs EDIT's merge (D-693).** The page checks need IF-104 v3's JS mock and EDIT's page on `goal/v4`; TC-GA-104 and TC-GA-109 need EDIT's editor. They are written in step 4, after `goal/v4` (with EDIT) is merged into this branch.

**Protected checks of VIEW and EDIT stay as they are** (D-695, D-703): TC-GA-033 runs unchanged with REPLAY's controls in the page and is one of the checks of REQ-GA-123.

## Test cases
| Test ID | Verifies | Level | Stage | Setup / inputs | Expected result | Limit / tolerance |
|---|---|---|---|---|---|---|
| TC-GA-076 | REQ-GA-091, REQ-GA-092 | page | 1 | the JS mock with `cp2.multi` and sequence A (version 5, three editor entries, kept by `owner` from version 4); history opened | version 5 shown: the replay part lists entries 1, 2, 3 in this order under one line naming `owner`, version 5's time as the status bar writes times and "from version 4"; version 4 shown: no entry listed | exact |
| TC-GA-077 | REQ-GA-093, REQ-GA-094 | page | 1 | as TC-GA-076 | entry 1 reads `changed step step.write: toolbox_id: "t4" → "t5"` with `fix the tool`; entry 2 `removed connection e2: step.write → var.out` with `no reason given`; entry 3 `changed the description: "a small workflow" → "a checked workflow"` with `no reason given` | exact |
| TC-GA-078 | REQ-GA-095 | page | 1 | the JS mock with `cp2.multi`; version 5 a derived save, version 6 a restore of version 1, version 7 an editor list of one change (TR-REPLAY-002, sequence K) | version 5's line holds the words of a derived record, version 6's "restores version 1", version 4's "kept before the record of changes existed"; version 7's line holds none of the three | exact |
| TC-GA-079 | REQ-GA-096 | browser | 2 | Firefox; a throw-away files store; `cp2.multi` version 5 kept with one entry whose reason and changed value are the hostile text of TR-REPLAY-006; a dialog listener | the text appears as written in the list and in the playback line at that step; the number of `img`, `script` and `b` elements is the same before and after; no dialog | exact |
| TC-GA-080 | REQ-GA-097, REQ-GA-098 | page | 1 | sequence A; From 4, To 5; Start, Forward three times, Back once | after Start the drawn graph is version 4's content and the line says 3 steps to version 5; after each Forward the drawn graph equals TR-REPLAY-002's state after entries 1, 2, 3; after Back the state after entry 2 again | exact (content as `content` compares) |
| TC-GA-081 | REQ-GA-099 | page | 1 | sequence A; From 4, To 5 | after Start: Back disabled, Forward enabled; after the third Forward: Forward disabled, Back enabled; both stay in the row | exact |
| TC-GA-082 | REQ-GA-100 | page | 1 | sequence E (version 5: add `var.note`, change `e1`, remove `var.note`, change `step.write`); From 4, To 5 | after entry 1 `var.note` marked added; after 2 `e1` marked changed; after 3 `var.note` drawn and marked removed; after 4 `var.note` not drawn, `step.write` marked changed; at each step no other step or connection carries a mark; the words equal those of the comparison | exact |
| TC-GA-083 | REQ-GA-101 | page | 1 | sequence A; From 4, To 5; Forward to the third step | the line names the description, `a small workflow` and `a checked workflow`; no step or connection carries a mark | exact |
| TC-GA-084 | REQ-GA-102 | page | 1 | sequence A; version 5 shown; playback 4 to 5 run to step 2; End; Back; Start again; Forward twice, then version 3 chosen in the history | after End the mode is playback at step 3, the played graph and the drawn graph are version 5's content, Forward and End disabled, Back enabled; Back gives step 2; Start gives step 0; after Compare End is disabled; after the choice version 3's content, no mark, mode record | exact |
| TC-GA-085 | REQ-GA-103 | page | 1 | sequence B (versions 5, 6, 7); version 5 shown; then version 1 shown | From 4 and To 5 chosen; To offers 5, 6, 7 when From is 4; From offers 1 to 4 when To is 5; on version 1 From = To = 1 and Start disabled | exact |
| TC-GA-086 | REQ-GA-104, REQ-GA-105 | page | 1 | sequence B (2, 1, 3 editor entries); From 4, To 7; Forward to the end | 6 steps: version 5's entries 1, 2, version 6's entry 1, version 7's entries 1, 2, 3; after steps 2, 3 and 6 the line names versions 5, 6 and 7; the list holds three version lines, each above its entries | exact |
| TC-GA-087 | REQ-GA-106 | page | 1 | sequence C (versions 1 to 4 before the record, 5 sequence A's entries, 6 a restore of version 1); From 1, To 6 | 7 steps: jumps to versions 2, 3, 4 named "kept before the record existed", the three entries of version 5, a jump naming version 6 and version 1; after each jump the drawn graph is that version's content | exact |
| TC-GA-088 | REQ-GA-107 | page | 1 | sequence C; From 5, To 6 | 1 step; Forward draws version 6's content (equal to version 1's), Back version 5's | exact |
| TC-GA-089 | REQ-GA-108 | page | 1 | the playback module with `cp2.multi` version 4 and four entries: `change_step` of `z`; `add_step` of `var.in`; `change_step` of `var.in` whose `before` is `{"type": "data", "value": "stale"}`; `change_header` of `categories` | each is refused (not applied); the graph is unchanged after each | exact |
| TC-GA-090 | REQ-GA-109 | page | 1 | sequence B with fault F1 (version 6's record answered with a second entry `change_step` `var.in` from a stale `before`); From 4, To 7 | step 3 applies version 6's entry 1; step 4 is a jump to version 6's content naming version 6, entry 2, `change_step` and `var.in`; version 7's three entries follow; version 7 reached identical; no second jump at version 6 | exact |
| TC-GA-091 | REQ-GA-110, REQ-GA-111 | page | 1 | sequence B, From 4, To 7; then the same with fault F2 (version 6's record answered with no entries) | without fault: versions 5, 6, 7 each said identical; with F2: version 6 said not identical, the next step a jump to version 6's content naming it as differing, then version 7's entries, version 7 identical | exact |
| TC-GA-092 | REQ-GA-112 | page | 1 | sequence B; the fault wrapper answering 500 on route 7; then a fresh page with route 4 for version 6 failing without an answer | each time the replay part names the failure and its reason; Forward disabled; the drawn graph is the one before | exact |
| TC-GA-093 | REQ-GA-113, REQ-GA-114 | page | 1 | sequence D (`cp2.multi` to version 6, a step added and removed again in between); From 3, To 6; Compare | four lines in this order: removed connection `e2` with its ends, added step `var.note` with its type, changed step `step.write` with `toolbox_id: "t3" → "t5"`, the description with old and new text; `var.tmp` not listed | exact |
| TC-GA-094 | REQ-GA-115, REQ-GA-116 | page | 1 | as TC-GA-093 | the drawing is handed version 6's steps and connections plus `e2`; `var.note` carries "added", `e2` "removed", `step.write` "changed"; no other step or connection a mark | exact |
| TC-GA-095 | REQ-GA-116 | browser | 2 | Firefox, sequence D kept on a throw-away files store, From 3, To 6, Compare; light, then dark | the colours of the three marks differ from each other in each theme and each equals a token value of that theme | exact (RGB) |
| TC-GA-096 | REQ-GA-117 | page | 1 | sequence C; From 1, To 6; Compare | the replay part says "Version 1 and version 6 do not differ."; the list is empty; no mark | exact |
| TC-GA-097 (changed) | REQ-GA-118, REQ-GA-222 | browser | 2 | Firefox 1280 × 800; `cp2.multi` with sequence A; history open | the list, Start, Back, Forward, End, Compare, From and To lie inside `[data-area=history-row]` and are visible; no `[data-later=REPLAY]` is in the page | exact |
| TC-GA-098 | REQ-GA-119 | browser | 2 | Firefox 1280 × 800; sequence B; From 4, To 7 | after Forward twice exactly entry 2 of version 5 is highlighted and inside the list's visible box; after Back twice no entry is highlighted | exact |
| TC-GA-099 | REQ-GA-120 | page | 1 | sequence A; From 4, To 5; Start, Forward; `step.write` selected; Back; then sequence E at step 3 with `var.note` selected, Forward | after Forward the left column shows `toolbox_id` `t5`; after Back `t4`; with `var.note` gone it shows "Nothing selected" | exact |
| TC-GA-100 | REQ-GA-121, REQ-GA-122 | browser | 2 | Firefox; sequence B kept on a throw-away files store without a saved arrangement, then with one saved for `var.in`, `step.write`, `var.out`; From 4, To 7, Forward to the end; the same span played twice | every step of version 4 at the same place in every state; `var.note` placed after step 2 without moving another step, at the same place in both plays; with the arrangement the saved places | exact, whole pixels |
| TC-GA-101 | REQ-GA-124 | browser | 2 | Firefox, key presses only | the owner opens the history of `cp2.multi` (sequence A kept), chooses From 4 and To 5, starts, steps forward to the end and back once, presses End (step 3 of 3, playback running, End then disabled) and compares (End disabled in the comparison); each step reached by keys alone | exact |
| TC-GA-102 | REQ-GA-125 | page | 1 | sequence A: a record shown, a playback at step 2, a comparison shown | in each state the replay part holds no control other than Start, Back, Forward, End, Compare, From and To; no entry holds an input, a text area or an editable element | exact |
| TC-GA-103 | REQ-GA-126 | page | 1 | sequence C; the mock's request list cleared after opening; records shown, span 1 to 6 played forward to the end and back to the start, End, Compare 1 and 6 | every request is a GET of route 4, 5, 6 or 7 | exact |
| TC-GA-104 | REQ-GA-127 | page | 1 | `cp2.multi` version 4 on the JS mock, the owner; Edit; one change; Discard (Yes) | while editing Start and Compare are disabled; after Discard both are enabled | exact |
| TC-GA-105 | REQ-GA-128, REQ-GA-108 | contract | 1 | the golden store of TR-REPLAY-004 and the 20 seeded graphs of TR-REPLAY-005 on the real backend; every entry of every record played by `apply_change` and by the page's playback module; plus faults F1 and F2 | 0 entries whose content differs; 0 entries refused by one side only; F1's entry refused by both | 0 differences |
| TC-GA-106 | REQ-GA-129 | contract | 1 | the golden store of TR-REPLAY-004 and the 20 seeded graphs; every ordered pair (earlier, later) of versions of each graph by `derive` and by the page's difference module | 0 pairs whose lists differ (`op`, `target`, `before`, `after`, connections of a removed step, as JSON with sorted keys) | 0 differences |
| TC-GA-107 | REQ-GA-130 | contract | 1 | the 20 seeded graphs of TR-REPLAY-005 (seeds 1 to 20); each played by the page's playback module from version 1 to its last over routes 4, 5, 7 | 0 graphs with a boundary or an end not identical; 0 versions reached neither by a chained record nor by a named jump; the generator's coverage reached | 0 |
| TC-GA-108 | REQ-GA-131 | contract | 2 | the 20 seeded graphs moved by TRANSFER to a throw-away PostgreSQL 16 store and back to a fresh files store | 0 differing steps between source and destination, step by step; 0 differing records of route 7 | 0 differences |
| TC-GA-109 | REQ-GA-132, REQ-GA-094 | browser | 2 | Firefox; a throw-away files store with `cp2.multi`; the owner makes the three changes of TR-REPLAY-006 with their reasons in EDIT's editor and keeps; opens the history; plays 4 to 5 forward to the end and back | 3 of 3 entries in order with `owner`, the time, before, after and reason; the end said identical | exact |
| TC-GA-110 | REQ-GA-133 | browser | 2 | Firefox; sequence D' (sequence D without the description change) kept on a throw-away files store; From 3, To 6, Compare | 3 of 3 differences listed (removed `e2`, added `var.note`, changed `step.write`), each marked with its own word | exact |
| TC-GA-111 | REQ-GA-134 | browser | 2 | Firefox; the store of TC-GA-109 after its walk; route 7 read before; every control of the replay part listed; on a highlighted entry Delete and Backspace pressed, a double click and the context menu tried | 0 controls other than the seven named; no field opens; route 7 gives the same records after (0 differing entries); no request other than GET | 0 |
| TC-GA-112 | REQ-GA-135 | page | 1 | a context graph whose record confirms step `a` (a `confirmed by` line) and not step `b`; `a` selected, Start, Forward until `a` is in the picture; the same with `b`; then a step missing in the picture | `a`: the left column shows `confirmed by <who>` and `at: <when>`; `b`: no such line; the missing step: "Nothing selected." | exact |
| TC-GA-033 (changed) | REQ-GA-222 (its own requirements are VIEW's, in N-5) | browser | 2 | VIEW's protected check as changed by A-402, run on the page with REPLAY's controls | as in N-5's test spec | exact |
| SMOKE-REPLAY-001 | REQ-GA-104 (measured, no bound) | smoke | 1 | the owner's host, the installed release, Firefox, read only | the time to show the record of the graph with the most kept versions and to play its whole history, median of five, written to the deployment record | none (measured) |

## Edge inputs
| Requirement | Edge | Test ID | Expected result |
|---|---|---|---|
| REQ-GA-103 | a version without a predecessor (version 1) | TC-GA-085 | From = To = 1, Start disabled, nothing to play |
| REQ-GA-099, REQ-GA-107 | a span whose only step is a jump | TC-GA-088 | Back disabled at the start, Forward disabled after the one step |
| REQ-GA-094 | a reason of spaces only (the backend keeps `null`) | TC-GA-077 (entry 3 kept so in sequence A) | `no reason given` |
| REQ-GA-091 | a record whose entries come in an order other than their `n` (fault wrapper) | TC-GA-076 | listed in the order of `n` |
| REQ-GA-100, REQ-GA-098 | a removed step, then Back | TC-GA-082 | Back draws the step again, unmarked as before the entry |
| REQ-GA-109 and REQ-GA-110 | a mismatch inside a record and the boundary check of the same version | TC-GA-090 | one jump only; the boundary after the jump is identical |
| REQ-GA-113 and REQ-GA-104 | a step added and removed between the two versions | TC-GA-093 | not listed by the comparison (net difference), though the playback of the span shows both entries |
| REQ-GA-117 | two identical versions, one a restore | TC-GA-096 | "do not differ", no mark |
| REQ-GA-101 | a `change_header` whose `before` is `null` (the field was absent) | TC-GA-105 (seeded graphs) | applied by both sides alike |
| REQ-GA-120 | the selected step removed by the current step | TC-GA-099 | "Nothing selected" |
| REQ-GA-112 | a route failing in the middle of a span | TC-GA-092 | the failure named, no further step offered |

## Statistical checks (M19)
None: every check is exact. The seeded measure (TC-GA-107, HR-010) is deterministic: seeds 1 to 20 fixed (D-699), one run decides.

## Benchmarks and baselines
None (no hard bound, HLS section 3).

## Smoke tests (run in Phase 6, target environment)
SMOKE-REPLAY-001 (above): a measured number for ASM-REPLAY-3, nothing judged, as SMOKE-VIEW-002.

## Validation criteria
| ID | Criterion | How, by whom | Settles |
|---|---|---|---|
| VAL-REPLAY-01 | The owner, looking at a graph he changed some days before, says from the record alone who changed what and why in its last version, and plays back how it came about from its first version | the owner, in Validate of G-V5 (parked, D-386); descriptive (one user); notes where the record or its words fell short | ASM-REPLAY-1, ASM-REPLAY-3; OC-2, OC-4 |

## Scenarios
<!-- one block per check, in plain language, approved before the check is built -->

### TC-GA-076 – The entries of the shown version, with who, when and from where
- Verifies: REQ-GA-091, REQ-GA-092
- Given: the page on the JS mock; `cp2.multi` with its four versions and a fifth that the owner kept from version 4 with three changes (sequence A); the history open
- When: the owner shows version 5, then version 4
- Then: for version 5 the replay part lists the three changes in their order, under one line that names the owner, the time of version 5 written as the status bar writes times, and "from version 4"
- And: for version 4, which was kept before the record existed, no change is listed

### TC-GA-077 – What each change did and why
- Verifies: REQ-GA-093, REQ-GA-094
- Given: as TC-GA-076, version 5 shown
- When: the list is read
- Then: the first change reads "changed step step.write: toolbox_id: "t4" → "t5"" with its reason "fix the tool"
- And: the second reads "removed connection e2: step.write → var.out" and the third "changed the description: "a small workflow" → "a checked workflow"", each with "no reason given"

### TC-GA-078 – How a version came about, in words
- Verifies: REQ-GA-095
- Given: the page on the JS mock; `cp2.multi` with a fifth version saved without a list of changes (derived), a sixth that restores version 1, and a seventh kept with a list of one change (sequence K)
- When: the owner shows versions 4, 5, 6 and 7 one after the other
- Then: version 5 says its changes were worked out from the difference of the two versions, version 6 says it restores version 1, version 4 says it was kept before the record of changes existed
- And: version 7, kept through the editor, carries none of these words

### TC-GA-079 – The record stays text in the browser
- Verifies: REQ-GA-096
- Given: Firefox on a throw-away store; a version of `cp2.multi` kept with one change whose reason and new value are the hostile text `<img src=x onerror=alert(1)> "quoted" & more`; a listener for dialogs
- When: the owner shows that version and plays its change
- Then: the text appears exactly as written in the list and in the playback line
- And: no image, script or bold element appears and no dialog opens

### TC-GA-080 – A playback starts at the start version and steps both ways
- Verifies: REQ-GA-097, REQ-GA-098
- Given: sequence A; From 4 and To 5 chosen
- When: the owner starts, steps forward three times and back once
- Then: at the start the picture is version 4 and the line says 3 steps lead to version 5
- And: after each step forward the picture is the graph after that change, as the backend would play it; after the step back it is the graph after change 2 again

### TC-GA-081 – No step beyond the ends
- Verifies: REQ-GA-099
- Given: sequence A; From 4 and To 5
- When: the owner starts and steps forward to the end
- Then: at the start Back is disabled and Forward enabled; at the end Forward is disabled and Back enabled
- And: both buttons stay in their place in the row

### TC-GA-082 – The changed part is marked, a removed one stays one step
- Verifies: REQ-GA-100
- Given: sequence E: version 5 adds the step `var.note`, gives the connection `e1` the role `order`, removes `var.note` again and changes the tool of `step.write`
- When: the owner steps through the four changes
- Then: `var.note` is marked added, then `e1` changed, then `var.note` is still drawn and marked removed, then it is gone and `step.write` is marked changed
- And: at every step nothing else carries a mark, and the words are those of the comparison

### TC-GA-083 – A change of the description is named in the line
- Verifies: REQ-GA-101
- Given: sequence A; From 4 and To 5
- When: the owner steps to the third change, the new description
- Then: the playback line names the description with "a small workflow" before and "a checked workflow" after
- And: no step or connection is marked

### TC-GA-084 – Leaving a playback
- Verifies: REQ-GA-102
- Given: sequence A; version 5 shown
- When: the owner plays 4 to 5 up to step 2 and presses End
- Then: the playback is still running, at its last step (step 3 of 3); the played graph and the picture are version 5's content; Forward and End are disabled and Back is enabled
- When: the owner steps back once, then starts again
- Then: the step is 2, and after Start it is 0
- When: the owner steps forward twice and then chooses version 3 in the history
- Then: the picture is version 3, with no mark, and no playback is running
- And: after a Compare (in a playback at step 2) End is disabled

### TC-GA-085 – Choosing a span
- Verifies: REQ-GA-103
- Given: sequence B (versions 5, 6 and 7 kept after the four seeded ones); version 5 shown
- When: the owner looks at From and To, then shows version 1
- Then: From 4 and To 5 are chosen; To offers only versions later than From, From only versions earlier than To
- And: on version 1 From and To are both 1 and Start is disabled

### TC-GA-086 – The records of a span chained, each version named
- Verifies: REQ-GA-104, REQ-GA-105
- Given: sequence B: versions 5, 6 and 7 kept with 2, 1 and 3 changes
- When: the owner plays 4 to 7 to the end
- Then: there are 6 steps: the changes of version 5, then 6, then 7, each in its order
- And: after steps 2, 3 and 6 the line names versions 5, 6 and 7, and the list shows three version lines, each above its changes

### TC-GA-087 – A version before the record and a restore are named jumps
- Verifies: REQ-GA-106
- Given: sequence C: versions 1 to 4 kept before the record, version 5 with three changes, version 6 a restore of version 1
- When: the owner plays 1 to 6 to the end
- Then: steps 1 to 3 are jumps to versions 2, 3 and 4, each named as kept before the record existed; the three changes of version 5 follow; the last step is a jump that names version 6 restoring version 1
- And: after each jump the picture is exactly that kept version

### TC-GA-088 – A jump is one step, both ways
- Verifies: REQ-GA-107
- Given: sequence C; From 5 and To 6
- When: the owner starts, steps forward and back
- Then: the span has one step; forward shows version 6 (the content of version 1), back shows version 5 again

### TC-GA-089 – A change is applied only where it fits
- Verifies: REQ-GA-108
- Given: the playback module with version 4 of `cp2.multi`
- When: it is given a change of the missing step `z`, an addition of the existing `var.in`, a change of `var.in` whose value before is not the stored one, and a change of `categories`, which a workflow graph does not have
- Then: none of the four is applied and the graph stays as it was after each

### TC-GA-090 – A change that does not fit is named and the span goes on
- Verifies: REQ-GA-109
- Given: sequence B, with version 6's record answered with a second change of `var.in` whose value before is wrong (fault F1)
- When: the owner plays 4 to 7
- Then: after the first change of version 6 the next step is a jump to version 6 as kept, naming version 6, change 2, `change_step` and `var.in`
- And: the three changes of version 7 follow, version 7 is reached identical, and version 6 gets no second jump

### TC-GA-091 – Each version checked, a differing one named
- Verifies: REQ-GA-110, REQ-GA-111
- Given: sequence B; then the same with version 6's record answered with no changes (fault F2), though version 6 changed the description
- When: the owner plays 4 to 7 each time
- Then: on the correct record versions 5, 6 and 7 are each said identical
- And: with F2 version 6 is said not identical, the next step is a jump to version 6 as kept, named as differing, and version 7 is reached identical after its changes

### TC-GA-092 – A route that fails is said
- Verifies: REQ-GA-112
- Given: sequence B; the record route answering an error 500; then, on a fresh page, the version route giving no answer for version 6
- When: the owner shows the record and starts the span 4 to 7
- Then: each time the replay part says the record was not loaded and why
- And: Forward is disabled and the picture is the one shown before

### TC-GA-093 – The comparison lists the net difference with old and new content
- Verifies: REQ-GA-113, REQ-GA-114
- Given: sequence D: from version 3 to version 6 of `cp2.multi` a step `var.note` was added, the connection `e2` removed, the tool of `step.write` changed and the description changed; a step `var.tmp` was added in version 5 and removed in version 6
- When: the owner compares 3 and 6
- Then: four lines in this order: the removed connection `e2` with its ends, the added step `var.note` with its type, the changed tool of `step.write` with "t3" and "t5", and the description with its old and new text
- And: `var.tmp` is not listed

### TC-GA-094 – Both versions in one picture, three marks with words
- Verifies: REQ-GA-115, REQ-GA-116
- Given: as TC-GA-093
- When: the comparison is shown
- Then: the picture holds every step and connection of version 6 and the removed `e2`
- And: `var.note` carries "added", `e2` "removed", `step.write` "changed", and nothing else carries a mark

### TC-GA-095 – The three marks have their own colours
- Verifies: REQ-GA-116
- Given: Firefox; sequence D kept on a throw-away store; versions 3 and 6 compared; light, then dark
- When: the colours of the three marks are read
- Then: in each theme the three colours differ from each other and each is one of the theme's token values

### TC-GA-096 – Two identical versions do not differ
- Verifies: REQ-GA-117
- Given: sequence C (version 6 restores version 1)
- When: the owner compares 1 and 6
- Then: the replay part says "Version 1 and version 6 do not differ."
- And: the list is empty and nothing is marked

### TC-GA-097 (changed) – The list and the controls in the replay part, no REPLAY line
- Verifies: REQ-GA-118, REQ-GA-222 (replaces REQ-GA-123)
- Given: Firefox at 1280 × 800; `cp2.multi` with sequence A; the history open
- When: the page is inspected
- Then: the list, Start, Back, Forward, End, Compare and the From and To choices are inside the history and replay row and visible
- And: no REPLAY line is in the page (changed by A-402; and VIEW's TC-GA-033 as changed passes)

### TC-GA-098 – The current step highlighted and in view
- Verifies: REQ-GA-119
- Given: Firefox at 1280 × 800; sequence B; From 4 and To 7
- When: the owner steps forward twice, then back twice
- Then: after two steps exactly change 2 of version 5 is highlighted and visible in the list
- And: after stepping back to the start no change is highlighted

### TC-GA-099 – The left column follows the picture
- Verifies: REQ-GA-120
- Given: sequence A; From 4 and To 5; started and stepped once; `step.write` selected
- When: the owner steps back; then, in sequence E at step 3 with `var.note` selected, steps forward
- Then: after the change the left column shows tool "t5", after the step back "t4"
- And: when `var.note` is gone the column says "Nothing selected"

### TC-GA-100 – Steps keep their places through a span
- Verifies: REQ-GA-121, REQ-GA-122
- Given: Firefox; sequence B kept on a throw-away store, first without a saved arrangement, then with saved places for `var.in`, `step.write`, `var.out`
- When: the owner plays 4 to 7 to the end, twice
- Then: every step of version 4 keeps one place in every state; `var.note`, added at step 2, gets a place without moving any other step, and the same place both times
- And: with the saved arrangement the steps stand at the saved places

### TC-GA-101 – Playback and comparison by keyboard
- Verifies: REQ-GA-124
- Given: Firefox; key presses only; `cp2.multi` with sequence A kept
- When: the owner opens its history, chooses From 4 and To 5, starts, steps to the end and back once, presses End and compares
- Then: each step is reached by keys alone and does what it does by mouse

### TC-GA-102 – No control alters a change
- Verifies: REQ-GA-125
- Given: sequence A
- When: the replay part is read with a record shown, with a playback at step 2, and with a comparison shown
- Then: in each state its only controls are Start, Back, Forward, End, Compare, From and To
- And: no change in the list can be edited

### TC-GA-103 – The replay part only reads
- Verifies: REQ-GA-126
- Given: sequence C; the mock's list of requests emptied after the graph is open
- When: the owner shows the records, plays 1 to 6 to the end and back to the start, presses End and compares 1 and 6
- Then: every request sent is a read of the graph, its versions, its arrangement or its record

### TC-GA-104 – No playback while editing
- Verifies: REQ-GA-127
- Given: `cp2.multi` version 4 on the JS mock, the owner
- When: the owner chooses Edit, makes one change, then discards it
- Then: while editing Start and Compare are disabled
- And: after Discard both are enabled again

### TC-GA-105 – The page plays back as the backend does
- Verifies: REQ-GA-128, REQ-GA-108
- Given: the golden store and the 20 seeded graphs on the real backend; the backend's `apply_change` in Python and the page's playback module under Node
- When: every change of every record is played by both, one at a time, from the version it started on
- Then: after every change both give the same graph, or both refuse it
- And: the faulty change of F1 is refused by both

### TC-GA-106 – The page's difference is the backend's
- Verifies: REQ-GA-129
- Given: the golden store and the 20 seeded graphs; the backend's `derive` and the page's difference module
- When: every earlier and later version of each graph is compared by both
- Then: both give the same list of changes in the same order for every pair

### TC-GA-107 – Every version explained, seeded sequences
- Verifies: REQ-GA-130
- Given: 20 graphs made by the seeded generator (seeds 1 to 20) through the editor's save on the real backend, each with 2 to 10 kept versions of 1 to 8 changes, with restores, description changes, derived saves and a first version from before the record
- When: the page's playback module plays each graph from its first version to its last
- Then: every version boundary and every end is identical to its kept version
- And: every version is reached by its chained record or by a named jump; the generator reached its coverage (TR-REPLAY-005)

### TC-GA-108 – The same playback after a move
- Verifies: REQ-GA-131
- Given: the 20 seeded graphs on a files store; a throw-away PostgreSQL store
- When: TRANSFER moves them to PostgreSQL and back to a fresh files store, and the page's playback module plays each graph at the source and at the destination
- Then: the steps are the same, one by one, at both places
- And: the records of every graph are the same at both places

### TC-GA-109 – AC-1: three changes with reasons, played back to the kept version
- Verifies: REQ-GA-132, REQ-GA-094
- Given: Firefox on a throw-away store with `cp2.multi` at version 4; the owner logged in
- When: the owner makes three changes with reasons in the editor and keeps, opens the history, reads the three changes and plays 4 to 5 to the end and back
- Then: the three changes are listed in order, each with the owner, the time, before, after and its reason
- And: the end of the playback is said identical to version 5

### TC-GA-110 – AC-2: two versions compared
- Verifies: REQ-GA-133
- Given: Firefox; a prepared graph whose versions 3 and 6 differ by one added step, one removed connection and one changed field (sequence D')
- When: the owner compares versions 3 and 6
- Then: the three differences are listed, and each is marked in the picture with its own kind and word

### TC-GA-111 – AC-3: no way to alter or delete a change
- Verifies: REQ-GA-134
- Given: the store of TC-GA-109 after its walk; the record read through the backend before
- When: every control of the replay part is listed, and on a highlighted change the owner presses Delete and Backspace, double-clicks and opens the context menu
- Then: no control other than the seven of the replay part exists, and no field opens
- And: the record reads the same afterwards and only reads were sent

### TC-GA-112 – The confirmed-by line stays in a playback
- Verifies: REQ-GA-135
- Given: a context graph whose record of changes tells who removed the proposed mark of step `a` and when, and none for step `b`; step `a` selected, so the line is shown
- When: the owner starts a playback and steps forward until `a` is in the picture; then the same for `b`; then a step that the picture does not have
- Then: with `a` in the picture the left column shows the line "confirmed by" and the time, as before the playback
- And: `b` shows no such line; the step missing in the picture shows "Nothing selected."
- Level: a JS test in `tests/js/` (unprotected), `tests/js/replay_confirmed_line.test.mjs`; no protected acceptance test is proposed

### TC-GA-033 (changed) – The whole frame, areas of later subgoals empty (VIEW's, as A-402 changed it)
- Verifies: REQ-GA-222 (and, in N-5, its own requirements of VIEW)
- Given: VIEW's protected check, as written in N-5's test spec
- When: it runs on the page with REPLAY's controls in the replay part
- Then: it passes as changed by A-402 (D-695 reversed)

### SMOKE-REPLAY-001 – How long showing and playing a record takes
- Verifies: REQ-GA-104 (measured, no bound)
- Given: the owner's host, the installed release, Firefox, read only; the graph of the live store with the most kept versions
- When: its history is opened, its last version's record shown and its whole span from the first version to the last played to the end, five times (page reloaded in between)
- Then: the median and the spread of the five times are written to the deployment record
- And: nothing is judged; a store with no graph of two or more versions is reported as "cannot run"
