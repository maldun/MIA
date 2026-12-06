# A-301: TC-CGB-050, the read stage in a workflow (G-V4.BUILDER, 2026-12-01, T-05, D-941)

Status: **drafted; for the owner's install.**

- Finding of T-05: TC-CGB-050 (HR-014, OC-3) had no test; A-294 left it open until the read stage's interface was fixed. D-941 fixes it.
- Change: one new protected file and two changed ones.
  - `tests/acceptance/test_builder_read_stage.py` (new): a stored-form workflow (IF-301) with `descriptor.context` and `input.question` wired into `code.read_context`, its output into a test model node (in a throw-away copy of `library/nodes`) whose template names `{{context.text}}`; run by the GraphRunner over the toolbox as a stored skill runs; a fake GraphModel with `ctx.t` in two versions (version 2 with two items marked proposed); a recording model. Pinned to version 1 the prompt holds `[1] alpha`; unpinned `[1] alpha`, `[2] beta`, `[3] gamma`, nothing proposed; the read stage's output names graph and version.
  - `tests/acceptance/builder_common.py`: the documented interface of `read_context` (`{event, text, items}`, the event first, the numbered text), `StoredContexts`, `build_read_context`.
  - `test-spec.md`: TC-CGB-050 names the stored-form workflow and the slot `{{context.text}}`.
- Checked on a scratch worktree (2026-12-01): green with T-05's code, red without it (no `build_read_context`); `test_builder_reading.py` and `test_builder_red_team.py` stay green with the new `builder_common.py`.
- Install: `bash tools/apply_amendment_a301.sh` (diff), then `--do`; commit as "plan: A-301 installed".
