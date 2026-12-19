# IF-406 – Core set-up, v2

Owner (provider): the core (K-core)   Consumers: every agent (MIA's wiring, K-hello)   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 2 (an in-memory store and a scripted model behind the real function)   Suite: `tests/acceptance/contract/test_if_406_core_setup.py`   Status: Draft (A-321, step 4; v2 A-325)

One call builds the core's services from an agent's settings (FR-115). It replaces the wiring that `web_app.py` does at import time (finding 5). Python call; shapes from the prototype round 01 (`kokoro_setup.py`). Nothing of MIA, the web interface or the voice is imported by it.

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `build(settings=None, *, model=None, tables=(), parts=(), access=None)` | `settings` a dict (below); `model` any object with `chat(messages, schema, model, profile, options) -> text` (IF-409), a scripted one in tests; `tables` a list of the agent's table sets and `parts` a list of its `AgentParts` (IF-407); `access` the agent's access check, one object with `account_of(request)` and `is_owner(account)` (IF-410 v2) | a `Services` value | every argument is optional; without `model` an Ollama model is built from the settings (the `ollama` package is imported only then) |

**Settings** (all optional; names as MIA's configuration where it has one): `root` (base of relative paths, default the core's folder), `data_dir` (default `data`), `skills_dir`, `library_dir`, `runs_dir`, `store` (`files` or `database` with `database_url`, IF-411), `version`, `llm_options`, `version_light`, `llm_options_light`, `version_tiny`, `llm_options_tiny`, `default_profile`, `keep_alive`, `ollama_host`, `address`, `port`, `author` (who writes the graphs, default `agent`), `trusted_code` (v2: default `True`, MIA unchanged; `False` refuses every trusted transform of this agent, REQ-KOK-045; untrusted transforms keep their own rules).

**`Services`** holds: `settings`, `backend`, `store` (IF-102), `model` (IF-409), `profiles` (IF-409), `graphs`, `library`, `workflows` (IF-203), `toolbox`, `core` (IF-202: `core.run(skill, inputs, started_by=...)`), `harness` (IF-105), `reader` and `writer` (the graph services without HTTP, IF-104), `builder_runs`, `build_context` and `read_context` (IF-408), `access` (IF-410 v2, handed to the graph web part; without one nobody is logged in and nobody is owner).

**No shared state between two builds (D-973, proposal over the prototype):** the parts and tables an agent passes belong to the `Services` value that `build` returns. Two builds in one process do not see each other's parts or tables, and `build` changes no module-level variable. (The prototype still switches off the default registrations through module globals; the seam removes that.)

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| `store` is neither `files` nor `database`, or `database` without `database_url` | `ValueError` naming the setting | nothing opened |
| a table of `tables` has the name of a core table or of another set | `ValueError("tables of another set: …")` | nothing registered |
| no `model` and the `ollama` package is missing | `ImportError` | nothing opened |
| v2: a trusted transform is run while `trusted_code` is `False` | `ToolboxError("trusted_code_off")`, as the refusal of an untrusted transform (`untrusted`) | the transform did not run; nothing changed |

## Bounds
| Quantity | Bound | Source |
|---|---|---|
| time of `build` on the files store, scripted model | no bound proposed | Plan decides with the measure of HR-016 |

## Golden examples
1. Typical: `build({"data_dir": tmp}, model=scripted)` returns services; `core.run` of a stored skill gives its answer; `store.put` then `store.get` returns the version 1 (the hello agent, six steps).
2. Failure: `build({"store": "database"})` raises `ValueError` naming `database_url`; no file is created.
3. Edge: two builds in one process with different `parts` each see only their own functions; after both, no module of MIA, Flask or the voice is loaded (the import scan of HR-018).
4. v2, edge: `build({"trusted_code": False}, model=scripted)`; the agent's trusted transform is refused with `trusted_code_off`, its untrusted transform runs under the untrusted rules (no internet, its budgets); the behaviour is checked on the real core by TC-KOK-012, the mock only keeps the setting.

## Version history
| Version | Date | Change | Amendment |
|---|---|---|---|
| v1 | 2026-12-13 | first version | A-321 |
| v2 | 2026-12-14 | the setting `trusted_code` (default `True`) and its error row; the access check is one object `access` (IF-410 v2) in place of `is_owner`; golden example 4. Examples 1 to 3 and the other errors unchanged | A-325 |
