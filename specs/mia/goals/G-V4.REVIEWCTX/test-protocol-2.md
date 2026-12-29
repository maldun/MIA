# Test protocol 2: the four review skills (G-V4.REVIEWCTX, slice 2)

Covers: REQ-RCX-008 to 028, 032, 034 for review_abstract, review_full, review_section and review_keywords. Not yet: research. Pin: MP-light (`gemma4:12b-it-qat`, digest in `eval-spec.md`). Needs slice 1 and the refresh of the living MVP (`deploy/deploy-current.sh`).

## Try
1. Run 3 to 5 reviews on questions from two of your fields and one outside them. After each: `python tools/run_explain.py show` lists three read steps; the prompt has the two paragraphs.
2. Run the same question on the previous pipeline (REQ-RCX-028) and compare the two answers: which reads better, which is longer (INFO-RCX-001, VAL-019).
3. A question outside all fields must give an empty field paragraph and no error.

## Expect
`ctx.none` for the question outside the fields; the old pipelines still run and give today's answers.

## Notes
-
