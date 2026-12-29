# IF-410 – Access check, v1

Owner (provider): the agent (MIA's accounts, any other agent's own check)   Consumer: the core's graph web part   Decided by: N-0 (G-V4.KOKORO)   Mock complexity: 1 (a function)   Suite: `tests/acceptance/contract/test_if_410_access_check.py`   Status: Draft (A-321, step 4)

The one arrow from the core to the agent (FR-120, D-963): the core declares the port, the agent fills it. The graph web part keeps no accounts; for each request it asks the agent who may read and who may change. Shape from the prototype and today's routes (`is_owner(account)` handed to `create_graph_v2_blueprint` and `create_builder_blueprint`, `g.account`).

## Operations
| Name | Input | Output | Notes |
|---|---|---|---|
| `account_of(request)` | the request | the account name, or `None` when nobody is logged in | the agent's login; the core takes the answer as given |
| `is_owner(account)` | an account name | `True` or `False` | `True` may change, `False` may read only; reading needs a logged-in account |

## Errors
| Condition | Signal | What the consumer may rely on afterwards |
|---|---|---|
| no account | the web part answers 401 `not_logged_in` (IF-104) | nothing read or changed |
| a write by an account that is not an owner | 403 `not_owner` (IF-104) | nothing changed |
| the check itself raises | the web part answers 500 and changes nothing | nothing changed |

## Golden examples
1. Typical: an owner saves a graph; a second account reads it and cannot save.
2. Failure: no account: 401 on every route.
3. Edge: the agent changes who is owner while the page is open: the next request is judged by the new answer.
