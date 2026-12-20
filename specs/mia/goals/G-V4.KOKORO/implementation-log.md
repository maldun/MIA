# Implementation log G-V4.KOKORO

## T-00 Foundation slice (2026-12-20, branch `goal/v4.kokoro.seams`, commit `8e4e82a9`)
- Done: the prototype's seams (`prototype/g-v4.kokoro` at `47fc9b3b`) as one commit "prototype: seams of round 01 (working)": 14 root modules applied cleanly with `git apply --3way`; `graph_api_v2.py` merged by hand (the prototype's thin web part as base; `copy_step` moved into `GraphWriter` in `graph_service.py`; `_opened`, `_moved`, `kept`, `log` and the copy-step route kept as `goal/v4` changed them since the base `9cfb426e`).
- Root suite (`python -m unittest discover -s tests`, venv mia312): 2842 run, OK (skipped 4, expected failures 2): no failure.
- A-351 checks (`test_kokoro_references.py`, TC-KOK-010, 011, 017): green (OC-1 holds on the rebased seams).
- Fixed set on the prototype's seams:
  - TC-IF-407-03 (REQ-KOK-014): skipped, real side "not built yet" (A-321): not measured, the registration contract's real side comes with T-02.
  - TC-KOK-001 (REQ-KOK-005) and the other four checks of `test_kokoro_core_services.py` (TC-KOK-002 and the hello-agent checks): red, all with `TypeError: build() got an unexpected keyword argument 'access'`: the prototype's set-up takes no `AccessCheck` object (D of 2026-12-14, T-02). So nothing of REQ-KOK-005 or 014 was *disproved*; the prototype lacks the `access` parameter.
- Fixed requirements that fail or cost too much: none found beyond the missing `AccessCheck` seam (T-02's own work).
- Relax checkpoint: for the owner, no amendment proposed.
