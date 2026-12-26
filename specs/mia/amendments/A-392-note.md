# A-392 (G-V4.KOKORO, Verify F-13): TC-DEPS-006 and REQ-DEPS-012 name the core by its commit

Proposed by the agent 2026-12-26. Status: proposed (the owner installs, after A-391).
Install: `bash tools/apply_amendment_a392.sh` (shows the diff), then `--do`.

- The core has no version in the lock, so `pip list` gives `0` for every commit and TC-DEPS-006 was red on every image since the URL pin.
- The check now asks the installed core for its commit and compares it with the archive in the lock; all other packages compare as before. REQ-DEPS-012 says the same.
- `architecture.sysml`: that requirement's text in the generated block.
- Tried (2026-12-26): 2 of 2 tests of `test_deps_image.py` pass on an image built from the draft.
