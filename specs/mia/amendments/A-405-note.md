# A-405: new FR-153, the source layer in the graph picture (G-V4.CTXQUALITY, built in S3, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Draft file: `specs/mia/amendments/A-405/top-level-spec.md`; installer: `tools/apply_amendment_a405.sh`.

## Amendment A-405 (proposed 2026-12-29): FR-153, a derived source layer (FB-028)

Sign with: M-x requirement-sign
- Found in: FB-028 (the owner's question on connectivity, feedback slice 1 of G-V4.BUILDER); triage D-1080 decision 2: a new FR now, built in S3.
- Problem: a built context graph falls into many parts that are correct (asserted relations only), but the owner cannot see which parts come from the same document or walk from a document to what was read from it.
- Decision: new FR-153 in `specs/mia/goals/G-V4.CTXQUALITY/top-level-spec.md` (reserved in the register for G-V4.CTXQUALITY: "FB-028 source layer"). A derived layer of one step per document and a connection from each item to its document, made from the stored origin, never proposed by a model nor taken for a fact, own look, can be turned off. Slice S3 gets FR-153 in its scope row; the ID line names "FR-153 by A-405".
- Kind: amendment (new requirement, TLS)
- Change of the fixed set (M52): none
- Status: proposed
- Decided by: Mal'Dun Finsterschreck
- Date: 2026-12-29

## What it changes
1. `specs/mia/goals/G-V4.CTXQUALITY/top-level-spec.md`: FR-153 with its outcome after FR-139; FR-153 in the S3 row; the ID line. The Status line (Approved) is not touched.

## Not in it
- The note on the frozen read stage `code.read_context@1` (structural links are not facts; a change is a joint amendment at G-V4): a separate note, not drafted here.
- Requirements REQ-CGB-/REQ-GA- for the layer, tests, the build (S3).

## Open for the owner
- The ID: the owner's papers say FR-152; the register's `next` gave FR-153 (FR-152 is only named in plan notes, the register holds no FR-152), so FR-153 was reserved. If FR-152 is wanted, the number is changed in the draft and the register (`add FR-152`).
- Passages as steps of their own (document, passage, item) or only documents: the FR says documents only; passages stay open for Plan of S3.
- What the read stage and the prompt see of the layer (FB-028 proposes nothing): not in the FR text; to be decided with the read-stage note.
- Grouping the picture by document and a confirmed hierarchy (SKOS-like): not in the FR (FB-028: separate, later option).
- Priority Could (FB-028); S3 depends on S2, so FR-153 is built late.

## Install
Look: `bash tools/apply_amendment_a405.sh`. Install: `bash tools/apply_amendment_a405.sh --do`.
