# A-369 – where the replacement of a trusted transform is recorded

G-V4.KOKORO. Since commit `47101721` a trusted transform can be replaced, and each replacement adds a line of kind `transform_replaced` to the agent's run log. No requirement named that place. Owner, 2026-12-22: write a requirement for it; no announcement to anyone.

## What changes (2 files, drafts under `specs/mia/amendments/A-369/`)
- `nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md`, REQ-WFM-093: the text names the run log of the agent, or the event receiver that the set-up of the services gives instead. The acceptance criterion names the line: kind `transform_replaced` with `id`, `old_version`, `new_version`, `author`, `created`. Rationale and History extended.
- `architecture.sysml`: the `doc` of REQ-WFM-093, same sentence.

No code changes. The `Status:` line is not touched: the file says `Draft`, although `review-log.md` has an approval of 2026-11-11 for the earlier text (hash `501bd44d0cd9`). That approval does not cover the new text.

## No contract draft
No contract lists the line kinds of the run log. IF-401 lists the event types of the run event log, which is another log (in the MIA app the folder `events` under the runs folder). `transform_replaced` is written to the run files (`runs-YYYY-MM.jsonl`), not through IF-401.

## For the owner to decide
- An e-mail address as author is replaced in the record, as in every logged event. The requirement says "the author". Accept, or say so in the requirement?
- The line also has `run`, `seq` and `at` from the event stream. The draft does not require them.
- The text allows another receiver given at set-up, because `toolbox_options["events"]` replaces the run log. The MIA app gives none. Strike this if the run log shall always get the line.
- TC-WFM-093 (`test-spec.md`, one event at a stand-in) does not check the run log line. `tests/test_kokoro_description_repo.py` asserts such a line, but it is no TC of this requirement. A TC or a wider TC-WFM-093 would be its own change.
- TR-TOOLBOX-006 (protected) says REQ-WFM-093 writes through IF-401. That is not what the code does. This draft does not change it.
