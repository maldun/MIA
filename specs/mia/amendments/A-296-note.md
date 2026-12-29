# A-296: the measured pairs of today in the tests (G-V4.BUILDER, 2026-11-30, D-882)

Status: **drafted; for the owner's install.**

- T-01 found that sample A (definitions and facts, MP-light) is not reproduced in today's environment; only (MP-light, items and relations) stays measured (D-882).
- TC-CGB-025 and 026 (`test_builder_limits.py`) expect today's pairs; the builds of F-1 in `test_builder_checks.py` and the red-team builds name both kinds (`builder_fixtures.BOTH_MEASURED`), so they test their own behaviour independently of the default; TC-CGB-003 (`test_builder_workflow.py`) checks the record against `context_builder.MEASURED`.
- `contracts/IF-107-builder-result.md` rule 4 and TC-IF-107-05's docstring name the pairs a record is made under; the stub and its golden records are unchanged.
- Checked on a scratch copy (2026-11-30): the builder's tests red as before (136 not implemented, 20 assertions), both contract suites green, `test_doc_check.py` 0 errors.
- Install: `bash tools/apply_amendment_a296.sh` (diff), then `--do`; commit as "plan: A-296 installed".
