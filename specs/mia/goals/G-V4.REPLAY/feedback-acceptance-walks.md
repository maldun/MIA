# G-V4.REPLAY: feedback of the owner's acceptance walks (2026-12-02)

Source: the owner's words after the three walks of `acceptance-walks.md`. IDs from the shared register. Nothing here is a verdict; the walk verdict boxes stay the owner's.

## FB-016 – after "End" the Back button is deactivated
- Owner (2026-12-02, corrected after my first reading): "It jumped to the last step like expected, but I can't use the back button to get to the second last step because it is deactivated."
- Found in the code (read only, `graph_app/replay.js`): End runs `leave()` (mode back to `record`, the shown version drawn again); Back is offered only `mode === 'playback' && step > 0` (line 155). So after End the picture shows the end version, which looks like the last step, but no playback is running and Back is off. Built as REQ-GA-102 says (ending a playback draws the version shown); the owner's use is "End = go to the last step, then step back".
- To decide (not taken): End stays inside the playback at its last step so Back and Forward-state work from there; leaving the playback becomes its own control (or happens when another version is chosen). Needs a wording amendment of REQ-GA-102 (and the controls' requirements 118, 125, 126) and a test, then a fix in Implement. Alternative: note only.
- Status: open, for the owner. A defect of the requirement against the owner's use, not of the code against it.

## FB-017 – every added or removed element made its own version
- Owner (2026-12-02): "every added element or removed element would create its own version. This is fine, but it does not mirror what was described in the walk through. Is this in line with the requirements?"
- Requirements (read only): not in line. G-V4.EDIT's Keep sends the working copy with **all** the session's entries in one save: "two changes on version 4 ... Keep: one save, two entries" (EDIT requirements, Keep, lines 346 to 351), and TC-GA-109 (three changes, one Keep, version 5) passes in Firefox. The code (`graph_app/editor.js`) saves only in `controller.keep()` (line 459); no other call to `api.save` exists in the editor, and a planted "save on every change" defect is caught by TC-GA-072 (EDIT's TR-EDIT-006).
- So a version per element means either Keep was pressed after each change, or something saved on its own that I cannot see from the code. Not yet reproduced; the owner's exact steps are needed (or a headless Firefox repro of the sheet's walk 1).
- Status: open. Either the walk sheet misdescribed the editor's flow (my sheet says: three changes, then Keep once) or there is a defect.

## Headless reproduction (2026-12-02, Firefox 1280 x 800, throw-away store, `cp2.multi` at version 4, no model; script `/tmp/claude-1000/-home-maldun-prog-Python-MIA/67ce4809-9069-4648-a6ed-765f7db8a9c7/scratchpad/repro_fb.py`, outside the repo)
- **FB-016 reproduced.** Playback 4 to 5 started (3 steps); Forward: step 1; End: `mode: record`, `step: 0`, and `#replay-back` carries `disabled`. So after End no step can be taken back.
- **FB-017 not reproduced.** In one editing session: add a step (entries 1, stored version still 4), add a second (entries 2, stored version 4), remove one (entries 3, stored version 4); Keep: stored version 5, one new version with all three entries. The editor does not save per change.
- So what the owner saw as "a version per element" is not the editor's behaviour on this build, unless Keep was used after each change or another path was used. Open until the owner's steps are known.

## Resolution (owner, 2026-12-02, D-848)
- FB-016: End stays in the playback at its last step; amendment A-252 (REQ-GA-102, 118, 125, 126), then a fix, test first.
- FB-017: closed. The owner retried: two added steps made one version holding both; the first reading was a misreading of the version number. No finding, no change.
- Leaving the playback: unchanged and no new control (owner: "leave it now as is, make a note for a later goal"). **Later goal:** a Stop control to leave a playback; needs a TD number from the owner's block.
