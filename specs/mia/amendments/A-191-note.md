# A-191: a variant run does not use the stored graph; deferrals TD-96 to TD-98 (G-V4.GRAPHAPI.RUN before Verify, 2026-11-28)

Status: **drafted (D-488, D-489); for the owner's install and approval.** Within RUN's own line of work; no frozen requirement and no interface changes.

- From: implementation log, "Unspecified behavior" row 1: `Core.run(..., pipeline=...)` stays on the old runner even when the skill's graph is stored (`core.py` `run`, since T-03). No requirement said so.
- Owner (questionnaire, 2026-11-28): specify it as it is. -> **REQ-RUN-048** (Draft, group SP): when a skill runs with a pipeline given by the caller, the Pipeline runner runs that pipeline as before this change, without reading the store. Checked by **TC-RUN-050** (verify_claim with `verify.jury@1`, research with `research.baseline@1`: 0 reads, no `graph` in the record, the same calls and answer as without a store; sound twin: without a variant the store is read once).
- No code change: the check is green at install (run on the draft copy, 2026-11-28: 8 tests OK).
- Deferral records (protected `deferred.md`, so installed by this script): **TD-96** the silent fallback to the old runner ("Unspecified behavior" row 2) and **TD-97** a stored graph without its result step (row 3, open point of A-190), both to G-V4.GRAPHAPI.SWITCH (D-488); **TD-98** `tests/plain_modules.py` (D-489). Sign-off boxes empty for the owner.
- Changed: the goal's `requirements.md` (REQ-RUN-048, group table), `test-spec.md` (TC-RUN-050: row, edge input, scenario), `test-requirements.md` (TR-RUN-005, 007, 009 apply to TC-RUN-050), `tests/acceptance/test_stored_graph_run.py` (TC-RUN-050 and the helper `variant_run`), `specs/mia/deferred.md` (TD-96 to TD-98).
- Install: `bash tools/apply_amendment_a191.sh` (diff), then `--do`; commit as "plan: A-191 installed". Then the owner approves REQ-RUN-048 (Status line) and ticks the three sign-offs.
