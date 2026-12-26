# IF-410 – Access check, v3

Owner (provider): the agent (MIA's accounts, any other agent's own check)   Consumer: the core's graph web part   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 1 (an object with two functions)   Suite: `tests/acceptance/contract/test_if_410_access_check.py`   Status: Draft (A-321, step 4; v2 A-325; v3 A-367)

The one arrow from the core to the agent (FR-120, D-963): the core declares the port, the agent fills it. The graph web part keeps no accounts; for each request it asks the agent who is logged in and who may change. Shape from the prototype and today's routes (`is_owner(account)` handed to `create_graph_v2_blueprint` and `create_builder_blueprint`, `g.account` from MIA's session).

**v2 (owner 2026-12-14):** the agent hands its check as **one object `access`** with the two operations below. The graph web part takes it in place of `is_owner` and of the session lookup that sets `g.account`:
- `create_graph_v2_blueprint(backend, store, access, allowed_origins, *, live=None, log=None)`
- `create_builder_blueprint(backend, access, allowed_origins, build=None)`

The graph web part holds no accounts module, no account, no password and no session record (REQ-KOK-029); every request is judged by `access` alone. `create_app` of `graph_api_v2` (accounts store, session cookie, `accounts.owner_check`) is MIA's composition and goes to K-mia: MIA builds her `access` from her accounts and hands it in. The routes and answers of IF-104 do not change; the one code that differs is named under Errors.

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `access.account_of(request)` | the request | the account name, or `None` when nobody is logged in | the agent's login (MIA: her session cookie); the core takes the answer as given |
| `access.is_owner(account)` | an account name | `True` or `False` | `True` may change, `False` may read only; reading needs a logged-in account |

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| no account (`account_of` gives `None`) | the web part answers 401 `not_logged_in` (REQ-KOK-027; IF-104 calls this case `unauthenticated`: an agent may translate the code to its own wording, as MIA does in `mia_graph_web.in_mias_words`) | nothing read or changed |
| a write by an account that is not an owner | 403 `not_owner` (IF-104) | nothing changed |
| the check itself raises | the web part answers 500 and changes nothing | nothing changed |

## Golden examples
1. Typical: an owner saves a graph; a second account reads it and cannot save.
2. Failure: no account: 401 on every route.
3. Edge: the agent changes who is owner while the page is open: the next request is judged by the new answer.

## Version history
| Version | Date | Change | Amendment |
|---|---|---|---|
| v1 | 2026-12-13 | first version: `account_of(request)`, `is_owner(account)` | A-321 |
| v2 | 2026-12-14 | the check is handed as one object `access` to `create_graph_v2_blueprint` and `create_builder_blueprint` in place of `is_owner` and the session lookup (`g.account`); the web part keeps no accounts module, account, password or session (REQ-KOK-029); `create_app` is MIA's composition (K-mia). Operations, errors and golden examples unchanged; IF-104 unchanged (HTTP only) | A-325 |
| v3 | 2026-12-22 | reference corrected: `not_logged_in` is the core's code, not IF-104's (IF-104: `unauthenticated`); an agent may translate it. Operations, codes, golden examples and behaviour unchanged from v2 | A-367 |
