# A-376 (G-V4.KOKORO.REPO T-23): the core as node N-7, IF-406 to IF-411

Proposed by the agent 2026-12-25 (D-1031, D-1038). Status: installed by the owner 2026-12-25.
Install: `bash tools/apply_amendment_a376.sh` (shows the diff), then `--do`.

- `specs/mia/decomposition.yaml` (protected): node N-7 "MIA-kokoro core" (a leaf with `early_stop`), its six interfaces, MIA's side handed to N-2.1 and N-2.2,
  one integration step of N-0.
- Committed with T-23, not part of the script (not protected): `specs/mia/nodes/N-7-kokoro-core/requirements.md` (IF-406 to 409, 411), IF-410 in the N-2
  requirements, ports and links of IF-407 to 409 in `architecture.sysml`. All new requirements are `Draft`: the owner approves them.
- **Parents are a mapping of the agent, to check:** the system requirements hold no entry for the split (FR-112 to 121 are only in the goal's spec), so each
  interface names the closest existing one (FR-8, FR-21, FR-37, FR-40, NFR-8, CON-7).
- IF-410 is marked `Whole-node` and decided by N-2's integration step_05.
- **Not done:** N-2.3, N-2.4, N-3, N-4.1 and N-6 keep their place although much of their code is now in the core. That is a re-cut of the built tree.
  `tests/integration/N-0/step_07` does not exist yet.
- `decomp_check.py` was far from clean before (543 errors against the current model); with the draft installed it shows no new error.
