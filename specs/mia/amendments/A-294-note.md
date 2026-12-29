# A-294: the editor checks TC-GA-200 to 207 (G-V4.BUILDER, 2026-12-01, Plan, red tests part 3)

Status: **drafted; for the owner's install.** TC-CGB-050 is not in this draft yet (see "Open").

- Finding: the editor's additions (REQ-GA-200 to 208) have no check yet. `page-interface-note.md` (A-293) names the hooks; T-08 needs red tests written from them.
- Change: two new protected files.
  - `tests/helpers/builder_editor_page.mjs`: the page on the fake DOM over the IF-104 v3 JS mock and the IF-106 JS mock (one fetch sends `/api/builder/` to the second, the rest to the first); `builderGraph` (context graph `ctx.t`, 40 items marked proposed, each mark `{run, document, hash, passage, original}`); `reloadedGraph` (the 37 items the editor reloads after a build; put into the IF-104 mock when the IF-106 mock accepts a start); `waitFor` (bounded), `shown`, `dashedIds`, `marked`.
  - `tests/acceptance/builder_edit_page.test.mjs`: eight node tests, TC-GA-200 to 207 (TC-GA-204 also REQ-GA-208), one per row of the test spec, exact values. A missing hook fails the test naming it (`need`, `must`); every wait is bounded.
- Checked on a scratch worktree (2026-12-01): all eight fail, none passes, none hangs (0.4 s in all). Reasons: TC-GA-200 no `shapeProperties.borderDashes` on the drawing; TC-GA-201 and 206 `editor.select` missing; TC-GA-202 to 204 `#build-from-file` missing; TC-GA-205 `[data-source-document]` missing; TC-GA-207 `#confirm-all-proposed` missing. The routing of the helper (start, two polls, the reloaded version, a refused start) was checked on its own. `test_doc_check.py` on the drafts: 0 errors.
- Decided here, not in the test spec or the note: see the report of the session (the build part is looked for outside editing first, else the session is opened; reasons as `name_not_in_document 2`; the time as the version's raw time).
- Open: TC-CGB-050 (the workflow with `code.read_context`) needs the node's signature (names of its inputs and output, how it reaches the store, where its event is found in the run record); none is fixed before T-05.
- Install: `bash tools/apply_amendment_a294.sh` (diff), then `--do`; commit as "plan: A-294 installed". The new tests stay red until T-08.
