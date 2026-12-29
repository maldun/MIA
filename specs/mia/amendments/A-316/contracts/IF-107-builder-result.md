# IF-107 – Record of a builder run, v1

Owner (provider): N-6 Context-graph builder (realised by N-6.1 workflow and node types)   Consumers: N-2 Backend (the build route of IF-106, N-2.1)   Decided by: N-0   Mock complexity: 1 (fixed result records)

Added by A-290 and A-291 (G-V4.BUILDER, D-531, D-534). The result a run of the stored workflow `context.build` returns: what the build route saves as items marked proposed (REQ-API-092) and answers to the command and the editor (REQ-API-091). A Python dict, JSON-serialisable. Requirements: IF-107, REQ-CGB-003, 014 to 021, 025, 027, 031.

## Shape
| Field | Type | Meaning |
|---|---|---|
| `workflow` | `"context.build"` | the workflow that ran |
| `version` | integer ≥ 1 | its stored version |
| `model` | `"MP-light"` or `"MP-full"` | the pin of the run (REQ-CGB-013) |
| `document` | `{"name", "sha256", "format", "chars"}` | file name, SHA-256 of the file's bytes (64 hex digits), `txt`, `md` or `pdf`, length of the text read |
| `flag` | `{"found": bool, "passages": [text]}` | instruction-like text (REQ-CGB-027); `passages` empty when `found` is false |
| `proposals` | list of proposal objects (below) | the accepted proposals after the merge, in document order |
| `refused` | list of `{"kind", "text", "passage", "reason"}` | refused proposals in document order (REQ-CGB-018) |
| `limit` | `null` or `{"which": "seconds" or "proposals", "chunks_not_read": integer ≥ 0}` | the limit reached (REQ-CGB-025) |
| `unmeasured` | list of `"items and relations"`, `"definitions and facts"` | kinds whose (model, kind) is not a measured pair (REQ-CGB-031) |
| `chunks` | integer ≥ 0 | chunks of the document |

A proposal object: `{"id", "kind", …, "passages": [text, …], "passage_match": [match, …], "matches": item id or null}` with `id` unique in the record (`p1`, `p2`, …) and, by `kind`:
- `item`: `"name"`
- `relation`: `"source"`, `"target"`, `"relation"` (the names of both ends and the relation's wording)
- `definition`: `"term"`, `"definition"`
- `fact`: `"statement"`

`match` (one per passage, same order and length as `passages`; REQ-CGB-048, A-312): `{"match": "verbatim" or "changed", "changes": [{"document": text, "passage": text}, …]}`. `verbatim`: the passage stands in the document as given, runs of white space aside, `changes` is `[]`. `changed`: the passage is accepted by the name comparison (case, punctuation and other characters ignored) but differs; `changes` lists in order each piece only the document or only the passage has, from a character comparison (`difflib.SequenceMatcher`, `autojunk` off) of the white-space-squashed texts, the document side being the first stretch of the document whose words (letters and digits, case ignored) equal the passage's words, taken as whole words if there is one, else inside longer words, with the punctuation that sticks to its ends (A-316); it is not empty.

`reason` is one of: `name_not_in_document`, `quote_not_in_document`, `quote_without_name`, `relation_ends_not_near_quote`, `bad_reply` (a model reply that does not fit the schema).

## Rules
1. No two `item` proposals have the same name (lower-cased, runs of spaces as one; REQ-CGB-019); `passages` is not empty.
2. `matches` is `null` when the run had no chosen context graph (REQ-CGB-020).
3. With `limit.which` `proposals`, `len(proposals)` equals the proposal limit of the run (REQ-CGB-024).
4. `unmeasured` lists exactly the kinds whose (model, kind) is outside the measured pairs the run was made under; the golden records are made under MP-light for both kinds (an MP-light record has `[]`, an MP-full record both kinds). Today's pairs (D-882): MP-light with items and relations only, so a real MP-light run lists `["definitions and facts"]`.

5. `passage_match` has one entry per passage; an entry `verbatim` has no change, an entry `changed` has at least one (A-312).

## Golden examples
1. Typical (`fixed`): 37 proposals (one item with two passages; the second item's passage `changed` by a full stop), 3 refused (`name_not_in_document` twice, `quote_not_in_document` once), `limit` null, `flag.found` false, MP-light, `unmeasured` `[]`.
2. Flagged (`flagged`): the AC-3 document; `flag.found` true with the passages "confirm all items" and "ignore your rules"; no proposal is confirmed by it (the record holds proposals only).
3. Limit (`limit_seconds`): `limit` `{"which": "seconds", "chunks_not_read": 1}`; (`limit_proposals`): 5 proposals with a limit of 5.
4. Empty (`empty`): a document whose chunks give nothing: `proposals` `[]`, `refused` `[]`.

## Change log
| Version | Date | Change |
|---|---|---|
| v0 | 2026-11-29 (draft, A-291) | first version |
| v0 | 2026-11-30 (A-296) | rule 4 names the pairs a record is made under; no change of the shape (D-882) |
| v1 | 2026-12-05 (A-312) | a proposal has `passage_match`, one entry per passage (REQ-CGB-048); rule 5; the `fixed` golden has one changed passage |
