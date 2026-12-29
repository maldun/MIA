# A-297: TC-CGB-052 checks a quote from another chunk (G-V4.BUILDER, 2026-12-01, T-02)

Status: **drafted; for the owner's install.**

- Finding of T-02: the planted defect "the name check against the chunk instead of the document" (TR-BUILDER-009, `specs/mia/goals/G-V4.BUILDER/defects/t02-checks.json`) made no check fail. In F-1 and the sample documents every scripted quote lies in the chunk it was asked about, so a check against the chunk gives the same result as one against the document.
- Change: one new test in `tests/acceptance/test_builder_steps.py` (TC-CGB-052 edge, REQ-CGB-028, REQ-CGB-014): chunk 2's reply adds a fact quoting chunk 1's first sentence; the oracle `option_df.build` accepts it (checked in the test, P11) and the builder must give the same accepted list. One line in the scenario of TC-CGB-052 in `test-spec.md`.
- Checked on a scratch copy (2026-12-01): green on T-02's `context_builder.py`, red with the planted defect; `test_doc_check.py` clean. TC-CGB-012 stays red until T-03 (it needs `build`).
- Install: `bash tools/apply_amendment_a297.sh` (diff), then `--do`; commit as "plan: A-297 installed".
