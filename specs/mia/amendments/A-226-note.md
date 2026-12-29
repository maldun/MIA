# A-226: IF-104 v3, CONTEXT's part (the `kinds` answer, the header in the graph body, `change_header`, restore with the rule report) (G-V4.CONTEXT Plan, 2026-11-28)

Status: **draft, review points decided (D-641); agreed by VIEW (D-642) and EDIT (D-643); goes into EDIT's A-210 (REPLAY agrees there).** IF-104 v3 is EDIT's amendment A-210 (`kinds`, `toolbox`, `copy-step`; D-605, D-631); this is the part CONTEXT drafts for it. EDIT merges it into A-210's text when its Plan resumes; both go to G-V4 as one joint amendment (VIEW, REPLAY, CONTEXT, EDIT agree). Builds on IF-301 v6 (A-225).

From: prototype rounds 05 (CP21) and 06 (CP27 to CP29, findings 5, 7, 11), D-631, D-633, D-639 (F7, F9, F11), D-640.

## 1. Route `kinds` (`GET /api/v2/kinds`, session)
Answer: `{"kinds": {<kind>: entry}, "unknown_reason": text}`, one entry per kind of IF-301 `kinds()`:

| Field | Meaning |
|---|---|
| `rules` | IF-301 `kinds()[kind]["rules"]` (context: the eight of v6) |
| `runs` | IF-301 `kinds()[kind]["runs"]` |
| `editable` | whether the editor may change a graph of this kind; `reason` (a sentence for the owner) when not. A kind of IF-301 without a profile is `editable: false` with `reason` "The editor has no description of this kind of graph." |
| `node_types` | workflow: the fixed list as field lists, `[{"type", "name", "fields", "start", "need_one_of"?, "closed": true}]` (IF-301 v6 field language plus the form keys); context: `[]` |
| `types_from` | context only: `"header"`, the step types are the `categories` of the graph's own header |
| `node_fields` | context only: fields every step carries beside its category's fields: `[{"name": "source", "input": "text", "required": true, ...}]` |
| `connection_fields` | the fields of a connection; a `choice` may draw its options from `list`: `"toolbox"` (route `toolbox`, with `filter`) or `"relations"` (the header's relations whose `from` and `to` allow the categories of the two ends) |

Form keys beside IF-301's field language: `label`, `message` (own words for a refusal), `list`, `filter`, `start` (the content of a new step). They do not change the schema.

## 2. The graph body of routes 8 and 9 for a context graph
`{"graph": {"description"?, "nodes", "edges", "categories"?, "relations"?, "budget"?}}`. For a stored graph of kind `context` the three header fields are taken when sent and kept when not sent; for a workflow graph they are refused (`400 bad_request`, `field`). Route 4 (`read_graph`) returns them at the top of `graph` for a context graph. Route 8 checks the header with the rule `header` first (IF-301 v6).

## 3. Entry `change_header` (routes 7, 9; D-639 F7)
A new `op`: `change_header`, `target` the field name (`categories`, `relations`, `budget`, `description`), `before` and `after` its value (`null` when absent). One entry per changed field, after the step and connection entries. Derived entries (no `changes` sent) include it; an editor's list that changes the header without such an entry is `changes_do_not_match`. IF-302 `graph_changes` is unchanged (it checks only that `entries` is a list). Why: a header change made a version with no entry, which REPLAY cannot play back (round 06 finding 7, NFR-20).

## 4. Restore answers the rule report (route 10; round 06 finding 5)
A restore of a version that today's rules refuse answers `422 {"error": "rules_broken", "rules": [...]}` as a save does; nothing is written. This is already v2's text (error table, routes 9 and 10) and VIEW's backend answers so (`graph_api_v2.py` `_keep`); the prototype answered `{"error": "refused", "rule": null}` (round 06 finding 5). No change of the interface; corrected 2026-11-28 (D-613).

## 5. Not in IF-104 (for the record)
- Shape, words and colour per category in the picture come from a page-side table of the graph app (D-639 F9, D-429 (6)); no field of the API.
- Category editing in CONTEXT is the header as JSON text plus a copy from another graph, in the page's working copy (D-639 F11, ASM-16): no copy route; the copy is kept by route 9 with `change_header` entries.

## Points for the owner's review (decided as written, D-641 (5), (6), 2026-11-28)
1. `change_header` also covers `description` (route 9 already takes it, and today a changed description makes a version with no entry). The agent recommends it; it touches workflow graphs too.
2. Header fields sent for a workflow graph are refused rather than ignored.
