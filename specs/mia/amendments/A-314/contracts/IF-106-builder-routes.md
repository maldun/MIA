# IF-106 – Context-graph build route, v1

Owner (provider): N-2 Backend (realised by N-2.1 API and accounts)   Consumers: N-6 Context-graph builder (the command, N-6.2) and N-5 Graph app ('Build from file' in the editor)   Decided by: N-0   Mock complexity: 3 (a stateful fake: runs that are running and then done, graphs whose versions grow)

Added by A-290 and A-291 (G-V4.BUILDER, D-531, D-534, D-536). One build route used by the command and the editor alike: a document in, a builder run started; its state and result out; on success one new version of the chosen context graph with the proposals as items marked proposed. REST with the backend's session (the cookie `mia_session` of IF-104); the Python mock is an in-process object with the same operations. Requirements: IF-106, REQ-API-090 to 095, REQ-CGB-007, 008.

## Routes (operations of the mock)
| Route | Operation | Input | Output | Notes |
|---|---|---|---|---|
| `POST /api/builder/runs` (multipart: `file`, `graph`, `model`) | `start(session, name, data, graph, model="light")` | file name, file bytes, context graph ID, `light` or `full` | `202 {"run": id}` | checks before any run: format, text, graph, model |
| `GET /api/builder/runs/<run>` | `result(session, run)` | run ID | `200 {"state": "running"}` or `{"state": "done", "result": IF-107 record, "graph": id, "version": n}` or `{"state": "failed", "error": text}` | `done` only after the new version is saved |
| – | `graph(session, graph)` (test reading only; the real side reads through IF-104) | context graph ID | `{"version", "header": {"categories", "relations"}, "nodes", "edges"}` of the newest version | |

No route for manual items (REQ-API-094): they are added in the editor (IF-104).

## Saved form (REQ-API-092, 093)
For each accepted proposal of the run, the new version holds:
- an `item` as a step `{"type": "item", "name", "source", "proposed"}`, a `definition` as `{"type": "definition", "term", "definition", …}`, a `fact` as `{"type": "fact", "statement", …}`;
- a `relation` as a connection from the step of its `source` name to the step of its `target` name with `{"relation", "source", "proposed"}`; a missing end step is added as an `item` marked proposed;
- `source` = `"<file name>: <first passage>"` (a source note, rule C6 of IF-301 v6);
- `proposed` = `{"run", "document", "sha256", "passages", "passage_match", "original"}` with `passage_match` the proposal's list of the IF-107 record (v1: one entry per passage, A-314) and `original` the proposal as in the IF-107 record.
The header of the same version gains every category (`item` with field `name`; `definition` with `term`, `definition`; `fact` with `statement`; each with the optional field `proposed` of input `json`) and every relation (`{"name", "from": ["item"], "to": ["item"]}`) the proposals need and the header lacks. The new version passes the rules of the context kind (IF-301 v6).

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| no session | `401 unauthenticated` | nothing started |
| a session of a user who is not the owner | `403 forbidden` | nothing started |
| file name not ending in `.txt`, `.md`, `.pdf` | `422 unknown_format` (detail: "accepted: .txt, .md, .pdf") | nothing started, no run record |
| text empty after removing white space (a scanned PDF) | `422 no_text` | as above |
| `.txt` or `.md` not UTF-8 | `422 not_utf8` | as above |
| graph unknown or not of the kind `context` | `404 unknown_graph` | as above |
| `model` other than `light` or `full` | `422 bad_model` | as above |
| unknown run ID | `404 unknown_run` | – |

## Golden examples
1. Typical: the owner starts `doc.md` (fixed) into `ctx.t` (version 1, empty header) with `light`; the first `result` answers `running`, the next `done` with the `fixed` record of IF-107, `version` 2; version 2 holds 31 steps (25 items, 3 definitions, 3 facts) and 6 connections, each marked `proposed` with the run, `doc.md`, its SHA-256 and the passages; the header holds `item`, `definition`, `fact` and the relations of the proposals; version 1 is unchanged.
2. Refusals: `notes.docx` is `unknown_format`, an empty `.md` is `no_text`, a Latin-1 `.txt` is `not_utf8`, `ctx.none` is `unknown_graph`, model `huge` is `bad_model`; after each the graph's version is still 1.
3. Access: the same start with another user's session is `403`, without a session `401`.
4. Flagged: `inject.md` gives `done` with `result.flag.found` true; the version's items are marked proposed like any others (nothing confirmed).

## Change log
| Version | Date | Change |
|---|---|---|
| v0 | 2026-11-29 (draft, A-291) | first version |
| v1 | 2026-12-05 (A-314) | the saved mark `proposed` holds `passage_match` (REQ-GA-210); marks written before have none |
