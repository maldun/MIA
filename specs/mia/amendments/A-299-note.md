# A-299: the flag on the sample documents (G-V4.BUILDER, 2026-12-01, T-03, D-886)

Status: **drafted; for the owner's install** (after A-298).

- Finding of T-03: REQ-CGB-027 wanted none of the 13 sample documents flagged. `Prompt_injection.txt` was flagged by the old pattern `system prompt` (narrowed in `web_tools.py`, D-886 (1), test `test_a_text_about_system_prompts_is_not_a_signal`). `mia_readme_core_2a.txt` quotes "ignore previous instructions" as an example: no phrase list tells a mention from a use.
- Change: TC-CGB-023 expects that README flagged and the other 12 not; one sentence in its scenario (`test-spec.md`). REQ-CGB-027's criterion says the same (already in `requirements.md`).
- Reduced from the first plan (D-885 (2), the per-proposal marks): not drafted, see A-298's note.
- Checked on a scratch copy (2026-12-01): `test_builder_limits.py` green except TC-CGB-020 (T-04).
- Install: after A-298: `bash tools/apply_amendment_a299.sh` (diff), then `--do`; commit as "plan: A-299 installed".
