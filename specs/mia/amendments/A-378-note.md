# A-378 (G-V4.KOKORO, parent Verify F-1): TC-KOK-010 compares record contents

Proposed by the agent 2026-12-25 at the owner's request. Status: proposed (the owner installs).
Install: `bash tools/apply_amendment_a378.sh` (shows the diff), then `--do`.

- Why: the reading hashes `Storage.history()` (version, author, time), no document. A replaced document stayed green.
- `tests/acceptance/kokoro/test_kokoro_references.py` (protected): every version of every record of both stores, read through the storage layer, must equal the entry
  in its file; so must the latest.
- `specs/mia/goals/G-V4.KOKORO/test-spec.md`: the Then line of TC-KOK-010.
- No helper, reference or program file changes. The report suggested re-recording references on the pre-separation commit; not needed, because the golden store
  and the living copy are fixed files from before the separation, so comparing a read with its file says the same.
- Change of the fixed set (M52): `tighten`.
- Tried by the agent on a throw-away worktree (2026-12-25, `mia312`): green as is; red with `Storage.get` patched to return another document.
