# IF-408 – Context graphs: build, confirm, read, v1

Owner (provider): the core (K-core)   Consumers: every agent; the graph web part (IF-104, IF-106)   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 3 (a scripted builder, stored context graphs in memory)   Suite: `tests/acceptance/contract/test_if_408_context_graphs.py`   Status: Draft (A-321, step 4)

Build a context graph from a document, whose items wait for confirmation, and read only the confirmed ones (FR-112). The builder's run state moves from the web module into the core (finding 14); the HTTP routes IF-106 and the record IF-107 stay as they are and translate to these calls. Shapes from the prototype (`graph_service.BuilderRuns`, `context_builder.core_build`, `read_context`).

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `build_context(name, data, graph_items, model="light")` | the document's file name, its bytes, the items already in the graph `[(id, name)]`, `light` or `full` | the IF-107 record | runs the stored builder workflow as a logged skill (replayable); a run that does not end `done` raises |
| `builder_runs.start(name, data, graph_id, model, account)` | as above plus the context graph and the account | a run id | checks the document first; the run goes on in the background; one new version of the graph holds the accepted proposals marked `proposed`; two runs on one graph never overwrite each other |
| `builder_runs.result(run)` | a run id | `{"state": "running"}`, `{"state": "done", "result", "graph", "version"}`, `{"state": "failed", …}`, or `None` for a run nobody started | state in memory |
| `read_context(descriptor, question)` | `descriptor` `{"graph", "version"?, "budget"?}` | `{"event": {"graph", "version", "items", "tokens"}, "text", "items"}` | only confirmed items (no `proposed` mark), best word overlap with the question first, as many as fit the smaller of the descriptor's and the graph header's budget (tokens = characters / 4, rounded up); ties keep the graph's order |

Confirmation of a proposed item is a change of the context graph through the graph writer (IF-104 route 9 or the core's writer): the `proposed` mark is removed in a new version; there is no separate operation.

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| a document the builder refuses (type, size) | `BuilderRefused(422, code, detail)` | no run started |
| unknown graph or a graph that is not a context graph | `BuilderRefused(404, "unknown_graph")` | no run started |
| a model other than `light` or `full` | `BuilderRefused(422, "bad_model")` | no run started |
| no builder wired | the run fails with `no_builder` | the graph is unchanged |
| no graph store | `ValueError` from `read_context` | nothing read |
| the save of the proposals is refused by the rules of the context kind | the run is `failed`, with the rule | the graph is unchanged |

## Golden examples
1. Typical: a document builds proposals; the graph has a new version with items marked `proposed`; `read_context` returns none of them; after the owner confirms one, it is returned.
2. Failure: a `.docx` is refused with 422 and its code; no run exists.
3. Edge: a budget smaller than the first item's cost returns an empty `items` and `tokens == 0`.
