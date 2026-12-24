# A-373 (G-V4.KOKORO.REPO): TC-KOK-016 and its stage step

Proposed by the agent 2026-12-24. Status: proposed. The pin form and the record file are agreed (D-1037). **Install at the start of T-23, not before** (the stage step fails while the tool does not exist).
Install: `bash tools/apply_amendment_a373.sh` (shows the diff), then `--do`.

- `tests/acceptance/kokoro/test_kokoro_version.py`: new, the scenario of TC-KOK-016. Change of the fixed set: none (the scenario and REQ-KOK-050, 051 are approved).
- `stages.yaml`: stage 0 step `core-version`.
- What the test fixes, for T-21 and T-23 to build: the pin line in `requirements.txt` (the commit's source archive; the image needs no `git`),
  `mia_kokoro.core_commit()`, the records in `specs/mia/core-version.md`, the tool `tools/check_core_version.py [--root DIR]`.
- Checked by the agent: both tests run red today, on the missing pin and the missing tool. They have never been green: T-23 is the first time.
- Evidence for the archive (2026-12-24, scratch repository, pip of `mia312`): pip installs a `git archive` tarball without `git`; a file marked
  `export-subst` then holds the commit (`$Format:%H$` replaced), and pip's `direct_url.json` holds the URL, not a commit id. An install from `git+` is the
  other way round. MIA-Kokoro's archive of `d16365bf` downloads without a login (HTTP 200).
