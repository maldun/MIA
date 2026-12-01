# A-303: the proposed mark's shape and the place of the build part (G-V4.BUILDER, 2026-12-01, T-08, D-942)

Status: **drafted; for the owner's install.**

- Finding of T-08: the glossary of `requirements.md` and the protected helper `tests/helpers/builder_editor_page.mjs` name the mark `{run, document, hash, passage, original}`; `context_builder.saved_version` (T-03, used by the route) writes `{run, document, sha256, passages, original}`. D-942: the code's shape holds (a proposal can quote several passages).
- Finding of T-08: `page-interface-note.md` puts `#build-from-file` in the session's side panel; TC-GA-203 and 204 use it without a session and its summary must survive the reload that ends one. D-942: the actions row.
- Change: the helper's fixture and header comment (`sha256`, `passages` as a list), the glossary line, the note's `#build-from-file` row. No assertion of TC-GA-200 to 207 changes.
- Checked on a scratch worktree (2026-12-01): `builder_edit_page.test.mjs` 8 of 8 green with the draft helper.
- After the install: the page's fallback for `hash` / `passage` (`graph_app/edit-model.js` `sourceOf`, `graph_app/viewer.js`) can be dropped.
- Install: `bash tools/apply_amendment_a303.sh` (diff), then `--do`; commit as "plan: A-303 installed".
