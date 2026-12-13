# IF-407 – Agent registration, v1

Owner (provider): the core (K-core)   Consumers: every agent   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 1 (plain values)   Suite: `tests/acceptance/contract/test_if_407_agent_registration.py`   Status: Draft (A-321, step 4)

What an agent hands to the core from outside (FR-114): its functions for the library nodes, its evaluation targets, its record tables. The core names none of them. Values are passed to the set-up (IF-406), not registered in a module-level list (D-973). Shapes from the prototype (`agent_registry.py`, `storage.TableSet`).

## Operations (values)
| Name | Fields | Notes |
|---|---|---|
| `AgentParts(name, functions=None, targets=None)` | `name` the agent's name; `functions` `{name: callable}` the library nodes may call (for example `converse`); `targets` a callable `targets(harness) -> {suite kind: function(case, variant, suite) -> (status, output)}` | one value per agent; handed to `build(parts=[…])` |
| `TableSet(name, definitions, validate, categories=(), namespace=None)` | `definitions` `{table: {"versioned": bool, "deletable": bool}}`; `validate(table, doc) -> None or {"rule", "detail"}`; `categories` the vote-like categories the set offers; **[proposal, D-972]** `namespace` | handed to `build(tables=[…])` or `Storage(backend, tables=[…])` |
| `services.functions()`, `services.targets()` | – | what the services see after the build: the union over the agent's parts |

**Name space (proposal, D-972, FR-121):** an agent's own records are kept apart from the records of another agent that uses the same table name and the same store. `namespace=None` means the agent's `name`; `namespace=""` (empty) means no prefix: MIA's setting, so her records keep their names and stored form, no conversion (FR-118). Another agent's records are stored under `<namespace>` + the table name; the agent addresses them by the plain table name. The core's own tables (graphs, versions, edit records, arrangements, snapshots, transforms and trust, context graphs, runs, reports, source trust) are shared by every agent. A change notice (IF-102 `subscribe`) of an agent's own table reaches that agent only. How the backend spells the name space is left to the low-level spec.

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| a table name that a core table or another set of the same build already holds | `ValueError("tables of another set: …")` | nothing registered |
| the same agent `name` twice in one build | the second is ignored | the first stays |
| a record that `validate` refuses | `StorageError("invalid", rule, detail)` (IF-102) | nothing stored |
| a table nobody defines | `ValueError("not a table of the Storage layer: …")` (IF-102 `unknown_table` on the store) | nothing changed |

## Golden examples
1. Typical: an agent registers a table `notes` and a function `echo`; a library node calls `echo`; a `put` into `notes` validates and stores version 1.
2. Failure: a table set that defines `graphs` is refused with `tables of another set: graphs`.
3. Edge: two agents on one store each keep a `memory` record with the same id: each reads only its own, both read the same graph, and a change of one's `memory` does not notify the other (OC-2, HR-009).
