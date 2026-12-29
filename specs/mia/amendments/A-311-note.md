# A-311: REQ-CGB-037 names the kind of the read stage's event (G-V4.BUILDER, 2026-12-05, D-947 (2), D-948)

Status: **drafted; for the owner's install.**

- Finding (verification round one, V-2, and its round two): the read stage's event is recorded in the run's events as kind `context_read` (D-947 (2): decided, "one line by an amendment in the next round"); REQ-CGB-037 names only its fields, so the kind is in no requirement or protected test.
- Change (copies in `A-311/`):
  - **REQ-CGB-037**: Text "The read stage ... shall record, inside a run, an event of kind `context_read` that names the context graph, the version read, the items given and the tokens they take"; acceptance criterion adds the run-events case of TC-CGB-050; Verified by TC-CGB-029, TC-CGB-050; History says A-311.
  - `test-spec.md`: TC-CGB-050's row and its "And" line add the kind.
  - `tests/acceptance/test_builder_read_stage.py` (TC-CGB-050): three lines after the existing asserts: the run's events (`common_operations.run_events()`) hold exactly one event of kind `context_read` naming `ctx.t` and version 2 (the state is that of the second run; each run starts with `reset()`).
- Install: `bash tools/apply_amendment_a311.sh`, then `--do` (**before A-313 and A-312**, whose drafts of the two spec files are stacked on this one); commit as "plan: A-311 installed". No code change (the code records the kind since `0a7969b6`); no Implement task; the new assert is green at once (a specification check, not a red test).

## Open points for the owner
1. REQ-CGB-037 stays `Approved` in the draft (no Status line touched); the changed text needs the owner's approval again (History says so).
2. TC-CGB-029 (the unit case) checks the event's fields only, as before: the kind exists only inside a run, so TC-CGB-050 carries it.
