# A-298: one warm-up request before the first chunk (G-V4.BUILDER, 2026-12-01, T-03, D-885)

Status: **drafted; for the owner's install** (before A-299).

- Finding: the first request after a model load gives other wording than every later one (D-884). Cache experiment 2026-12-01: cold 3 of 3, warm 6 of 6 repeatable; only the restated wording of 4 of 12 proposals differed.
- Proof (D-885, `warmup_proof.py`): the definitions step of the oracle with a fixed warm-up request first, run once right after a model unload and once warm, on the 13 sample documents: 13 of 13 equal, also by (kind, term, quote). The counts equal T-01's.
- Change: new REQ-CGB-044 (already in `requirements.md`, not a protected file) and `context_builder.warm_up`, called by `build` before the first chunk; TC-CGB-053 (new, red without the call, green with it); TC-CGB-017 (edge) and TC-CGB-026 do not count the warm-up; TC-CGB-024 warms the model before each case (a case may follow one of the other pin, which reloads); TR-BUILDER-004 names the warm-up.
- Open: the second flip of run A2 (`arxiv_2312.10997_intro` 54 -> 53, the 11th document of its run) is not explained by a cold start. If it shows again with the warm-up, the per-proposal marks of D-885 (2) (REQ-CGB-028/029, HR-012) come back as an amendment.
- Checked on a scratch copy (2026-12-01): builder tests green except the ones that wait for T-04, T-05 and A-299.
- Install: `bash tools/apply_amendment_a298.sh` (diff), then `--do`; commit as "plan: A-298 installed".
