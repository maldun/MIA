# A-TBD – Two graph variants in the Review comparison (G-V4.CTXQUALITY)

Status: draft, not installed. Proposed by the agent, 2026-12-21; the owner's decisions of 2026-12-21 are listed under "Decided". Placeholder IDs only.

## Decided (owner, 2026-12-21)
1. Scope depends on use: the review skill screens inclusively; the builder screens strictly.
2. Two graphs from the same recorded sources, one inclusive, one strict. The Review comparison measures them as arms: no graph, inclusive graph, strict graph.
3. The two differ only in the source gate of stage 1 (which works pass). Same builder, same item-level rules, same sources, same corpus recorded once (D-1010).
4. amaro-2025 stays out of both graphs (by digest).
5. The decision rule is fixed before any run, in the style of `test-spec.md`. The numbers below are proposals for the owner.

## Not decided (open)
What "strict" and "inclusive" are as rules. See README, open point 1. The requirements below name them as the two gates by name (`inclusive`, `strict`) and do not fix the rule behind either name.

## New and changed requirements
Terms: an **arm** is one way of running the review for a question: `none` (no graph), `inclusive` (graph built with the inclusive gate), `strict` (graph built with the strict gate). This extends the term "condition" of `requirements.md`.

### REQ-CTQ-TBD-1 – Source gate as the only difference (new)
- Level: low   Subject: ContextBuilder   Node: N-6   Group: new (SG)
- Text: When ContextBuilder builds a graph with gate `inclusive` or `strict`, it shall apply the same item-level rules, the same sources and the same recorded corpus, and the gate shall decide only which works pass stage 1.
- Parent: HR-TBD-1 (FR-140, FR-135)
- Verification method: Test
- Acceptance criterion: with scripted sources and scripted gate verdicts, two builds differ in the item list only through the works the gates let pass; with equal gate verdicts the two builds are equal.

### REQ-CTQ-TBD-2 – The gate is named in the build record (new)
- Level: low   Subject: ContextBuilder   Node: N-6
- Text: ContextBuilder shall write the gate name and the version of its rule into the build record of every graph version, together with the count of works passed and refused.
- Parent: HR-TBD-1
- Verification method: Test
- Acceptance criterion: the build record of a scripted build holds the gate name, the rule version, and the two counts.

### REQ-CTQ-TBD-3 – Three arms per question (changed: REQ-CTQ-007)
- Level: low   Subject: ReviewComparison   Node: N-4.3
- Text: ReviewComparison shall run, for each question, one review run per arm (`none`, `inclusive`, `strict`) on the same recorded corpus, with the same pipeline versions and models, so that the runs differ only in the graph read.
- Parent: HR-007 (changed for the third arm)
- Verification method: Test
- Acceptance criterion: with scripted runs, a comparison of 4 questions makes 12 review runs; the three arms of a question hold the same corpus digest and pipeline versions.

### REQ-CTQ-TBD-4 – Both graphs exclude the gold review (changed: REQ-CTQ-004)
- Level: low   Subject: ReviewComparison   Node: N-4.3
- Text: When the gold review's digest or DOI matches a source of the inclusive graph or of the strict graph, ReviewComparison shall refuse to start and name which graph.
- Parent: HR-008
- Verification method: Test
- Acceptance criterion: with the gold review added as a source to one of the two graphs, the start is refused in 1 of 1 attempt and the message names that graph; the same holds for the other graph.

### REQ-CTQ-TBD-5 – One outcome per contrast (changed: REQ-CTQ-019 to 022)
- Level: low   Subject: ReviewComparison   Node: N-4.3
- Text: ReviewComparison shall report, per question, an outcome ("better", "worse", "no difference" or "not decided") for each of three contrasts: inclusive against none, strict against none, strict against inclusive, each by the rule of HR-010.
- Parent: HR-010, HR-019
- Verification method: Test
- Acceptance criterion: with scripted verdicts for three arms, the report holds three outcomes per question, each equal to the outcome that HR-010 gives for that pair.

### REQ-CTQ-TBD-6 – Size and share per build (new)
- Level: low   Subject: ReviewComparison   Node: N-4.3
- Text: ReviewComparison shall report, for each graph version it reads, the number of items, the number of sources, and the share of its items that come from works the gate passed.
- Parent: HR-019
- Verification method: Test
- Acceptance criterion: for two scripted graphs of known size, the report lists the exact counts and shares.

### REQ-CTQ-TBD-7 – The rule is fixed before the run (new)
- Level: low   Subject: ReviewComparison   Node: N-4.3
- Text: ReviewComparison shall read the decision rule of a two-graph comparison (repeats, metrics, bounds, re-run rule) from a file with a SHA-256 digest, and shall refuse to start when the digest differs from the one recorded in Plan.
- Parent: HR-010, NFR-038
- Verification method: Test
- Acceptance criterion: a changed value in the rule file leads to a refusal in 1 of 1 attempts; an unchanged file starts.

## New measure (proposal)
HR-TBD-1 – Measure: the two graph variants (FR-135, FR-140). Method: the DevOps questions Q1 to Q4, the recorded corpus without amaro-2025, three arms by REQ-CTQ-TBD-3, the metrics and rule below. Metric: the three outcomes per question and the sizes (REQ-CTQ-TBD-5, -6). Reference: MP-light for the reviews, MP-judge at temperature 0, the digests of corpus, gold list and rule file.

## Test scenario: TC-CTQ-TBD-1 – Three arms and the fixed rule (scripted, then real)
- Given (scripted): a corpus of 5 works per question; gate verdicts that let 5 works pass `inclusive` and 3 pass `strict`; scripted review outputs and judge verdicts for the three arms.
- When: the comparison runs.
- Then: 12 review runs for 4 questions; three outcomes per question; the sizes of both graphs listed; the strict graph's items are a subset of the inclusive graph's items.
- And: a rule file with a changed digest is refused.
- Real run (TC-CTQ-TBD-2): the owner's recorded corpus, both graphs from S2, MP-light and MP-judge on the owner's host; other sessions told first (one model at a time, HR-009; all review runs first, then all judge calls).

## The rule fixed in advance (proposal for the owner; every number below is a proposal)
Style of `test-spec.md`: fixed repeats, a fresh-seed re-run once, never a change of seeds or n to pass.

| Item | Proposal |
|---|---|
| Arms | none, inclusive, strict (REQ-CTQ-TBD-3) |
| Review runs | 1 per arm and question (12 in all, about 14 hours with the 7 hours per comparison of D-1015). Repeats of 3 per arm would be about 42 hours; the owner decides if that is worth it. |
| Metric 1 | gold-finding coverage of the review: the 47 gold findings (Q1 15, Q2 13, Q3 12, Q4 7), counted by CoverageJudge |
| Metric 2 | the judge's pairwise preference, in both orders |
| Report only | graph size (items, sources) and the share of items per build |
| Outcome per contrast | HR-010 unchanged: paired sign test on the gold findings, alpha 0.05, and neither order of the judge prefers the worse side. Tests per question, no pooling of questions. |
| Fresh-seed re-run | A contrast that is "not decided" or whose outcome differs from the earlier S1 baseline pattern is re-run once with fresh seeds; both results are shown. Never a second re-run; never a change of seeds, n or alpha. |
| Reading the result | "strict better than inclusive" only when REQ-CTQ-TBD-5 says "better" for strict against inclusive on the majority of the 4 questions (3 of 4) and "worse" on none. A tie (neither graph better on the review): the strict, smaller graph is kept for the builder (owner accepted the agent's suggestion, 2026-12-21; see README). |
| Control | the unrelated-graph control of REQ-CTQ-023 stays; it is run once for the strict graph's field settings. |

## Architecture and model lines that would change (a list, no edits)
- `architecture.sysml`: ReviewComparison gets an arm attribute with the values none, inclusive, strict; ContextBuilder gets a `sourceGate` attribute (inclusive, strict); the graph version item gets gate name and rule version.
- `high-level-spec.md`: N-4.3 and N-6 rows; HR-007, HR-010 text for the third arm; HR-019 method; new HR-TBD-1; the decision on FR-140 (source fit): the gate is where the strict rule lives.
- `top-level-spec.md`: FR-135 already says "two graph versions"; FR-140 gets a line that the gate has two named levels. (Only if the owner wants the TLS to show it.)
- `eval-spec.md`: cost row of one comparison: three arms, about 14 hours.
- `decomposition.yaml`, `stages.yaml`: the new subject attributes and the S2 / comparison order (owner-applied; protected).

## Not changed
FR-136 (gold review held out), HR-008's rule, the judge steps, the pins, the item-level rules of the builder, the review skill (it stays inclusive; D-1018 applies to its changes).
