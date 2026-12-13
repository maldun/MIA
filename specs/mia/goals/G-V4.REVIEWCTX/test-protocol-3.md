# Test protocol 3: research (G-V4.REVIEWCTX, slice 3)

Covers: REQ-RCX-022, 033. Pin: MP-light and MP-full as the research skill uses them today. Needs slice 1 and the refresh. Tell running sessions before the run (the Ollama server has no queue).

## Try
1. A question the first try answers: expect no read step.
2. A question the first try cannot answer: it escalates; the plan prompt holds the two paragraphs and the record shows three reads.

## Expect
`plan.free`, `plan.checked` and `research.decompose` behave as before (they do not use the new node).

## Notes
-
