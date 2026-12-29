# A-314: the editor shows a changed passage (G-V4.BUILDER, 2026-12-05, D-948)

Status: **drafted; for the owner's install.**

- Wish (the owner, on the open point of A-312): "Editor shows changed passages too, make it A-314". A-312 gives each passage of a proposal a `passage_match` (IF-107 v1); this amendment carries it into the saved mark and shows it in the detail panel.
- Change (copies in `A-314/`, stacked on A-312's drafts):
  - **REQ-GA-210** (group ED, Draft): where a passage of a built item is marked changed, the detail panel shows the word `changed` and the differing characters beside that passage (items only: connections show no source, REQ-GA-205). Acceptance example: the passage "item 01 is named here" against "Item 01 is named here." shows `changed: I → i, . → (nothing)`; a mark without `passage_match` (a build before A-312) shows nothing. **TC-GA-211** (browser, stage 2).
  - **The mark** (`requirements.md` glossary, **IF-106 v1**): `proposed` = `{run, document, sha256, passages, passage_match, original}`, `passage_match` the proposal's list; `original` (a copy of the proposal) holds it too. Marks written earlier have none and are valid.
  - **Page hook** (`page-interface-note.md`): `[data-passage-changed]` after its `[data-source-passage]`, text `changed: <document> → <passage>, …`, an empty side as `(nothing)`.
  - **Stand-ins and contract suite:** the IF-106 Python mock writes `passage_match` into its saved marks, the IF-106 JS mock's fixed record carries the field (as A-312's stub: the second item's passage is changed by its full stop; the JS mock was not part of A-312), and `test_if_106_builder_routes.py` (TC-IF-106-02) asserts that the saved mark's `passage_match` equals the proposal's and has one entry per passage.
- Checked before drafting (drafts run as if installed in a scratch copy, protected files untouched): see the report of the drafting session; the real side of the IF-106 contract is red until Implement.
- Install: **after A-312** (`--do` refuses otherwise): `bash tools/apply_amendment_a314.sh` (diff), then `--do`; commit as "plan: A-314 installed". Full order: A-311, A-313, A-312, A-314 (A-310 independent).
- **Implement afterwards** (task T-10 with A-312, test first):
  - `context_builder.saved_version`: `mark(p)` adds `"passage_match": list(p["passage_match"])` (a deep copy of the entries); a test in `tests/test_context_builder.py` style (or the red IF-106 contract on the real side) first.
  - `graph_app/edit-model.js` `sourceOf` returns `passageMatch` (the mark's list, `[]` when absent); `graph_app/viewer.js` `sourceParts` adds, after each `[data-source-passage]` whose entry is `changed`, a `<p data-passage-changed class="field">` with the text; **TC-GA-211** as an unprotected JS test (as `tests/js/graph-edit-proposed.test.mjs`), red first. Text only (`textContent`), never HTML: the characters come from a document.

## Open points for the owner
1. The text of the line: `changed: I → i, . → (nothing)` lists every pair of the character comparison; with many small differences the line gets long. Alternative (with the same cut as open point 2 of A-312): only the count (`changed: 2 differences`).
2. (Decided, D-950: connections show it too, drafted as A-315.) Connections carry the field in their mark but the panel shows no source for them (REQ-GA-205), so nothing is shown there; say so if connections should show their passage too (a larger change).
3. REQ-GA-210 is `Draft`; the owner approves it.
