# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The stores behind the graph web part, with no web framework.

Which store the configuration names, whether it answers, the read copy beside the live
store and the move of a written graph into that copy. What keeps a copy in step is the
agent's: it hands in an object with `move_graph` and `lag_summary`.
"""

import os
from collections.abc import Callable
from typing import Any, Protocol

from ..json_types import Json
from ..storage import Backend
from .graph_api_constants import STORES, WHY_BEHIND


class Transfer(Protocol):
    """What keeps a read copy in step with the live store (REQ-API-064, 102)."""

    def move_graph(self, source: Any, target: Any, graph_id: str) -> object:
        """Move the versions of a graph the target lacks."""
        ...

    def lag_summary(self, live: Any, copy: Any) -> Json:
        """How far the copy is behind: {"graphs": n, "since": time or None}."""
        ...


def store_setting(cfg: Json) -> str:
    """The store the configuration names: files without a setting (REQ-API-019).

    Any other value stops the start, naming the setting and the value (REQ-API-020).
    """
    value = cfg.get("store", "files")
    if value not in STORES:
        raise ValueError(
            f'the setting "store" must be "files" or "database", not {_shown(value)}'
        )
    return value


def _shown(value: object) -> str:
    if value == "":
        return '""'
    return repr(value) if isinstance(value, str) else str(value)


def reachable(backend: Backend) -> bool:
    """Whether the store answers now.

    Any failure of the backend counts as not answering, so a store that is down never
    breaks a route.
    """
    try:
        backend.ids("graphs")
    except Exception:
        # a file system error, a lost database connection, a driver error: all mean the
        # store cannot be read now
        return False
    return True


def opened(live: Callable[[], Backend]) -> Backend | None:
    """The live store if it answers now, else None.

    `live()` may fail while the store is down (REQ-API-063). A files live store whose
    folder is missing does not answer either: a files backend reads a missing folder as
    an empty store, and a write would make the folder (REQ-API-104).
    """
    try:
        found = live()
    except Exception:
        # an address nobody answers, a lost connection, a driver error: the store does
        # not answer now
        return None
    root = getattr(found, "root", None)
    if root is not None and not os.path.isdir(root):
        return None
    return found if reachable(found) else None


def moved(
    written: Backend,
    copy: Backend,
    graph_id: str,
    log: Callable[[str], object],
    *,
    transfer: Transfer,
) -> str:
    """The `copy` field of a write's answer.

    "moved" once the written graph is in the copy (REQ-API-102), else "behind" with one
    log line naming the graph and why (REQ-API-103); the write stays in the live store
    and the next sync carries it. `move_graph` is looked up when called
    (TR-EDITPLUS-005).
    """
    try:
        transfer.move_graph(written, copy, graph_id)
    except Exception as err:
        # the copy's lock, own versions in the copy, a failing disk: the write is kept
        # either way
        code = getattr(err, "code", None)
        why = WHY_BEHIND.get(code) if isinstance(code, str) else None
        why = why or f"{type(err).__name__}: {err}"
        log(
            f"The graph {graph_id} was written to the live store but not moved into "
            f"the copy: {why}; the next sync carries it"
        )
        return "behind"
    return "moved"


def store_answer(
    backend: Backend,
    store: str,
    live: Callable[[], Backend] | None,
    transfer: Transfer | None,
) -> Json:
    """The answer of GET /store.

    With no copy the fixed fields of REQ-API-022; with a copy the copy is shown, the
    live store asked now (REQ-API-064).
    """
    up = reachable(backend)
    lag: Json = {"graphs": 0, "since": None}
    if live is None or transfer is None:
        shown, live_up = "live", up
    else:
        shown, found = "copy", opened(live)
        if found is not None and up:
            try:
                lag = transfer.lag_summary(found, backend)
            except Exception:
                # the live store went away while it was read: answered as not
                # reachable, like `opened`
                found = None
        live_up = found is not None
    return {
        "store": store,
        "reachable": up,
        "shown": shown,
        "live_reachable": live_up,
        "lag": lag,
    }
