# Test protocol 1: the graphs (G-V4.REVIEWCTX, slice 1, the owner)

Covers: REQ-RCX-001 to 007, 030, 031. Not yet: any read in a review (slices 2 and 3 are in the library already, but read nothing real until these graphs exist). Pin: none (no model step; the builder uses MP-light only if you run it on a document).

## Try
1. In the graph app build, with the builder workflow or by hand, the graphs `ctx.review`, `ctx.optimisation`, `ctx.signals`, `ctx.numerical_analysis`, `ctx.algebra` and an empty `ctx.none`. Confirm or discard every proposal; each item keeps its source note.
2. Build `ctx.fields`: `other` first (no keywords, graph `ctx.none`), then one item per field with its keywords and graph.
3. Check on a copy of the store: `python tests/smoke/smoke_reviewctx.py --files <copy of the files store>` (SMOKE-REVIEWCTX-001). Expect "green: nothing found", exit 0.

## Expect
The editor refuses a graph that breaks one of the eight rules; a graph over 800 tokens or an item without a source note is reported by the smoke check.

## Notes (anything else you notice)
-
