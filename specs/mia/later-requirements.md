# Requirements noted for a later goal (candidates, not approved)

Target goal: G-V4.REPLAY (owner, 2026-12-05). Its Plan writes the EARS form and the test; the goal record `specs/mia/goals/G-V4.REPLAY/goal.md` (branch `goal/v4.replay`) does not list REQ-LOG-006 yet.

## REQ-LOG-006 – State of the workflow after every step (candidate)
- Noted: 2026-12-05, on the owner's instruction after a question about the current logging.
- Today: `pipeline.py` `_run_node` writes `start`, `done` and `error` events per node. `done` carries only a brief of the output (`_brief`), prompts are kept as hashes, and no snapshot of the context (`ctx`) is stored. Text in `run_log` is clipped at 20000 characters.
- Need (plain words): the log of a run keeps the state of the workflow after each step (the context values that later steps can read, plus the budget counters), so that a run can be replayed from or resumed at any step and a step can be inspected with the inputs it really had.
- Open for Plan: full values or digests plus a content store (size, `MAX_TEXT` clip); redaction of secrets (events.redact applies); the kept state per `map` item; a new `state` event type or a field of `done` (IF-401 vocabulary has 14 types, so an interface amendment); effect on `reproduce.py` and on the run log size; untrusted text stays data.
- Target goal: G-V4.REPLAY
- Status: candidate, assigned
