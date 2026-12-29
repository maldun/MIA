# A-246: MIGRATION's REQ-RUN-060 and TC-RUN-060 renumbered (D-582, 2026-12-01)

Status: **drafted; for the owner's install** (`bash tools/apply_amendment_a246.sh`, look first; `--do` installs). Kind: none (no requirement text, criterion, interface or contract changes).

- Why: at the merge, G-V4.GRAPHSTORE.MIGRATION's REQ-RUN-060 ("The app runs skills with the live store") and TC-RUN-060 met G-V4.TINY's REQ-RUN-060 and TC-RUN-060 ("Skills keep their pinned models"), already in N-2.4.1. Owner's decision (D-582): MIGRATION's are renumbered, TINY's and TRANSFER's stay.
- Old to new: REQ-RUN-060 to REQ-RUN-065, TC-RUN-060 to TC-RUN-065. No other ID of MIGRATION collides (survey in D-582). The group SW is now REQ-RUN-061 to 065 and TC-RUN-061 to 065.
- Protected files changed (drafts here, installed by the script):
  - `tests/acceptance/test_migration_run.py` <- `A-246/test_migration_run.py`: markers `REQ-RUN-065`, docstrings `TC-RUN-065`; no test body changes.
  - `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/test-requirements.md` <- `A-246/test-requirements.md`: every TR-MIGRATION item whose Applies to names TC-RUN-060 now names TC-RUN-065; TR-MIGRATION-008 gets a History line; no Text changed.
- Changed in the same commit, not protected: the goal's requirements.md (REQ-RUN-065 with its History line), test-spec.md (TC-RUN-065), interface.md, plan.md; the copy in `red-tests/acceptance/`; comments naming REQ-RUN-060 in `graph_model.py`, `web_app.py` (line 701; line 609 is TINY's and stays) and `architecture.sysml`.
- Left as they are: the amendment drafts of A-242 to A-245, A-240's script and the handovers (records of their day; they name the old number).
- Check: the changed acceptance file is green with the draft; the trace check names each of REQ-RUN-060 and TC-RUN-060 once (TINY's).
