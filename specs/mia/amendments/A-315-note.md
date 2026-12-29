# A-315: connections show their source and changed passages (G-V4.BUILDER, 2026-12-05)

Status: **drafted; for the owner's install.**

- Wish (the owner, on open point 2 of A-314): "Option 2, extend A-314 for connections". A selected connection showed no document, passage or original (REQ-GA-205 and REQ-GA-210 name items), although a build saves its relations as connections with the same mark and TC-CGB-054 judges relations only.
- Change (copies in `A-315/`, built on the installed A-314):
  - **REQ-GA-211** (group ED, Draft): the panel of a connection from a build shows document, passages, the original relation (the only field of a connection that can differ; its ends are items) and `changed: ...` beside a changed passage. TC-GA-212 (browser, JS level).
  - REQ-GA-210's rationale no longer says connections are excluded. Page note: the hooks apply to connections too.
- Install: after A-314 (`--do` refuses otherwise): `bash tools/apply_amendment_a315.sh`, then `--do`; commit "plan: A-315 installed". Order: A-311, A-313, A-312, A-314, A-315 (A-310 independent). No protected test files change.
- **Implement afterwards** (T-10, test first): `viewer.js selectConnection` inserts `sourceParts(edge)` before the stored text, as `selectStep` does; `sourceOf(edge.data)` already compares `relation` against the original. Unprotected JS test TC-GA-212 in `tests/js/` first.
- Open: REQ-GA-211 is `Draft`; the owner approves it.
