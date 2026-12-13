# Interface note: EDITPLUS's controls in the graph app, for the node and browser checks (proposal of Plan step 4, G-V4.EDITPLUS)

Status: **Draft** (2026-11-29, written by the agent with the red tests of A-270, for the owner's approval with A-270). Inside the node N-5 (page code and test hooks); no contract in `contracts/`. It fixes the names the red tests of A-270 use; a change after approval is a plan amendment. Pattern: `../G-V4.EDIT/page-interface-note.md` (D-668) and `../G-V4.VIEW/page-interface-note.md` (D-443), which stay in force; this note adds to them.

## 1. Where the controls live (no new module)
EDITPLUS adds to EDIT's page, not beside it: the "Save arrangement" button, the arrangement save after Keep, the copy form and the read-only state of the live store are added by `createEditor` (`graph_app/editor.js`) and the viewer (`viewer.js`); the four viewer fixes go into `viewer.js`, `drawing.js` and `panel.js`. So the node checks build the page exactly as EDIT's do (`editorPageWith` of `tests/helpers/graph_edit_page.mjs`, unchanged) and EDIT's TC-GA-057 and 075 see the same page. `api.js` gets `saveArrangement(id, positions)` (route 11, PUT) and `copyStep(id, {step, target, name, version})` (route 14, POST), sent as EDIT's writes are.

## 2. Hooks in the page (attributes; the checks read only these and visible text)
- Actions row: `#arrangement-save` ("Save arrangement", REQ-GA-140), only for the owner; absent or hidden where REQ-GA-144, 145, 153 say there is none.
- Status band (Terms: "the one-line message area under the actions row"): `[data-status-band]`, made by the viewer; it holds at most one message line `[data-band-line]` (REQ-GA-045, 142, 150, 157) and the read-only notice `[data-notice=live_unreachable]` (REQ-GA-154: the sentence, after a failed try "Tried again at HH:MM:SS: the live store still does not answer.", then the button `#store-try-again` "Try again"). The notice is not VIEW's `[data-notice=store_unreachable]` (VIEW's TC-GA-020 counts that one, TR-EDITPLUS-006).
- Copy form, in the left column: `[data-copy-form]` with `select[data-copy-target]` (a first option with the value `""`, "no target", chosen when the form opens; one option per target graph, value and text the graph ID), `input[data-copy-name]` (the proposed name), `#copy-step` ("Copy", disabled while no target is chosen) and `[data-copy-message]` (a refusal in words, REQ-GA-151).
- Edit state: EDIT's status-bar word, `read-only` also while the live store does not answer (REQ-GA-017 changed).
- Browser test hook (read-only, beside VIEW's): `window.graphViewTest.border(id)` gives `{colour, dashed, width}` of a drawn step's border as handed to vis-network (TC-GA-163).

## 3. What the checks fix for the backend
- The move into the copy after a write is `graph_store_transfer.move_graph`, looked up through the module when it is called, so TC-API-066's stand-in (`MIA.graph_store_transfer.move_graph` replaced in the running process) replaces it (TR-EDITPLUS-005).
- A files live store whose folder is missing answers as not reachable (`FileBackend` reads a missing folder as an empty store today), so REQ-API-104 holds for it (TC-API-103, TC-GA-167).

## Open questions (with my proposal)
1. The names above? Proposal: yes; Implement writes the page against them.
2. No new module (section 1)? Proposal: yes; a module of its own would leave EDIT's TC-GA-057 and 075 on a page without EDITPLUS's controls.

## History
- 2026-11-29: drafted with the red tests of A-270 (Plan step 4), for the owner.
- 2026-11-29: hook names and "no new module" approved by the owner (D-907, open questions 1 and 2); the Status line is the owner's to set.
