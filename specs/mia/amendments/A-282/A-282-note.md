# A-282: `tiny` as `default_profile` in REQ-RUN-050 (G-V4.TINY, kind tighten, 2026-11-29)

Status: Approved by the owner in D-814 (2) (2026-11-29, `specs/mia/review-log.md`); applied by the Commit session at the merge.

- From: Verify note N-2 of `specs/mia/goals/G-V4.TINY/verification-report.md`: the code accepts `default_profile: "tiny"` (`communicator.py`, the profile table read at construction), and the agent's unit test `test_tiny_can_be_the_default_profile` checks it, but no requirement said so.
- Kind: tighten. REQ-RUN-050 is `Binding: fixed`; one more observable behaviour is fixed, nothing is relaxed.
- What changes (REQ-RUN-050, in `specs/mia/nodes/N-2-backend/nodes/N-2.4-workflow-execution/nodes/N-2.4.1-pipeline-runner/requirements.md`, after the move):
  1. Text, one sentence added: "`tiny` is a valid `default_profile`, like `light`: MIA then starts on the tiny model, and nothing is unloaded (A-282)."
  2. Acceptance criterion, one line added: "with `default_profile=\"tiny\"` MIA starts with the model `tiny:3b` and the profile `tiny` (exact, A-282)".
  3. Verified by: `tests/test_tiny_profile_edges.py::test_tiny_can_be_the_default_profile` added beside TC-RUN-052.
  4. History: one line naming A-282 and D-814 (2).
- Why nothing is unloaded: at construction the profile is assigned (`self.version, self.llm_options = self._profiles[default_profile]`); no unload is sent, as no model was in use before. The unit test checks model and profile; the unload part holds by construction and is not separately tested.
- Not changed: the protected test `tests/acceptance/test_tiny_profile.py` and TR-TINY-001 to 005 (the check is the agent's unit test, not protected; D-814 (2)); the product code (it already behaves so); no other requirement.
- Evidence: `tests/test_tiny_profile_edges.py` OK on `goal/v4.tiny` after the merge of `goal/v4` (2026-11-29, venv `mia312`).
