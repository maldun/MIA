# IF-411 – Database server, v1

Owner (provider): the database server, outside every agent (D-971, external, like IF-103)   Consumer: the core's storage layer (the connector)   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 3 (a throw-away PostgreSQL 16 under podman, as `tools/contract_postgres.sh` starts it)   Suite: the IF-102 contract suite run against the server (`MIA_DB_PYTHON=… bash tools/contract_postgres.sh`)   Status: Draft (A-321, step 4)

What the core relies on from the shared database server. It is shared by every agent on the host; the core holds only the connector (storage layer, backends, core tables with their schema files). Several agents on one server each keep their records apart (IF-407, FR-121). Facts from `storage_postgres.py`.

## What the core relies on
| Need | What the server provides | Notes |
|---|---|---|
| a connection | a PostgreSQL 16 server reachable by `database_url`, psycopg 3, autocommit | the setting `store=database` (IF-406); a lost connection is opened again on the next call |
| the schema | the core applies its schema files at start (idempotent) | the server holds no schema of any agent that the core did not apply |
| one immutable version per write | a unique key on table, record and version; a second writer of the same version is refused | `append` raises `conflict` (IF-102) |
| change notices across instances | `LISTEN` and `NOTIFY` on the channel `mia_changes` | every instance of every agent on the server receives them; the core delivers to its own agent only (IF-407 name space) |

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| the server does not answer at start | `build` fails with the driver's `OperationalError` named in the message | nothing opened |
| the server goes away while running | the call fails; the listener reconnects by itself | nothing half-written (one statement per write) |
| two writers of the same version | `conflict` | exactly one version written |

## Golden examples
1. Typical: two instances on one server; a write by one is heard by the other through `mia_changes`.
2. Failure: the second of two simultaneous writes of version 3 is refused with `conflict`.
3. Edge: two agents with a table of the same name keep separate records on one server (IF-407).
