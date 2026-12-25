# A-379 (G-V4.KOKORO T-24): TC-KOK-020, a second agent with the core's own files

Proposed by the agent 2026-12-25 (D-1060). Status: installed by the owner.
Install: `bash tools/apply_amendment_a379.sh` (shows the diff), then `--do`.

- New protected test `tests/acceptance/kokoro/test_kokoro_default_files.py` (REQ-KOK-052, 053). No other file changes.
- **Red after the install, until T-24:** today the agent finds no skill `verify_claim`, and MIA still holds the files.
- Tried by the agent (2026-12-25, `mia312`): red as is (3 of 3); with MIA's `skills/` and `library/` laid into the agent's folders the two behaviour checks pass and
  only "MIA holds none of the moved files" fails.
- Not in this amendment: protected tests and helpers that read the moved files by path (for example `tests/helpers/kokoro_core.py` `neutral_library`) need their own
  amendment within T-24.
