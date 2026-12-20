# A-342 – Shared review steps (G-V4.CTXQUALITY, D-1017)

Status: proposed, 2026-12-20. Joint amendment at G-V4: it changes the review pipelines, which CTXQUALITY's DEP-8 names as an interface ("a change is a joint amendment at G-V4").

## Why
The search experiments (`goals/G-V4.CTXQUALITY/workflow-review.md`, sections 9 to 11) showed that today's review reaches 8 of the 102 studies amaro-2025 used; the new steps bring 54 of them within the 800 works the screening reads (22 of 51 on the check half). The owner decided (D-1017) that the improved search and reading become steps shared by the review workflow and the CTXQUALITY workflows, built before the S1 baseline comparison.

## Changes (applied by `apply.py`, each an exact text that occurs once)
1. **TLS** (`top-level-spec.md`): new FR-141 with its outcome, after FR-140; the ID range in the header.
2. **Goal** (`goal.md`): FR-141 in scope (slice S1a); new outcome OC-15; exit criterion OC-1 to OC-15, slices S1a, S1, S2, S3.
3. **HLS** (`high-level-spec.md`): HR-030 (measure: at least 45 of 102 within the first 800) and HR-031 (one version of each shared step), both Draft; DEP-12 OpenAlex with the owner's key.
4. **eval-spec** (`eval-spec.md`): cost of one S1 comparison about 7 h instead of about 4 h (D-1015).
5. **N-2.3 REQ-WFM-018**: "search per keyword" becomes "search per keyword with the question's core concept, snowballing from the found works, ordering"; TC-WFM-018 is to be re-verified.

## Comes with it, not in the script
- Draft requirements REQ-CTQ-034 to REQ-CTQ-053 (groups SS, RD, OA) in `goals/G-V4.CTXQUALITY/requirements.md`; they stay Draft until A-342 is approved and then go through the usual group review.
- After approval: the new subject parts (SearchStep, SnowballStep, OrderStep, ReadStep, OpenAlexAccess, in N-2.3) enter `architecture.sysml`, and `decomposition.yaml` (protected) gets them by an owner-applied script; scenarios and test requirements follow.

## Install
Dry run: `python3 -I specs/mia/amendments/A-342/apply.py`
Install: `python3 -I specs/mia/amendments/A-342/apply.py --do --approved-by "<name>"`, then the printed `git add` / `git commit`.
