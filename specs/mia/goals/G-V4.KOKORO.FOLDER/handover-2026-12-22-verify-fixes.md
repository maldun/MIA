# Handover G-V4.KOKORO.FOLDER: Verify done (not verified), fixes next, written 2026-12-22

For an **Implement** session (load `dev-workflow`, `implement-phase`, `agent-app-implement`). Report with all findings: `verification-report.md` of this folder.

## Where
Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro-folder`, branch `goal/v4.kokoro.folder` at `0f9b1b34` plus the uncommitted report and this file.

## Fix, test first (owner, 2026-12-22: all four). Behaviour must equal `goal/v4.kokoro` (D-964)
| # | Where | Test that must be red first |
|---|---|---|
| F2 | functions with `**options: Unpack[...]` and no `keywords.check_keywords`: `Runner.__init__`, `Runner.run`, `RunLog.start`, `Library.add_case`, `EventStream`, `EventStream.emit`, `context_builder.build`, `checked`, `node_collect`; search for further ones | an unknown keyword raises `TypeError` on each |
| F3 | `mia_kokoro/pipeline.py:1083` | a model that offers `chat_with_usage` only through `__getattr__`, budget 100 tokens, 10000 reported: the run ends on `budget` |
| F4 | `mia_kokoro/storage_files.py:161` (`append`) | a record file holding `{"k":1}` or a string: `put` raises and the file is unchanged |
| F5 | runner start through `runpy` from a zip (`sandbox_constants.RUNNER_MAIN`, `sandbox._write_runner`) | in the sandbox, a recursion of depth 995 succeeds as on the parent (skipped where no sandbox exists) |

Also open from the report, low: F9, one `doc` line of CON-1 in `specs/mia/architecture.sysml` (D-1023 licence sentence); check with `bash tools/check_sysml.sh` and `python3 -I tools/check_sysml_model.py .`.

## Done when
The new tests are green, the root suite and the acceptance and contract files are as in the report, the gate shows only `audit` (run it in a lowercase folder, F8), one commit per fix, a log entry in `../G-V4.KOKORO/implementation-log.md`.

## Then
A fresh verifier re-runs the automated checks and reviews the fix commits.

## Waiting for the owner
A new A number block (amendment of OC-3 and REQ-KOK-046, see the report); TC-KOK-014 by a person; whether MIA from this branch answered a chat; confirmation of the A-359 to A-369 installs at the gate.
