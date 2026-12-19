# Accepted cases: G-V4.KOKORO

<!-- DRAFT of the plan, step "binding pass" (dev-workflow/references/binding.md section 4): concrete inputs and the results the owner saw in the
     validation of round 01 (prototype/rounds/01/validation.md, signed by the owner 2026-12-11, prototype commit 47fc9b3b). AC-042 is FR-112 (met);
     AC-043 is the part of FR-116 the owner ran and saw equal (save and refusal; playback and restore were not compared, FB-021, so they are not in it).
     `Accepted by` stays empty until the owner ticks the box below: the agent never fills it. Without the confirmation a case is not frozen. -->

## Approval of all cases at once

The owner approves the whole list below with one box. Tick it in Emacs (`C-c C-c` on the line) or say so in the chat; the date goes after the box. The agent then fills `Accepted by` and `Date` of every row from this line, and not before. A case the owner does not want is struck out of the table first.

- [X] Approved by the owner: both cases of the table below are accepted as seen in the validation of round 01. Date:

| ID | Outcome | Input | Expected (what was seen and accepted, with units) | Witnesses | Accepted by | Date |
|---|---|---|---|---|---|---|
| AC-042 | FR-112 | The hello agent on the core alone, scripted model, temporary files store: `prototype/hello_agent.py`, steps (a) to (f), then the module check of round 01 ("Commands") | (f) 20 tables, the agent's own `notes` present, MIA's `votes` absent; (a) a run from the stored graph `verify.single@1@1` ends done with verdict `supported`; (b) the change is saved as version 2 and a broken copy is refused naming `connection_endpoints`; (c) the build from one document leaves 1 item marked proposed; (d) the read gives 0 items before and 1 item after confirming; (e) 3 of 3 evaluation cases pass; no module of MIA, of the web interface or Flask is loaded | REQ-KOK-001, REQ-KOK-006, REQ-KOK-008, REQ-KOK-016, REQ-KOK-031, REQ-KOK-035, REQ-KOK-036 | Stefan Reiterer (approval above) | 2026-12-19 |
| AC-043 | FR-116 | One stored graph, the same change made once through MIA's route and once through the core: `prototype/same_change_both_ways.py` (save, then a copy that breaks a rule) | Save: both ways version 2, the graph changed, logged with 1 entry; refusal: both ways `rules_broken` naming `connection_endpoints`; graph, version and record of changes equal; RESULT identical | REQ-KOK-031, REQ-KOK-032 | Stefan Reiterer (approval above) | 2026-12-19 |
