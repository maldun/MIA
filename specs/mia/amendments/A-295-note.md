# A-295: the eval material of G-V4.BUILDER, the equivalence with spike C (Plan step 4, 2026-11-29)

Status: **drafted (D-878); for the owner's install.**

- `eval/suites/builder_equiv/` (protected): 78 dev cases, no holdout and no truth labels: the reference is the oracle's output, computed in the run. REQ-CGB-028: 13 sample documents x {items MP-light, definitions MP-light, items MP-full}; REQ-CGB-029: the marked runs `option1-run` (10), `option1-run-n6` (3), `nfr23-a-light-df` (13), `nfr23-b-full-items` (13).
- `tests/helpers/builder_oracle/runs/`: those runs copied unchanged from `spike/builder-samples` at `3bebc69f`.
- `tests/acceptance/test_builder_equivalence.py`: TC-CGB-024 at stage 4, only with `MIA_BUILDER_EQUIV=1` (real models, about 1.5 hours; `MIA_BUILDER_EQUIV_SELECT` narrows it, e.g. `req:REQ-CGB-029`); checks the pins' digests, logs every case to `eval/runs/builder_equiv__<UTC>.jsonl`, a differing case is re-run once in a fresh process.
- Not protected, changed on the line: `specs/mia/eval-spec.md` (section G-V4.BUILDER: suite, case scenarios, criteria, error rates, where and when, NFR-23 evidence, red team) and the criterion lines of REQ-CGB-028 and 029 in the agent check's format (`select=req:...,pin:MP-light`, `n=26`, `min=1.0`, `repeats=1`, `false_alarm=0.0`, `split=dev`).
- Checks: both criterion lines parse with `agent_check.parse_criterion`, each select picks 26 cases; the test skips without the switch; `test_doc_check.py` 0 errors.
- Install: `bash tools/apply_amendment_a295.sh` (diff), then `--do`; commit as "test: G-V4.BUILDER eval suite builder_equiv".
