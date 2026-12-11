# Walk-through: another agent switches on the graph pages (FR-120, mock-up level, no code)

Status: Prototype draft, text only. Nothing was built for this; it says what the second agent would do with the pieces that exist after the seams of round 01.

## What the pages are
The graph pages are the static app in `graph_app/` (list, drawing, history, editor, context view, builder upload). They talk only to HTTP routes under `/api/v2` (graph routes, kinds, toolbox, store) and `/api/builder` (runs). They have no accounts of their own.

## What the agent needs
1. **The core's services** from `kokoro_setup.build(...)`: the store, the graph reader and writer, the builder runs. After the seams these are Flask-free (`graph_edit`, `graph_service`).
2. **The web part**: `graph_api_v2.create_graph_v2_blueprint(backend, store, is_owner, allowed_origins)` and `create_builder_blueprint(backend, is_owner, allowed_origins, service=services.builder_runs)`. They only translate HTTP to the service calls. Today they live in a Flask module of the core; D-963 makes them the core's optional web part.
3. **The agent's own guard**: the routes ask `g.account` and `is_owner(account)`; the agent supplies a login, the session and the owner rule. The pages keep no accounts, so the agent decides who may read and who may change. A write also needs an allowed `Origin`.

## The steps
1. Build the services (the agent's tables, parts and model as in the developer description).
2. Create a Flask app, install the agent's own guard so that `g.account` is set, register the two blueprints with the agent's `is_owner` and its list of allowed origins.
3. Serve `graph_app/` as static files at a path of the agent's choice (MIA serves it from a small container; the test server uses `/graph/`). The page finds the API under `/api/v2` on the same host.
4. Seed a graph (for example from a skill with `graph_import.import_skill`) and open the page: the list shows it, the drawing opens, a save creates a new version, a broken rule is refused with its report.

## What the agent gets for free, and what it must not expect
- Free: listing, drawing, versions and the record of changes, restore, the rule report, the toolbox list, the builder upload and its proposals, the confirmation of items.
- Not free: login and accounts (the agent's), look and feel beyond the page (as is), a second set of pages for the agent's own record types (outside FR-120).

## Open for Plan
- Where the web part lives in the package (core extra or separate), and who owns the pages' version.
- Whether the guard moves into the web part as an interface (IF) with a mock, so that two agents can be tested with one guard suite.
