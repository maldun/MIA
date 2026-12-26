# A-370 – the run of a trusted transform's code is a listed gate exception

Status: **draft, 2026-12-22**, drafted by the agent that verified G-V4.KOKORO.FOLDER; not installed. A person approves and installs it.

## Why
Verify of G-V4.KOKORO.FOLDER, finding F1: `mia_kokoro/toolbox.py` runs the code of a trusted transform with `types.FunctionType(code, namespace)()`. The linter and the security scanner do not report this form, while OC-3 and REQ-KOK-046 allow no exception beyond those of A-368. Owner, 2026-12-22: keep the code as it is, and amend OC-3.

## What changes (5 files, drafts under `specs/mia/amendments/A-370/`)
- `goals/G-V4.KOKORO/goal.md`, OC-3: names the exceptions of A-368 and this one. OC-3 did not name those of A-368 before, although A-368 was in force (handover of Verify, point 1).
- `goals/G-V4.KOKORO.FOLDER/goal.md`, OC-3: the same.
- `goals/G-V4.KOKORO/requirements.md`, REQ-KOK-046: text, acceptance criterion, History.
- `architecture.sysml`: the `doc` of REQ-KOK-046, the same sentence.
- `goals/G-V4.KOKORO/test-spec.md`, TC-KOK-015: the search for code run from a text.

No code, configuration or protected test changes. The `Status:` line is not touched; the approval in `review-log.md` covers the earlier text, so the new text needs your approval.

## For the owner to decide
- The acceptance criterion limits code run from a text to two places, the sandbox runner and the trusted transform. It is checked by a search at Verify; `test_kokoro_quality.py` (protected) does not check it. A test for it would be its own change.
- The exception is narrower than a per-file one: it covers one call, not all of `toolbox.py`.

## Install
```
bash tools/apply_amendment_a370.sh --report    # look only
bash tools/apply_amendment_a370.sh --do        # then commit as the script's header says
```
