# IF-406 – Core set-up, v3

Owner (provider): the core (K-core)   Consumers: every agent (MIA's wiring, K-hello)   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 2 (an in-memory store and a scripted model behind the real function)   Suite: `tests/acceptance/contract/test_if_406_core_setup.py`   Status: Draft (A-321, step 4; v2 A-325; v3 A-356)

One call builds the core's services from an agent's settings (FR-115). It replaces the wiring that `web_app.py` does at import time (finding 5). Python call; shapes from the prototype round 01 (`kokoro_setup.py`). Nothing of MIA, the web interface or the voice is imported by it.

v3: the set-up is made of small public parts. `build` is the default composition (it opens what the settings name, then composes); an agent that has objects of its own (a backend that opens later, a second store, a library at its own paths, more arguments of the core) makes them itself and calls `make_services`, the same function `build` ends in, so one code path builds the services of every agent. `build` is unchanged.

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `build(settings=None, *, model=None, tables=(), parts=(), access=None)` | `settings` a dict (below); `model` any object with `chat(messages, schema, model, profile, options) -> text` (IF-409), a scripted one in tests; `tables` a list of the agent's table sets and `parts` a list of its `AgentParts` (IF-407); `access` the agent's access check, one object with `account_of(request)` and `is_owner(account)` (IF-410 v2) | a `Services` value | every argument is optional; without `model` an Ollama model is built from the settings (the `ollama` package is imported only then); v3: signature and behaviour unchanged from v2, it is the default composition of the parts below |
| `open_backend(settings, root)` | the settings dict, the base folder of relative paths | an IF-102 backend: files in `data_dir`/`db` (`store` `files`), or PostgreSQL (`store` `database` with `database_url`, IF-411) | v3: public; the step of `build` that opens the backend. `ValueError` as in Errors; psycopg is imported only for `database` |
| `make_services(*, settings, backend, store, model, profiles, library, registry, access, runs_dir, skills_dir, graphs=None, core_options=None, workflow_options=None, toolbox_options=None)` | objects the caller made: `backend` an IF-102 backend (where the graph services work; it may be one that is not open yet, `make_services` neither opens nor uses it); `store` the Storage the workflow library keeps its records on (it may be on another backend than `backend`: an agent keeps its votes and accounts on files and its graphs on a database); `model` (IF-409) and `profiles` (IF-409); `library` a `Library`; `registry` the agent's `Registry` (IF-407); `access` one object with `account_of(request)` and `is_owner(account)` (IF-410 v2); `runs_dir`, `skills_dir` folders; `graphs` the `GraphModel` the core runs stored skills from (default: one on `store`, with the setting `author`); `core_options`, `workflow_options`, `toolbox_options` dicts of more keyword arguments of the core (IF-202: `sandbox`, `tool_calls`, `functions`, ...), of the workflow library (IF-203: `pins`, `graphs`, ...) and of the toolbox (`events`, `trusted_code`), each default none | the same `Services` value as `build` | v3: public; `build` is `open_backend`, a `Storage`, the profiles and the model of the settings and a `Library` at the default paths, then this call. Nothing is opened, read or written in the call (a database that does not answer does not stop it), no module-level variable changes, and two calls share nothing. An option that names an argument `make_services` sets itself (`model`, `graph_store`, `registry` of the core; `is_owner` of the library; `trusted_code` of the toolbox) replaces it for that part |
| `NoAccess()` | – | an access check for an agent without one | v3: public; `account_of` gives `None`, `is_owner` gives `False`; the default of `access` in `build` |

**Settings** (all optional; names as MIA's configuration where it has one): `root` (base of relative paths, default the core's folder), `data_dir` (default `data`), `skills_dir`, `library_dir`, `runs_dir`, `store` (`files` or `database` with `database_url`, IF-411), `version`, `llm_options`, `version_light`, `llm_options_light`, `version_tiny`, `llm_options_tiny`, `default_profile`, `keep_alive`, `ollama_host`, `address`, `port`, `author` (who writes the graphs, default `agent`), `trusted_code` (v2: default `True`, MIA unchanged; `False` refuses every trusted transform of this agent, REQ-KOK-045; untrusted transforms keep their own rules).

**`Services`** holds: `settings`, `backend`, `store` (IF-102), `model` (IF-409), `profiles` (IF-409), `graphs`, `library`, `workflows` (IF-203), `toolbox`, `core` (IF-202: `core.run(skill, inputs, started_by=...)`), `harness` (IF-105), `reader` and `writer` (the graph services without HTTP, IF-104), `builder_runs`, `build_context` and `read_context` (IF-408), `access` (IF-410 v2, handed to the graph web part; without one nobody is logged in and nobody is owner).

**No shared state between two builds or two compositions (D-973, proposal over the prototype; v3: also two `make_services` calls):** the parts and tables an agent passes belong to the `Services` value that `build` returns. Two builds (or two `make_services` calls) in one process do not see each other's parts or tables, and neither changes a module-level variable. (The prototype still switches off the default registrations through module globals; the seam removes that.)

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| `store` is neither `files` nor `database`, or `database` without `database_url` | `ValueError` naming the setting | nothing opened |
| a table of `tables` has the name of a core table or of another set | `ValueError("tables of another set: …")` | nothing registered |
| no `model` and the `ollama` package is missing | `ImportError` | nothing opened |
| v2: a trusted transform is run while `trusted_code` is `False` | `ToolboxError("trusted_code_off")`, as the refusal of an untrusted transform (`untrusted`) | the transform did not run; nothing changed |
| v3: `make_services` is given a backend that is not open (a database that does not answer) | no error in the call | nothing was opened or used; a service that uses the backend later fails as a lost connection does, the others work |

## Bounds
| Quantity | Bound | Source |
|---|---|---|
| time of `build` on the files store, scripted model | no bound proposed | Plan decides with the measure of HR-016 |

## Golden examples
1. Typical: `build({"data_dir": tmp}, model=scripted)` returns services; `core.run` of a stored skill gives its answer; `store.put` then `store.get` returns the version 1 (the hello agent, six steps).
2. Failure: `build({"store": "database"})` raises `ValueError` naming `database_url`; no file is created.
3. Edge: two builds in one process with different `parts` each see only their own functions; after both, no module of MIA, Flask or the voice is loaded (the import scan of HR-018).
4. v2, edge: `build({"trusted_code": False}, model=scripted)`; the agent's trusted transform is refused with `trusted_code_off`, its untrusted transform runs under the untrusted rules (no internet, its budgets); the behaviour is checked on the real core by TC-KOK-012, the mock only keeps the setting.
5. v3, edge: an agent makes a files `Storage` for its votes, a lazy backend that is not up for its graphs, its own `Library` and a `Registry`, and calls `make_services(...)` with `core_options={"functions": {...}}` and `workflow_options={"pins": ...}`; the call returns without touching the lazy backend, the core has the agent's functions, and a second composition in the same process sees none of them. `build(settings, model=m)` still returns the same fields (checked by the unit tests of `kokoro_setup`; the mock keeps `build` only).

## Version history
| Version | Date | Change | Amendment |
|---|---|---|---|
| v1 | 2026-12-13 | first version | A-321 |
| v2 | 2026-12-14 | the setting `trusted_code` (default `True`) and its error row; the access check is one object `access` (IF-410 v2) in place of `is_owner`; golden example 4. Examples 1 to 3 and the other errors unchanged | A-325 |
| v3 | 2026-12-20 | the set-up's parts are public (`make_services`, `open_backend`, `NoAccess`); `build` unchanged (v2 signature), it is the default composition; error row and golden example 5 | A-356 |
