# A-358 – TC-RUN-065 follows the Core into make_services

G-V4.KOKORO.SEAMS T-05 (`0db95306`). `web_app.py` no longer calls `Core(...)` itself: its Core is built inside the set-up's `make_services(..., graphs=graph_model.live_store(_live_store))`. The protected source check `core_store_call` of `tests/acceptance/test_migration_run.py` (TC-RUN-065, REQ-RUN-065) looked for `Core(..., graph_store=live_store(...))` in `web_app.py` and fails (`(None, []) != ('live_store', [])`). The behaviour is unchanged: her Core still gets `live_store(_live_store)`, and `graph_store` is assigned nowhere else.

## What changes (1 file, the helper only)
`core_store_call` also accepts a `make_services(...)` call with `graphs=` as the call that sets the Core's graph store (`graph_store=` of `Core` as before); the docstring says so. The "other assignments of core.graph_store" part is unchanged.

## Validity (a detached checkout of the branch head, 2026-12-20)
- Installed check on the head: 1 failure (TC-RUN-065). With the draft: 8 tests OK. Planted (`core.graph_store = None` appended to `web_app.py`): the check fails again.
