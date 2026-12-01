# FB-nn (candidate): The graph page does not show a graph's description (for a later goal)

Number: given at the merge of G-V4.GRAPHSTORE.MIGRATION into `goal/v4` (FB numbers are given out there; the newest on 2026-11-29 is FB-12).

- Type: Usability finding (from the owner's look at the MIGRATION test stack, proposed for a later goal)
- Observation: 2026-11-29, test stack `mia-migtest` (image from `50d03186`), after the real move on a copy of the owner's data. The moved `review` graph is listed on the graph page, but its description (the title "Literature review" and one line `<step>: <note>` per step, REQ-WFM-202) appears nowhere on the page. The graph app uses the description only for the list filter (REQ-GA-020). The owner could see it only through the API (`/api/v2/graphs/review`) or the filter.
- Evidence: `graph_app/*.js` reads `description` only in `list-filter.js` and the filter box of `viewer.js`; the API returns it (REQ-API-023 list, the graph route). Note: the fix-round session's test instructions also wrongly said the page would show it.
- Effect: after the move, the notes that explained each step of an old graph live only in the description; on the page they are invisible, so the owner loses that explanation where he works with the graph.
- Validated version: goal/v4.graphstore.migration at 50d03186 (graph app unchanged since G-V4.VIEW)
- Source: the owner, during the look at the MIGRATION fix round (2026-11-29)
- Affects:
  - Requirements: G-V4.VIEW's graph app requirements (REQ-GA-…); a new requirement that the graph view shows the description of the open graph (and perhaps the step's note line beside the step)
  - Parts: `graph_app/viewer.js`, `graph_app/graph-view.js`
- Proposed change: a candidate goal or a small feature on the graph app, scoped in its own Plan: show the description of the open graph; optionally show a step's line of the description with the step.
- Priority: Should (proposed): no data is lost, but the moved notes are not visible to the owner.
