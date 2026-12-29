# Requirements: G-V4.REPLAY (low level, new items)

**Top-level spec:** `specs/mia/goals/G-V4.REPLAY/top-level-spec.md` (FR-76 to FR-81, NFR-20)   **High-level spec:** `specs/mia/goals/G-V4.REPLAY/high-level-spec.md` (HR-001 to HR-012, approved by the owner, `c717dae4`)   **Status:** Approved (2026-11-29, written by the agent for Plan step 1b); the Status lines are the owner's to set

<!-- The requirements this subgoal adds; all on N-5's page (D-691: no backend part, no interface change, no REQ-API).
     Basis: IF-104 v2 routes 4, 5, 7 and v3's `change_header` entry with its play-back rule (A-210, A-213, D-612, D-682), read from `goal/v4.edit`
     until EDIT's merge; `apply_change` and `derive` of `graph_api_v2.py` as the reference (D-691); prototype round 02 CP11, CP12 (`prototype/g-v4`
     at `4e9b9777`: `change-log.js`, `replay.js`, `compare.js`; reuse map R4, R6); decisions D-690 to D-699, D-371, D-425, D-677.
     Where they go at the merge: every group into N-5 (`specs/mia/nodes/N-5-graph-app/requirements.md`).
     Requirements in force that stay as they are: REQ-GA-013 and its protected TC-GA-033 (D-695); REQ-GA-029 (stored text stays text; REQ-GA-096
     extends it to the record); REQ-GA-038 to 040 (the history list, an earlier version, previous and next; REPLAY works beside them);
     REQ-GA-043 as changed by EDIT (the page writes only on Keep and Restore; REQ-GA-126 holds the replay part to reads); REQ-GA-045 (another
     failure is said); REQ-GA-015, 016 (tokens, light and dark: they cover the new controls without a change).
     Requirements in force REPLAY reads unchanged: REQ-API-037 to 042, 051, REQ-RTB-011 (VIEW), REQ-API-077, 078, REQ-GA-065 (EDIT), REQ-SLY-030 (TRANSFER). -->

## Terms
| Term | Meaning |
|---|---|
| record | one item of route 7 `changes` of IF-104 v2: `{"version", "kind", "from_version", "author", "time", "entries"}`; one per kept version, `kind` one of `editor`, `derived`, `restore`, `before_the_record` |
| entry | one item of a record's `entries`: `{"n", "op", "target", "before", "after", "reason"}` (IF-104 v2 "Entries", v3 `change_header`) |
| kept version | a version of a graph as route 4 `read_graph` with `?version=` gives it |
| content | what two graphs are compared by: the description, the header fields of the graph's kind, the steps with their `data` and the connections with their ends and `data`, regardless of order (as `content` of `graph_api_v2.py`, REQ-API-033) |
| identical | two graphs whose content is the same |
| span | the versions from a start version to a later end version of one graph, both kept versions |
| playback | the walk through a span, one step at a time, from the start version's content to the end version |
| played graph | the graph the playback holds at its current step |
| step of a playback | one entry applied, or one jump |
| version boundary | the point of a playback where the entries of one version's record are all applied, or its jump is made |
| jump | a step of a playback that replaces the played graph by the content of a kept version: for a record of kind `restore` or `before_the_record` (D-692), or after a mismatch (D-697) |
| mismatch | an entry that does not fit the played graph (HR-001), or a played graph not identical to its kept version at a version boundary (HR-003) |
| fits | an entry fits a graph when `apply_change` of `graph_api_v2.py` applies it without refusing: its `before` equals the stored value (`null` for an addition), its target exists for a change or removal and does not exist for an addition; a `change_header` only for `description` or a header field of the graph's kind (A-213) |
| comparison | the list and the picture of what differs between two kept versions |
| difference | the entries `derive` of `graph_api_v2.py` gives from the earlier version's content to the later one's, in its order |
| replay part | the part of VIEW's history and replay row (REQ-GA-012) that holds `[data-later=REPLAY]` |

## Groups
| Order | Group | What it covers | Review | Requirements |
|---|---|---|---|---|
| 1 | CL | The change list: every entry of a version with who, when, what, before and after, start version, reason; the kind of record named; shown as text (HR-006, HR-007, OC-2) | discuss – what the owner reads for every version | REQ-GA-091, REQ-GA-092, REQ-GA-093, REQ-GA-094, REQ-GA-095, REQ-GA-096 |
| 2 | PB | Playback, step by step: start, forward and back, the ends, the mark of the changed part, a header change, leaving the playback (HR-001, HR-009, OC-1) | discuss – the controls and what the picture does | REQ-GA-097, REQ-GA-098, REQ-GA-099, REQ-GA-100, REQ-GA-101, REQ-GA-102 |
| 3 | SJ | Span and jumps: choosing a span, the records chained, each boundary marked, a restore or a version before the record as a named jump (HR-002, D-692, OC-1, OC-4) | discuss – how the owner chooses a span and what a jump looks like | REQ-GA-103, REQ-GA-104, REQ-GA-105, REQ-GA-106, REQ-GA-107 |
| 4 | BC | The check against the kept versions: the fit of an entry, each boundary and the end compared, a mismatch named and the span continued, a route that fails (HR-001, HR-003, D-697, OC-1, OC-4) | discuss – the words the owner sees when the record and the version disagree | REQ-GA-108, REQ-GA-109, REQ-GA-110, REQ-GA-111, REQ-GA-112 |
| 5 | CM | The comparison of two versions: the net difference listed with old and new content, both versions in one picture, three marks with words, no difference said (HR-004, OC-3) | discuss – list and marks are what the owner sees | REQ-GA-113, REQ-GA-114, REQ-GA-115, REQ-GA-116, REQ-GA-117 |
| 6 | LY | Layout: the list and the controls in the replay part, the current entry highlighted, the left column, places of steps kept, the `data-later` line, keyboard (HR-009, D-695, D-696, D-698) | discuss – layout and interaction | REQ-GA-118, REQ-GA-119, REQ-GA-120, REQ-GA-121, REQ-GA-122, REQ-GA-123, REQ-GA-124, REQ-GA-135 |
| 7 | RO | Nothing alters the record: no control that changes or deletes an entry, reads only, no playback while editing (HR-008, OC-5) | accept – the page offers less, nothing new to see | REQ-GA-125, REQ-GA-126, REQ-GA-127 |
| 8 | CC | The contract check and the measures run under Node: playback and difference equal the backend on the golden store, the seeded sequences, playback after a move (HR-005, HR-010, HR-012) | accept – internal checks; their numbers are the approved HLS measures | REQ-GA-128, REQ-GA-129, REQ-GA-130, REQ-GA-131 |
| 9 | AC | End to end in Firefox: AC-1 to AC-3 (HR-011) | accept – the approved acceptance scenarios, walked as the HLS says | REQ-GA-132, REQ-GA-133, REQ-GA-134 |

## Group CL – the change list

### REQ-GA-091 – The entries of the shown version
- Level: low   Subject: GraphApp
- Group: CL
- Text: While the history of a graph is open, the Graph app shall list in the replay part every entry of the shown version's record, in the order of its `n`.
- Rationale: refines HR-006 and FR-76; the list follows the version shown through the history list, previous and next (REQ-GA-039, 040), so no extra control is needed (D-700); round 02 `explain` (CP11)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the IF-104 v3 JS mock, `cp2.multi` kept as version 5 with three editor entries: the history opened and version 5 shown, the replay part lists entries 1, 2, 3 in that order; showing version 4 (a record of kind `before_the_record`) lists no entry (exact)
- Verified by: TC-GA-076
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-006, round 02 `change-log.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-092 – Who, when and from which version
- Level: low   Subject: GraphApp
- Group: CL
- Text: The Graph app shall show above a record's entries the account and time of its version and the version it started from.
- Rationale: refines HR-006 and FR-76; entries carry no account or time of their own, so every entry of a version shows its version's (ASM-REPLAY-1, D-690); one line above the list says it once instead of repeating it per entry
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: version 5 of `cp2.multi` kept by `owner` at time T from version 4: the line names `owner`, T as the status bar writes times (REQ-GA-017) and "from version 4" (exact)
- Verified by: TC-GA-076
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-006, ASM of D-690); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-093 – What an entry did
- Level: low   Subject: GraphApp
- Group: CL
- Text: The Graph app shall show each entry with its operation in words, its target, and its value before and after.
- Rationale: refines HR-006 and FR-76; for a changed step or connection only the fields that differ are shown as "field: before → after" (round 02 `describeChange`), an added part shows its value after, a removed part its value before, a removed step also the number of connections it took with it; `change_header` names its field (A-210)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: entries `change_step` of `a` (`toolbox_id` from `x.one` to `x.two`), `remove_connection` `e1` (`a` → `b`) and `change_header` `description` (old text → new text) read "changed step a: toolbox_id: "x.one" → "x.two"", "removed connection e1: a → b" and "changed the description: "old" → "new"" (exact)
- Verified by: TC-GA-077
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-006, round 02 `describeChange`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-094 – The reason, or that there is none
- Level: low   Subject: GraphApp
- Group: CL
- Text: The Graph app shall show each entry's reason with it, or the words "no reason given" when its reason is empty.
- Rationale: refines HR-006 and FR-77; a reason is optional (D-371); a derived record has none by construction (`derive` writes `reason: null`)
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: version 5 with entry 1 reason "fix the tool" and entry 2 without: entry 1 shows "fix the tool", entry 2 shows "no reason given" (exact)
- Verified by: TC-GA-077, TC-GA-109
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-006, FR-77); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-095 – The kind of record in words
- Level: low   Subject: GraphApp
- Group: CL
- Text: The Graph app shall name in the line above a record's entries how the version came about when the record is not of kind `editor`.
- Rationale: refines HR-006; the words: `derived` "the entries were worked out from the difference of the two versions"; `restore` "restores version r" (r the entry's target); `before_the_record` "kept before the record of changes existed" (REQ-API-042); an `editor` record needs no words
- Parent: HR-006
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock a derived save (no `changes` sent), a restore of version 1 and a seeded version each show their words above; an editor record shows none of the three (exact)
- Verified by: TC-GA-078
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-006, REQ-API-042, round 02 `explain`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-096 – The record is text
- Level: low   Subject: GraphApp
- Group: CL
- Text: The Graph app shall show every reason, value, name and field of a record as plain text and never as markup, a link or code it runs.
- Rationale: refines HR-007; TLS 3.5 ("shown as text only"); a reason is typed by the owner, a value may come from an imported graph; the same rule as REQ-GA-029 for the picture
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: an entry with the reason `<img src=x onerror=alert(1)> "quoted" & more` and that text as a changed field's value shows it as that text in the list and in the playback line; no image element exists and no dialog opens (exact)
- Verified by: TC-GA-079
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-007, REQ-GA-029); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group PB – playback, step by step

### REQ-GA-097 – A playback starts at the start version
- Level: low   Subject: GraphApp
- Group: PB
- Text: When the owner starts a playback of a span, the Graph app shall draw the content of its start version and say how many steps lead to its end version.
- Rationale: refines HR-002 and FR-78; the playback line says e.g. "Version 2, the start: 5 steps to version 5" (round 02 `playbackState`); the span is chosen by REQ-GA-103
- Parent: HR-002, FR-78
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 4 to 5 of `cp2.multi` with three entries in version 5: the picture is identical to version 4 and the line says 3 steps to version 5 (exact)
- Verified by: TC-GA-080
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-002, round 02 `replay.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-098 – Forward and back one step
- Level: low   Subject: GraphApp
- Group: PB
- Text: When the owner chooses Forward or Back during a playback, the Graph app shall draw the played graph one step later or earlier.
- Rationale: refines FR-78 ("steps forward and back one change at a time, the picture follows"); a step is one entry or one jump (Terms); Back after Forward gives the earlier state exactly, not a replay from the start that could differ
- Parent: FR-78
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 4 to 5 with three entries: Forward three times draws after each the graph `apply_change` gives after entries 1, 2, 3; Back once then draws the graph after entry 2 again (identical, exact)
- Verified by: TC-GA-080
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: FR-78, round 02 `states`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-099 – No step beyond the ends
- Level: low   Subject: GraphApp
- Group: PB
- Text: The Graph app shall offer no Back at the start of a playback and no Forward at its end.
- Rationale: refines FR-78; as REQ-GA-040 for versions; the controls stay in place, disabled, so the row does not jump (round 02 `playbackState`)
- Parent: FR-78
- Priority: Must
- Verification method: Test
- Acceptance criterion: at the start Back is disabled and Forward enabled; after the last step Forward is disabled and Back enabled (exact)
- Verified by: TC-GA-081
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: FR-78, REQ-GA-040); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-100 – The changed part is marked
- Level: low   Subject: GraphApp
- Group: PB
- Text: When a playback step applies an entry to a step or a connection, the Graph app shall mark that step or connection in the picture with the kind of change.
- Rationale: refines FR-78 ("the changed step is marked") and OC-1 ("the changed step or connection"); the kinds are added, removed and changed, with the marks and words of the comparison (REQ-GA-116); a removed step or connection stays drawn, marked removed, until the next step (D-702), so the owner sees what went
- Parent: FR-78
- Priority: Must
- Verification method: Test
- Acceptance criterion: after an `add_step` entry the new step carries the mark added; after `change_connection` the connection carries changed; after `remove_step` the removed step is drawn with the mark removed and is gone after the next Forward; no other step or connection carries a mark (exact)
- Verified by: TC-GA-082
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: FR-78, OC-1, round 02 CP12); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-101 – A header change is named
- Level: low   Subject: GraphApp
- Group: PB
- Text: When a playback step applies a `change_header` entry, the Graph app shall name its field with the value before and after in the playback line.
- Rationale: refines HR-001 and FR-78; a description or header field has no place in the picture to mark (A-210, D-612); the line uses the words of REQ-GA-093
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: a span whose last entry is `change_header` `description` from "old" to "new": at that step the line names the description, "old" and "new", and no step or connection carries a mark (exact)
- Verified by: TC-GA-083
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-001, A-210); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-102 – The end of a playback, and leaving it
- Level: low   Subject: GraphApp
- Group: PB
- Text: When the owner presses End in a playback, the Graph app shall go to the last step of the playback and keep the playback running, and shall offer End only while a playback runs and is not at its last step; when the owner shows another version, or starts another playback or a comparison, the Graph app shall end the playback and draw the version shown, or the new picture.
- Rationale: refines HR-009; a playback is a look at the record and leaves nothing behind (HR-008); the status bar named the shown version throughout (REQ-GA-017); D-848 (FB-016): End is "go to the last step", so the owner can step back from it with Back (REQ-GA-099); at the last step End is disabled like Forward, and in a comparison or with no playback it is disabled (the owner's answer, D-848); there is no control to end a playback without showing another version (a Stop is noted for a later goal), and the seven controls stay
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: version 5 shown, playback 4 to 5 (three steps) run to step 2, End: the mode stays playback at step 3, the played graph is identical to version 5, Forward and End are disabled and Back enabled; Back once gives step 2; Start again after End begins at step 0; in a comparison End is disabled; a playback ended by choosing version 3 in the history draws version 3 with no mark and no playback running (exact)
- Verified by: TC-GA-084
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-009, HR-008); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); A-252 (D-848, FB-016): End goes to the last step and stays in the playback (title, text, rationale and criterion changed); approved by the owner 2026-12-02 (D-848)

## Group SJ – span and jumps

### REQ-GA-103 – Choosing a span
- Level: low   Subject: GraphApp
- Group: SJ
- Text: The Graph app shall let the owner choose a span's start version and a later end version among the graph's versions, starting with the shown version's own record.
- Rationale: refines HR-002 (D-692: any span, earlier to later); one pair of choices From and To serves the playback and the comparison (D-701); starting with the shown version (From its `from_version`, To the shown version) makes the shortest span the default; a version without a predecessor gives From = To = 1 and nothing to play
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: version 5 shown: From 4 and To 5 are chosen; the To choice offers only versions later than From and the From choice only versions earlier than To (exact)
- Verified by: TC-GA-085
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-002, D-692); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-104 – The records of a span chained
- Level: low   Subject: GraphApp
- Group: SJ
- Text: The Graph app shall play back a span as the records of every version after its start version up to its end version, in version order.
- Rationale: refines HR-002 and NFR-20; the record of version v follows the version before it (ASM-REPLAY-2); a single version's record is the shortest span (D-692)
- Parent: HR-002, NFR-20
- Priority: Must
- Verification method: Test
- Acceptance criterion: versions 5, 6, 7 kept with 2, 1, 3 editor entries: the span 4 to 7 has 6 steps, the entries of version 5, then 6, then 7, each in the order of its `n` (exact)
- Verified by: TC-GA-086
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-002, D-692); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-105 – Each version boundary marked
- Level: low   Subject: GraphApp
- Group: SJ
- Text: When a playback reaches a version boundary, the Graph app shall name that version in the playback line and in the list of entries.
- Rationale: refines HR-002; the list shows the records of the span one after the other, each headed by its version's line (REQ-GA-092, 095); the line says e.g. "Version 6 reached (identical)" with the result of REQ-GA-110
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 4 to 7 as in REQ-GA-104: after steps 2, 3 and 6 the line names versions 5, 6 and 7; the list holds three version lines, each above that version's entries (exact)
- Verified by: TC-GA-086
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-002, D-692); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-106 – A restore or a version before the record is a named jump
- Level: low   Subject: GraphApp
- Group: SJ
- Text: When a playback reaches a record of kind `restore` or `before_the_record`, the Graph app shall replace the played graph by that version's content as one jump named with its kind and versions.
- Rationale: refines HR-002 (D-692); a `restore` entry is not one `apply_change` plays (IF-104 v2: it names the restored version), and a version before the record has no entries; the jump keeps the span without a gap and is shown, never hidden. Words: "Jump: version 6 restores version 1"; "Jump: version 2 was kept before the record existed"
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 1 to 6 of `cp2.multi` (versions 1 to 4 seeded before the record, 5 an editor record, 6 a restore of version 1): steps 1 to 3 are jumps to versions 2, 3, 4 named "kept before the record existed", the entries of version 5 follow, the last step is a jump naming version 6 and version 1; the played graph after each jump is identical to that version (exact)
- Verified by: TC-GA-087
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-002, D-692); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-107 – A jump is one step
- Level: low   Subject: GraphApp
- Group: SJ
- Text: The Graph app shall treat a jump as one step of the playback, forward and back.
- Rationale: refines HR-002; Back over a jump gives the played graph before it again; the step count of REQ-GA-097 includes the jumps
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 5 to 6 (version 6 a restore): 1 step; Forward draws version 6's content, Back draws version 5's again (identical, exact)
- Verified by: TC-GA-088
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-002); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group BC – the check against the kept versions

### REQ-GA-108 – An entry is applied only where it fits
- Level: low   Subject: GraphApp
- Group: BC
- Text: The Graph app shall apply an entry in a playback only when it fits the played graph.
- Rationale: refines HR-001 (D-691): the page must not play back a history the backend would refuse; "fits" is defined in the Terms as `apply_change` decides, `change_header` as A-213 says; REQ-GA-128 holds the page to it
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: on a graph without step `z` a `change_step` of `z`, an `add_step` of an existing step, a `change_step` whose `before` differs from the stored data, and a `change_header` of `categories` on a workflow graph are each not applied (exact)
- Verified by: TC-GA-089, TC-GA-105
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-001, A-213); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-109 – An entry that does not fit is named
- Level: low   Subject: GraphApp
- Group: BC
- Text: If an entry does not fit the played graph, then the Graph app shall name the version and the entry, and continue from that version's content as a named jump.
- Rationale: refines HR-003 (D-697): the mismatch is visible, never smoothed over, and the rest of the span is still explained; the jump skips the rest of that record. Words: "Entry 2 of version 6 (change_step a) does not fit; going on from version 6 as kept"
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a record of version 6 whose entry 2 has a stale `before` (a fault put into the mock's record): the step after entry 1 is a jump to version 6's content naming version 6, entry 2 and its operation and target; the entries of version 7 follow (exact)
- Verified by: TC-GA-090
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-003, D-697); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-110 – Each boundary and the end checked
- Level: low   Subject: GraphApp
- Group: BC
- Text: When a playback reaches a version boundary, the Graph app shall say whether the played graph is identical to that kept version.
- Rationale: refines HR-003 and FR-78 (D-691: "says so if they differ"); the end of a span is its last boundary; identical is defined in the Terms (description and header fields included); an identical boundary is said too, so the owner sees it was checked
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 4 to 7 of a correct record: at versions 5, 6 and 7 the line says identical; a record of version 6 whose entries leave the description unchanged while version 6 changed it (a fault put into the mock's record): at version 6 the line says not identical (exact)
- Verified by: TC-GA-091
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-003, D-691); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-111 – A boundary that differs is named and the span goes on
- Level: low   Subject: GraphApp
- Group: BC
- Text: If the played graph at a version boundary is not identical to that kept version, then the Graph app shall continue from that version's content as a jump named with the version.
- Rationale: refines HR-003 (D-697); the rest of the span is explained from what was really kept; the jump is one more step (REQ-GA-107)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the faulty version 6 of REQ-GA-110: the next step is a jump to version 6's content naming version 6 as differing; the played graph after it is identical to version 6; the entries of version 7 follow and version 7 is reached identical (exact)
- Verified by: TC-GA-091
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-003, D-697); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-112 – A route that fails
- Level: low   Subject: GraphApp
- Group: BC
- Text: If route 4, 5 or 7 fails during a playback or comparison, then the Graph app shall say in the replay part that the record was not loaded, with the reason.
- Rationale: refines HR-003; an unhappy path (fails: IF-104 answers an error or nothing): a playback with a missing version would end in a false mismatch; as REQ-GA-045 for opening a graph; the picture shown before stays and no playback step is offered
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: with the mock answering 500 on route 7, then nothing on route 4 for one version of the span: the replay part names each failure with its reason, Forward is disabled and the picture is unchanged (exact)
- Verified by: TC-GA-092
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-003, REQ-GA-045); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group CM – the comparison of two versions

### REQ-GA-113 – The net difference listed
- Level: low   Subject: GraphApp
- Group: CM
- Text: When the owner compares two versions, the Graph app shall list the difference from the earlier version's content to the later one's.
- Rationale: refines HR-004 and FR-79; the net difference (D-691, reuse map R4), not the sum of the records in between, so far apart versions are listed by what differs; it needs only route 4, so a version before the record is compared too (NFR-20, D-692); the two versions are From and To of REQ-GA-103
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: versions 3 and 6 of a prepared graph (one step added, one connection removed, one field of a step changed, the description changed): four lines in the order of `derive`: the removed connection, the added step, the changed step, the description (exact)
- Verified by: TC-GA-093
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-004, FR-79, AC-2); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-114 – Old and new content
- Level: low   Subject: GraphApp
- Group: CM
- Text: The Graph app shall show each line of a comparison with the old and the new content of the step, connection or field it names.
- Rationale: refines HR-004 and FR-79 ("with their old and new content"); the words of REQ-GA-093: only the fields that differ for a changed part, the whole value for an added or removed one
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the comparison of REQ-GA-113: the changed step's line names the field with its old and new value, the added step's line its type, the removed connection's line its ends, the description's line the old and new text (exact)
- Verified by: TC-GA-093
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-004, FR-79); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-115 – Both versions in one picture
- Level: low   Subject: GraphApp
- Group: CM
- Text: While a comparison is shown, the Graph app shall draw every step and connection of both versions in one picture.
- Rationale: refines HR-004 ("on one picture"); a removed step or connection is drawn so its mark can be seen (round 02 `compareView`)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the comparison of REQ-GA-113: the picture holds the steps and connections of version 6 plus the removed connection (exact, by ID)
- Verified by: TC-GA-094
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-004, round 02 `compare.js`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-116 – Three marks, each with its word
- Level: low   Subject: GraphApp
- Group: CM
- Text: While a comparison is shown, the Graph app shall mark each added, removed and changed step or connection with its own colour and its word.
- Rationale: refines HR-004 and FR-79 ("marks each differently"); the word ("added", "removed", "changed") beside the name keeps the mark from resting on colour alone (round 02 `markText`); colours from the design tokens (REQ-GA-015); unchanged parts carry no mark
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the comparison of REQ-GA-113: the added step carries "added", the removed connection "removed", the changed step "changed", the three colours differ from each other, and no other part carries a mark (exact)
- Verified by: TC-GA-094, TC-GA-095
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-004, round 02 `markText`); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-117 – No difference is said
- Level: low   Subject: GraphApp
- Group: CM
- Text: When the owner compares two identical versions, the Graph app shall say that they do not differ.
- Rationale: refines HR-004; a restore makes a version identical to an older one (FR-73), and an empty list alone could be read as a failure
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: version 1 and version 6 (a restore of version 1): the replay part says "Version 1 and version 6 do not differ."; the list is empty and no part carries a mark (exact)
- Verified by: TC-GA-096
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-004, FR-73); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group LY – layout

### REQ-GA-118 – The list and the controls in the replay part
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall place the list of entries, the playback controls and the choice of From and To in the replay part of the history and replay row.
- Rationale: refines HR-009 (D-698, D-425: "a row with history, replay buttons"); VIEW's frame stays as it is (D-694)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: in Firefox at 1280 × 800 with the history open, the list, the controls Start, Back, Forward, End, Compare and the From and To choices are inside `[data-area=history-row]` and visible (exact)
- Verified by: TC-GA-097
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-009, D-698); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-119 – The current entry highlighted
- Level: low   Subject: GraphApp
- Group: LY
- Text: While a playback runs, the Graph app shall highlight the entry or jump of its current step in the list.
- Rationale: refines HR-009 (D-698); the list scrolls so the highlighted entry stays in view; at the start no entry is highlighted
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 4 to 7: after Forward twice exactly entry 2 of version 5 is highlighted and visible in the list; after Back twice none is (exact)
- Verified by: TC-GA-098
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-009, D-698); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-120 – The left column keeps the selection
- Level: low   Subject: GraphApp
- Group: LY
- Text: While a playback or a comparison is shown, the Graph app shall show in the left column the selected step of the picture as it is drawn.
- Rationale: refines HR-009 (D-698: "the left column keeps showing the selection"); a selected step that the current state does not have shows "Nothing selected" (REQ-GA-044)
- Parent: HR-009
- Priority: Should
- Verification method: Test
- Acceptance criterion: during span 4 to 5, step `a` selected after its `change_step`: the left column shows `a`'s data after the change; Back shows its data before (exact)
- Verified by: TC-GA-099
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-009, D-698, REQ-GA-036, 044); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-121 – Places kept through a playback and a comparison
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall keep every step at one place through a playback and a comparison, taken from the saved arrangement, otherwise from the layout of the span's start version.
- Rationale: refines HR-009 (D-696); a picture that rearranges itself at every step is hard to follow; the comparison is laid out once, as one picture of both versions (D-844)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: span 4 to 7 without a saved arrangement: every step present in version 4 has the same place (whole pixels) in every state of the playback; with a saved arrangement the places are those saved (exact)
- Verified by: TC-GA-100
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-009, D-696); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); rationale reworded by D-844 (owner, 2026-12-01, T-05 finding 15; Text, criterion and check unchanged)

### REQ-GA-122 – An added step is placed without moving the others
- Level: low   Subject: GraphApp
- Group: LY
- Text: When a playback or a comparison draws a step the start version does not have, the Graph app shall place it by the layout without moving any placed step.
- Rationale: refines HR-009 (D-696); the place is the layout's start place in its layer (the first free slot, D-845), so it is the same every time; nothing is saved (REQ-GA-126)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: a span whose second entry adds step `n`: after it `n` has a place and every other step keeps its place (exact, whole pixels); the same span played twice gives `n` the same place (exact)
- Verified by: TC-GA-100
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-009, D-696, REQ-GA-031); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); rationale reworded by D-845 (owner, 2026-12-01, T-05 finding 17; Text, criterion and check unchanged)

### REQ-GA-123 – The data-later line stays
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall keep the `[data-later=REPLAY]` line beside the replay controls as one line with no control in it.
- Rationale: refines HR-009 (D-695, as D-677 for EDIT); REQ-GA-013 and the protected TC-GA-033 do not change; the controls are siblings of the line, never inside it; its words stay as they are, reworded later with EDIT's line (D-703)
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: TC-GA-033 passes unchanged with REPLAY's controls in the page: exactly one visible `[data-later=REPLAY]`, one line naming REPLAY, no button, field or link inside it (exact)
- Verified by: TC-GA-097, TC-GA-033 (protected, unchanged)
- Status: Superseded
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: D-695, D-677); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29); superseded by REQ-GA-222 (G-V4.CTXQUALITY, FB-031; amendment A-402): the `[data-later=REPLAY]` line goes; Status for the owner to set

### REQ-GA-124 – Replay by keyboard
- Level: low   Subject: GraphApp
- Group: LY
- Text: The Graph app shall let the owner choose From and To, start, step forward and back, go to the end of a playback and compare with the keyboard alone.
- Rationale: D-704: NFR-14 ("works by keyboard") holds for the viewer (REQ-GA-041) and the editor (REQ-GA-085); without it the replay part would be the one part a keyboard cannot reach. NFR-14 is in REPLAY's scope as "partly"
- Parent: HR-009, NFR-14
- Priority: Should
- Verification method: Test
- Acceptance criterion: in Firefox with key presses only, the owner opens the history of `cp2.multi`, chooses From 4 and To 5, starts, steps forward to the end and back once, presses End (the last step of the playback is reached, the playback still running) and compares (exact)
- Verified by: TC-GA-101
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new as a suggestion (basis: NFR-14, REQ-GA-041, REQ-GA-085); kept by the owner's answer D-704; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group RO – nothing alters the record

### REQ-GA-125 – No control alters an entry
- Level: low   Subject: GraphApp
- Group: RO
- Text: The Graph app shall offer no control that changes or deletes an entry of the record.
- Rationale: refines HR-008 and FR-80; the refusal and the write-once record are VIEW's backend (REQ-API-039, REQ-RTB-011, Verified there); the page offers nothing (OC-5)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: with a record shown, a playback running and a comparison shown, the replay part holds no control other than Start, Back, Forward, End, Compare, From and To, and no entry is editable (exact)
- Verified by: TC-GA-102
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-008, FR-80); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-126 – The replay part only reads
- Level: low   Subject: GraphApp
- Group: RO
- Text: The Graph app shall send only reading requests of routes 4, 5, 6 and 7 for a record, a playback or a comparison.
- Rationale: refines HR-008; playback, jumps and comparison change nothing stored, an arrangement included (D-696); EDIT's REQ-GA-043 (changed) keeps the page's writes to Keep and Restore
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: on the JS mock during a session of showing records, playing a span with a jump forward and back, pressing End and comparing, every request is a GET of route 4, 5, 6 or 7 (exact)
- Verified by: TC-GA-103
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-008, D-696); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-127 – No playback while editing
- Level: low   Subject: GraphApp
- Group: RO
- Text: While an editing session runs, the Graph app shall offer no playback and no comparison.
- Rationale: D-705: the picture is the working copy then (EDIT's REQ-GA-056); a playback would replace it; the replay controls are disabled until Keep or Discard
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: Edit on `cp2.multi`: Start and Compare are disabled; after Discard they are enabled again (exact)
- Verified by: TC-GA-104
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new as a suggestion (basis: HR-008, REQ-GA-056); kept by the owner's answer D-705; Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group CC – the contract check and the measures

### REQ-GA-128 – Playback as the backend plays it
- Level: low   Subject: GraphApp
- Group: CC
- Text: The Graph app's playback module shall give, for every entry of every record of IF-104 v3's golden store, the graph content or the refusal that `apply_change` gives.
- Rationale: refines HR-005 (D-691): the playback rule lives in Python and in JavaScript; one check keeps them one rule; run under Node against the real backend's answers (`content` compared as the backend compares)
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: every record of the golden store's graphs played entry by entry in both: 0 entries whose content differs, 0 entries refused by one and not the other; plus the faults of REQ-GA-109 and 110, refused or differing in both (exact)
- Verified by: TC-GA-105
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-005, D-691); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-129 – Difference as the backend derives it
- Level: low   Subject: GraphApp
- Group: CC
- Text: The Graph app's difference module shall give, for every pair of versions of each graph of IF-104 v3's golden store, the entries `derive` gives, in the same order.
- Rationale: refines HR-005 (D-691); the pair is earlier to later; equal means the same `op`, `target`, `before`, `after` and connections of a removed step, compared as JSON values with sorted keys
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: every ordered pair of versions of every golden graph: 0 pairs whose lists differ (exact)
- Verified by: TC-GA-106
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-005, D-691); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-130 – Every version explained, seeded sequences
- Level: low   Subject: GraphApp
- Group: CC
- Text: The Graph app's playback module shall reach every version identical when it plays each seeded graph of HR-010 from its first version to its last.
- Rationale: refines HR-010 and HR-005; HR-010's method and size (D-699: 20 graphs, seeds 1 to 20, 2 to 10 kept versions of 1 to 8 changes each, with restores, description changes, derived saves and a first version from before the record), through route 9 on the real backend (files store); the same sequences feed REQ-GA-128
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: 0 graphs with a boundary or an end not identical; 0 versions without either a chained record or a named jump (exact, deterministic)
- Verified by: TC-GA-107
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-010, D-699); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-131 – The same playback after a move
- Level: low   Subject: GraphApp
- Group: CC
- Text: The Graph app's playback module shall give the same steps at the destination as at the source for every graph of REQ-GA-130 moved to PostgreSQL and back.
- Rationale: refines HR-012 and FR-81 seen from the page (OC-5); the move is TRANSFER's (REQ-SLY-030, DEP-7); skipped with a message where podman, the image or psycopg 3 is missing
- Parent: HR-012
- Priority: Must
- Verification method: Test
- Acceptance criterion: 0 differing steps between source and destination, step by step, over all 20 graphs; 0 differing records in route 7 (exact)
- Verified by: TC-GA-108
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-012, FR-81); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

## Group AC – end to end

### REQ-GA-132 – AC-1 in the browser
- Level: low   Subject: GraphApp
- Group: AC
- Text: The Graph app shall let the owner carry out AC-1 of the top-level spec in Firefox on the files backend, ending the playback identical to the kept version.
- Rationale: refines HR-011: three changes with reasons kept through EDIT's editor, the history opened, the three entries read, played forward to the end and back
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: 3 of 3 entries shown with account, time, before, after and reason in order; the end said identical (exact)
- Verified by: TC-GA-109
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-011, AC-1); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-133 – AC-2 in the browser
- Level: low   Subject: GraphApp
- Group: AC
- Text: The Graph app shall let the owner carry out AC-2 of the top-level spec in Firefox, comparing versions 3 and 6 of a prepared graph.
- Rationale: refines HR-011: one step added, one connection removed, one field changed between versions 3 and 6
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: 3 of 3 differences listed, each marked with its own kind and word (exact)
- Verified by: TC-GA-110
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-011, AC-2); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-134 – AC-3 in the browser
- Level: low   Subject: GraphApp
- Group: AC
- Text: The Graph app shall offer the owner in Firefox no way to alter or delete an entry of the record, as AC-3 of the top-level spec walks it.
- Rationale: refines HR-011 and FR-80: the replay part searched for any control that changes or deletes an entry, the record read before and after
- Parent: HR-011
- Priority: Must
- Verification method: Test
- Acceptance criterion: 0 controls that alter the record; route 7 gives the same records before and after the walk (0 differing entries, exact)
- Verified by: TC-GA-111
- Status: Approved
- History: G-V4.REPLAY Plan step 1b, 2026-11-29, new (basis: HR-011, AC-3); Approved in batch in Emacs on 2026-11-29; Verified by filled in step 3 (2026-11-29)

### REQ-GA-135 – The confirmed-by line stays in a playback
- Level: low   Subject: GraphApp
- Group: LY
- Text: While a playback or a comparison is shown, when the selection is redrawn for a step of the picture, the Graph app shall show the "confirmed by" line of the step as REQ-GA-206 does outside a playback.
- Rationale: Verify finding F-3 (D-849): the line REQ-GA-206 shows on a click of a step with a confirmed mark was dropped when a playback redrew the selection (REQ-GA-120), so one selected step looked different in two places; a step the picture does not have stays "Nothing selected" (REQ-GA-120, REQ-GA-044)
- Parent: HR-009
- Priority: Should
- Verification method: Test
- Acceptance criterion: a step with a confirmed line selected, a playback started and stepped until the step is in the picture: the line is shown (exact); a step without a confirmed line shows none; a step not in the picture shows "Nothing selected." (exact)
- Verified by: TC-GA-112
- Status: Verified
- History: G-V4.REPLAY A-253 (D-849, Verify F-3), 2026-12-06, new (basis: HR-009, REQ-GA-120, REQ-GA-206); draft, Status unchanged; Approved in batch in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

## Assumptions
| ID | Assumption | Checked in |
|---|---|---|
| ASM-REPLAY-1 | the entries of one version share that version's account and time (one editing session, one Keep); entries carry none of their own (IF-104 v2 "Entries"; D-690) | REQ-GA-092's check on the mock; Validate (G-V5) |
| ASM-REPLAY-2 | the record of version v started from version v − 1 (the backend writes a version on the current one; REQ-API-037); a record where it is not is played as it stands and caught by the boundary check (REQ-GA-110) | REQ-GA-130 (the seeded sequences on the real backend) |
| ASM-REPLAY-3 | graphs whose record is played back have at most about fifty steps and a few hundred entries in a span, so the page computes every state at once without a bound (HR section 3: no hard bound; as ASM-EDIT-1) | a smoke number in step 3; Validate (G-V5) |

## Not covered here, and why
| Item | Where |
|---|---|
| FR-80 backend half (a request that alters an entry is refused) | REQ-API-039, REQ-RTB-011 (VIEW), Verified; REPLAY only checks the page (REQ-GA-125, 126, 134) |
| FR-81, carrying the records in a move | REQ-SLY-030 (TRANSFER); REPLAY checks the playback after it (REQ-GA-131) |
| Moves of steps and undone changes | not in the record (D-371); the arrangement is G-V4.EDITPLUS's (FR-74) |
| An opening or playback time | no hard bound (HLS section 3); a smoke number in the test spec (step 3), as VIEW (D-425 E-H) |
| Context graphs' header fields `categories`, `relations`, `budget` | treated generically by REQ-GA-093, 101, 108, 113 (any header field of the stored kind, A-213); the golden `ctx.one` covers them once CONTEXT is merged (HLS risk 7) |
