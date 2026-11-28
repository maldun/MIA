# Stored-graph baselines (G-V4.GRAPHAPI.RUN, recorded at its merge 2026-11-28, D-495)

The five skills with a model, each run **from its stored graph** (variant `stored`, `tools/eval.py run <suite> --pin MP-light --repeats 3 --variant stored --stored`), on the dev split at commit 54b85bc1. These are the deciding runs of the RUN Verify (`specs/mia/goals/G-V4.GRAPHAPI.RUN/verification-report.md`, "Eval criteria"), copied unchanged from `eval/runs/`. Unlike the old-runner baselines of `1fb0c35` (`<suite>__<variant>__baseline.jsonl`, kept), every case carries its `split:dev` tag, so a later run can be compared case by case with `eval_decide.py` (D-489).

Pin MP-light (`gemma4:12b-it-qat`, digest `sha256:38044be4f923…`, seed 7, temperature 0, `num_ctx` 8192), 3 repeats folded by majority; stability 1.00 in all five.

| Baseline file | From run | Criterion | Right (majority) | Rate, 95 % interval | Same as the old runner |
|---|---|---|---|---|---|
| `research__stored__baseline.jsonl` | `research__stored__20261128-184313` | REQ-WFM-110 | 19 of 20 | 0.950 (0.764 to 0.991) | yes, 0 cases differ |
| `plans__stored__baseline.jsonl` | `plans__stored__20261128-184751` | REQ-WFM-111 | 23 of 36 | 0.639 (0.476 to 0.775) | yes, 0 |
| `verdicts__stored__baseline.jsonl` | `verdicts__stored__20261128-185048` | REQ-WFM-112 | 47 of 50 | 0.940 (0.838 to 0.979) | yes, 0 |
| `computable__stored__baseline.jsonl` | `computable__stored__20261128-185418` | REQ-WFM-113 | 38 of 39 | 0.974 (0.868 to 0.995) | yes, 0 |
| `extraction__stored__baseline.jsonl` | `extraction__stored__20261128-190951` | REQ-WFM-114 | 34 of 51 | 0.667 (0.530 to 0.780) | yes, 0 |

Cautions:
- Dev split only. The holdout is relaxed by TD-88 and was not run; these are no holdout baselines.
- The research_compound run (reported, not decided) is not a baseline.
- The `Eval criterion` lines of REQ-WFM-110 to 114 still name the old-runner baselines; a later goal that decides against these files says so in its plan.
- Zero variance over repeats is expected here (temperature 0, seed 7, the same prompts as the old runner, TC-WFM-187), not a sign of a fake model: each header names the pin's digest.
