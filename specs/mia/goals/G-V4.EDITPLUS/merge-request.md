# Merge request: G-V4.EDITPLUS into goal/v4 (subgoal merge, no version, no tag)

Branch `goal/v4.editplus` at the merge commit of `goal/v4` (c6178c3f and later). Not pushed. The owner merges.
Links (same folder): `goal.md`, `plan.md`, `verification-report.md` (approved by the owner, box ticked 2026-12-13), `implementation-log.md`.

## What changes, per requirement group
- AR arrangement save: REQ-GA-140 to 144 (T-04; route 11, "Save arrangement", only on the current version, only moved steps).
- CP copy of a step, BE backend, LS live store, RO read-only, VF viewer defects: see `plan.md` tasks T-01 to T-07 and the commits `T-01`..`T-07`, plus `d53ee500` (route 14 `version` read).
- Plan amendments: A-270 (baseline), A-272 and A-273 (approved 2026-12-12, installed in `08f2d513`).
- No dependency change, no packaging change (`COPY . MIA/`).

## Checks (clean clone `mia-clean`, merged head)
- `node --test tests/js`: 404 of 404. Node acceptance and integration: green.
- Browser and backend files (editplus, graph edit/view/replay, context, skill run view, edit, view): all exit 0.
- Unit suite alone on the machine: 2841 tests OK (4 skipped, 2 expected failures).
- `check_sysml.sh`: exit 0. Planted defects: T-01 to T-06 all caught (T-04 file repaired in `0b7341bc`, 5 of 5).
- `trace_check.py`: 594 errors, none naming an EDITPLUS ID (as expected; other lines' markers).
- `goal_check.py --parent-ref goal/v4`: exit 1, 359 errors, mostly other goals (CHATPIPE, KOKORO, G-V2); for EDITPLUS only GL3 "scope item FR-74, FR-94, FR-95 is no top-level item" (to be judged by the owner).

## Accepted deviations (verification report)
- REQ-GA-145 has no automatic check until TC-GA-145 is written (protected file; written after the merge as an amendment).
- One later IF-104 amendment for route 14's `version` read and the unspecified behaviours (F-6).
- F-4 Firefox look at REQ-GA-158: done by the owner, no change wanted.
- F-7, F-9: stale tables in `implementation-log.md` / `goal.md` Phases and Status lines of `A-272-note.md`, `A-273-note.md`: for the owner.

## Conflict resolutions
None: merging `goal/v4` brought one docs file (`specs/mia/handover-2026-12-06-g-v4-lines.md`).
