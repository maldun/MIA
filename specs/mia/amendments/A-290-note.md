# A-290: the context-graph builder N-6 in the decomposition; deferral TD-150 (G-V4.BUILDER Plan, 2026-11-29)

Status: **drafted (D-531, D-525 (2)); for the owner's install.**

- `decomposition.yaml` (protected): N-6 Context-graph builder (high, child of N-0; subject `ContextGraphBuilder`; no container of its own, D-520) cut into **N-6.1 workflow and node types** (7 tasks, stage 1) and **N-6.2 page** (4 tasks, stage 2): as one leaf about 10 tasks and 4 interfaces. New interfaces **IF-106** builder routes (N-2 → N-6) and **IF-107** record of a builder run (N-6 → N-2); N-6 becomes a consumer of IF-102. Integration: N-6 after N-5 at N-0 (an add-on), N-6.1 before N-6.2 inside N-6.
- `deferred.md` (protected): **TD-150**, spotlighting of the builder's prompt deferred (D-525 (2)); the sign-off box is the owner's.
- Check of the draft (2026-11-29): `decomp_check.py` reports one new error against today's record, IF-106 without a requirement text in `specs/mia/nodes/N-2-backend/requirements.md` (written in Plan step 1b); the 377 other errors exist today already.
- Follows: **A-291** with `contracts/IF-106-builder-routes.md`, `contracts/IF-107-builder-result.md`, their mocks and contract suites, after step 1b.
- Install: `bash tools/apply_amendment_a290.sh` (diff), then `--do`; commit as "plan: A-290 installed"; tick TD-150's sign-off.
