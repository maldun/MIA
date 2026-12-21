# DRAFT: two graph variants in the Review comparison (A-TBD)

Status: draft, not installed. Nothing in the repository has changed. IDs are placeholders (A-TBD, REQ-CTQ-TBD-n, TC-CTQ-TBD-n, HR-TBD-n); the owner assigns real ones from the owner's blocks. Drafted 2026-12-21 for G-V4.CTXQUALITY.

## What changes
The Review comparison (N-4.3, "review with and without the graph") gets a second graph. It then has three arms for each question:
1. no graph,
2. the inclusive graph,
3. the strict graph.

Both graphs are built by the same builder (N-6) from the same recorded sources and the same corpus (D-1010). They differ only in the source gate of stage 1 (source assessment): which works pass. Item-level rules are the same. The gold review amaro-2025 is in neither graph (kept out by its digest, `workflow-review.md` step 1, HR-008).

## Why
- Scope depends on use (owner, 2026-12-21). The review skill screens inclusively (recall first). The builder screens strictly, so the graph is not cluttered.
- The screening spike (`screening-step2-result.md`) could not settle where "on topic" ends. The owner and Opus disagree on 6 of 30 labelled works, mostly on how broad "DevOps capabilities" is. More labels would not remove that.
- So the rule is judged by what it does in use: build both graphs and let the comparison measure them.

## What the draft holds
- `A-TBD-proposal.md`: the new and changed requirements (EARS, one acceptance criterion each), the test scenario, the rule fixed before any run, and the list of model lines that would change.
- `apply-notes.md`: the files an install would touch (a list; no script).

## Cost and order
- One comparison is about 7 hours (D-1015). Three arms (12 runs) are about 10.5 hours of shared Ollama time, plus building two graphs (corrected: 14 hours in the first draft was wrong).
- S2 (builder stages 1 to 3) is not built yet. It waits for the embedding-model spike and for the owner pulling the Docling image.
- The comparison node N-4.3 comes first in S1. Its two-graph form can only run after S2 has built both graphs.

## Owner's answers (2026-12-21, in chat: "I go with your suggestions")
The owner accepted the agent's suggestions for all five points below. Read as follows (the agent's reading; the owner confirms at the plan):
1. Rules: inclusive = today's `review_abstract` with the code age check; strict = the facet checklist at grade 2 with the age check. The strict rule stays a candidate: if the first two-graph run shows it does not reduce clutter, the choice is reopened.
2. The numbers in the proposal text stand as the starting values (one run per arm and question, a fresh-seed re-run once for undecided contrasts, sign test per contrast, "strict better" only on 3 of 4 questions and worse on none).
3. A tie: the strict graph (the smaller one) is kept for the builder, because the owner wants the graph not cluttered and the review result is the same.
4. The source-type criterion is not part of the gate: an abstract often cannot tell a thesis or a vendor text, and the review's own `wrong_type` criterion covers it.
5. Cost: about 10.5 hours with one run per arm and question accepted; no repeats unless the first result is undecided.

## Open points for the owner (as first drafted; answered above)
1. What "strict" and "inclusive" mean as rules. Candidates (from `screening-step2-result.md`):
   - Inclusive: today's `review_abstract` with the code age check. On the tune half it finds 33 of 34 gold works over Q1 to Q4. By the owner's labels about 56 to 57% of its false includes are on topic.
   - Strict: the facet checklist at grade 2, with the age check. It is only stricter: 10 of 34 gold over Q1 to Q4, 16 of 132 false includes. It follows Opus's strict reading more than the owner's. It is not measured against the graph's question, and the note does not claim it is better.
   - Other strict candidates are not named by the spike. The choice is open.
2. The numbers of the rule (repeats, metrics, bounds): proposals only, in the proposal text.
3. Whether a tie between the strict and the inclusive graph is reported only, or decided by size (see the proposal, open point there).
4. Whether the source-type criterion (thesis, vendor text; works 12, 22 of the labels) belongs in the gate. The spike left it open.
5. Cost: whether about 10.5 hours (one run per arm and question) is accepted, or repeats are added (each repeat set adds about 10.5 hours more).
