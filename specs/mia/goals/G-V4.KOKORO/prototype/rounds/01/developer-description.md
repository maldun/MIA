# Developer description: build an agent on the core (NFR-029, draft, prototype round 01)

Status: Prototype draft (reviewable, no product guarantee) · Written from what `prototype/hello_agent.py` does today, in the flat layout, before any folder move. Names will change with the package name (`mia_kokoro`, D-966); the shape should not.

## What you get
The core keeps and runs workflows and context for any agent: a versioned store, a model with a turn queue, graphs with their rules, a runner for skills, the context builder, and the evaluation harness. It knows no persona, no voice, no web interface and no account. Your agent is whatever you register on top.

## Build it in six steps
1. **Call one function.** `services = kokoro_setup.build(settings, model=..., tables=[...], parts=[...])`. Settings are a plain dict (`data_dir`, `skills_dir`, `library_dir`, `store` = `files` or `database`, `version`, `version_light`, ...). Import `kokoro_setup` before other core modules; it switches MIA's default registrations off for the process.
2. **Give it a model.** Anything with `chat(messages, schema, model, profile, options) -> text`. Without one, an Ollama model is built from the settings through `ModelProfiles` (a value: profile name to model and options; `switch(name)` is the model switch). A scripted model is the way to test.
3. **Add your own tables.** `storage.TableSet(name, {table: {"versioned": True, "deletable": False}}, validate, categories)`. The core's tables (graphs, versions and edit log, snapshots, transforms and trust, runs, reports) are always there; yours are validated by your `validate(table, doc)`.
4. **Add your own functions and evaluation targets.** `agent_registry.AgentParts(name, functions={...}, targets=lambda harness: {"kind": fn})`. Functions are what library nodes call by name; a target scores one case of a suite of your own kind.
5. **Write skills and pipelines as files** (`skills/*.md`, `library/pipelines`, `library/nodes`) and run them: `services.core.run("verify_claim", inputs)`. A skill whose graph is stored runs from the store; `graph_import.import_skill` stores one from its pipeline.
6. **Use the services.** `services.reader` and `services.writer` read, check and save graphs with their rule reports and records of changes (`graph_edit` holds the pure edit semantics: `derive`, `apply_change`, `restore_version`); `services.builder_runs` builds a context graph from a document (proposals only); `services.read_context(descriptor, question)` reads confirmed items within a budget; `services.harness.run(suite)` evaluates; `services.toolbox` and `services.workflows` hold transforms and snapshots.

## Rules every agent lives by
- The core never imports your agent. You never import MIA's modules; if you need something the core lacks, that is a finding for the core, not a copy.
- Nodes talk through interfaces only: store (IF-102), model (IF-103), graph services (IF-104's logic without the routes), builder (IF-106, IF-107), harness (IF-105).
- Trusted transforms run with `exec` in your process (NFR-030). Untrusted text (documents, web pages, model output) is data and never gives a step new tools.
- The same store holds every agent's records; versions are immutable; a refused write consumes no version.

## Run the example
`/home/maldun/prog/Python/venvs/mia312/bin/python prototype/hello_agent.py` (scripted model, temporary files store, no network). It stores a graph and runs it, saves a changed version and shows a rule break refused, builds a context graph from one document, confirms an item and reads it back, evaluates three cases and opens the store with one table of its own.

## Not in this draft
Package layout and name, the version it pins, the trust rules for several agents on one store (FR-117 to FR-119), the web part (see the graph-pages walk-through), one register for tables, functions and targets (today two: `storage.register_tables` and `agent_registry`).
