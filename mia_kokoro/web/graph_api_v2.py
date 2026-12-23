# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The graph API of the stored form for the graph pages (IF-104 v2, IF-106).

The HTTP routes under /api/v2 of contracts/IF-104-graph-api.md and the build routes.
They stand beside the v1 routes of graph_api.py, which stay unchanged (REQ-API-030).
The graph web part keeps no accounts: every request is judged by the agent's access
object (IF-410). Every v2 route needs an account (REQ-API-045); a change also needs an
allowed Origin (REQ-API-047) and the owner. The backend is the store the configuration
names (files or PostgreSQL, REQ-API-018); while it does not answer, every graph route
says store_unreachable and changes nothing (REQ-API-050). With a copy set the routes
read the copy and write the live store; after each write the written graph is moved into
the copy before the answer, which says `copy: "moved"` or `"behind"` (REQ-API-066, 102,
103; IF-104 v3 as A-270 changed it).
"""

import logging
from collections.abc import Callable
from typing import Any, TypedDict, Unpack

from flask import Blueprint, g, jsonify, request
from flask.typing import ResponseReturnValue

from .. import graph_profiles
from ..graph_edit import NotFoundError, RefusedError
from ..graph_service import BuilderRefusedError, BuilderRuns, GraphReader, GraphWriter
from ..json_types import Json
from ..storage import Backend
from .access import AccessCheck, judge
from .graph_api_constants import (
    HTTP_ACCEPTED,
    HTTP_FORBIDDEN,
    HTTP_NOT_FOUND,
    HTTP_UNAVAILABLE,
    OPEN_ROUTES,
    WRITES,
)
from .stores import Transfer, moved, opened, reachable, store_answer, store_setting

__all__ = [
    "BuilderRuns",
    "CopyOptions",
    "GraphReader",
    "GraphWriter",
    "create_builder_blueprint",
    "create_graph_v2_blueprint",
    "store_setting",
]

# the origins of the page, asked at each change
Origins = Callable[[], object]


class CopyOptions(TypedDict, total=False):
    """With a read copy set: `backend` is the copy and `live()` opens the live store.

    Attributes:
        live: opens the live store, which the writes go to (D-544).
        transfer: what moves a written graph into the copy and says how far it lags;
            needed with `live`.
        log: takes the line of a move that did not run (REQ-API-103).
    """

    live: Callable[[], Backend] | None
    transfer: Transfer | None
    log: Callable[[str], object] | None


def _error(status: int, code: str, **fields: Any) -> ResponseReturnValue:
    return jsonify({"error": code, **fields}), status


def _bad_origin(allowed_origins: Callable[[], Any]) -> bool:
    """A change from a page that is not one of the agent's.

    Checked before the access check, so a foreign page learns nothing (TC-API-024).
    """
    return (
        request.method in WRITES
        and request.headers.get("Origin") not in allowed_origins()
    )


class _Routes:
    """The v2 routes on one backend, the reader and the writers they share."""

    def __init__(self, backend: Backend, store: str, chosen: CopyOptions) -> None:
        self.backend, self.store = backend, store
        self.live = chosen.get("live")
        self.transfer = chosen.get("transfer")
        if self.live is not None and self.transfer is None:
            raise ValueError("a read copy needs `transfer`, which keeps it in step")
        self.log = chosen.get("log") or logging.getLogger(__name__).warning
        self.reader = GraphReader(backend)
        # the live store's writer, made once the live store has answered
        self.writers: dict[int, GraphWriter] = {}

    def written(self) -> Backend | None:
        """The store the writes go to; with a copy the live store if it answers."""
        return self.backend if self.live is None else opened(self.live)

    def answers(self, *, write: bool) -> bool:
        """Whether the route of this request has a store that answers."""
        if request.endpoint in OPEN_ROUTES:
            return True
        target = self.written() if write else self.backend
        return target is not None and reachable(target)

    def writer(self, target: Backend) -> GraphWriter:
        if id(target) not in self.writers:
            reader = self.reader if target is self.backend else GraphReader(target)
            self.writers[id(target)] = GraphWriter(target, reader)
        return self.writers[id(target)]

    def kept(
        self, action: Callable[[GraphWriter], Json], graph_id: str
    ) -> ResponseReturnValue:
        """A write route's answer: `action(writer)` on the store the writes go to.

        With a copy set the written graph (the answer's `graph`, else `graph_id`) is
        then moved into the copy and the answer says so (REQ-API-066, 102, 103). A
        refusal raises before any move.
        """
        target = self.written()
        if target is None:
            return _store_unreachable()
        answer = action(self.writer(target))
        if self.live is not None and self.transfer is not None:
            answer["copy"] = moved(
                target,
                self.backend,
                answer.get("graph", graph_id),
                self.log,
                transfer=self.transfer,
            )
        return jsonify(answer)

    def me(self) -> ResponseReturnValue:
        return jsonify({"user": g.graph_account, "owner": g.graph_owner})

    def store_route(self) -> ResponseReturnValue:
        return jsonify(store_answer(self.backend, self.store, self.live, self.transfer))

    def check(self, graph_id: str) -> ResponseReturnValue:
        target = self.written()
        if target is None:
            return _store_unreachable()
        return jsonify(self.writer(target).check(graph_id, _body()))

    def save(self, graph_id: str) -> ResponseReturnValue:
        return self.kept(lambda w: w.save(graph_id, _body(), g.graph_account), graph_id)

    def restore(self, graph_id: str) -> ResponseReturnValue:
        return self.kept(
            lambda w: w.restore(graph_id, _body(), g.graph_account), graph_id
        )

    def save_arrangement(self, graph_id: str) -> ResponseReturnValue:
        return self.kept(
            lambda w: w.save_arrangement(graph_id, _body(), g.graph_account),
            graph_id,
        )

    def copy_step(self, graph_id: str) -> ResponseReturnValue:
        return self.kept(
            lambda w: w.copy_step(graph_id, _body(), g.graph_account), graph_id
        )

    def list_graphs(self) -> ResponseReturnValue:
        return jsonify(self.reader.list_graphs())

    def read_graph(self, graph_id: str) -> ResponseReturnValue:
        version = request.args.get("version")
        if version is not None and (not version.isdigit() or int(version) < 1):
            raise NotFoundError("version")
        return jsonify(
            self.reader.read_graph(graph_id, None if version is None else int(version))
        )

    def versions(self, graph_id: str) -> ResponseReturnValue:
        return jsonify(self.reader.versions(graph_id))

    def read_arrangement(self, graph_id: str) -> ResponseReturnValue:
        return jsonify(self.reader.read_arrangement(graph_id))

    def changes(self, graph_id: str) -> ResponseReturnValue:
        return jsonify(self.reader.changes(graph_id))

    def kinds(self) -> ResponseReturnValue:
        return jsonify(graph_profiles.kinds_answer())

    def toolbox(self) -> ResponseReturnValue:
        return jsonify(self.reader.toolbox_entries())


def _store_unreachable() -> ResponseReturnValue:
    return _error(HTTP_UNAVAILABLE, "store_unreachable")


def _body() -> Any:
    return request.get_json(silent=True)


def _guard(
    routes: _Routes, access: AccessCheck, allowed_origins: Callable[[], Any]
) -> Callable[[], ResponseReturnValue | None]:
    """What every v2 request passes before its route."""

    def guard() -> ResponseReturnValue | None:
        if _bad_origin(allowed_origins):
            return _error(HTTP_FORBIDDEN, "bad_origin")
        write = request.method in WRITES
        verdict = judge(
            access,
            request,
            write=write,
            owner=request.endpoint == "graph_api_v2.me",
        )
        if verdict.code:
            return _error(verdict.status, verdict.code)
        g.graph_account, g.graph_owner = verdict.account, verdict.owner
        return None if routes.answers(write=write) else _store_unreachable()

    return guard


def _unknown(err: NotFoundError) -> ResponseReturnValue:
    return _error(
        HTTP_NOT_FOUND, "not_found", **({"detail": err.detail} if err.detail else {})
    )


def _refused(err: RefusedError) -> ResponseReturnValue:
    return _error(err.status, err.code, **err.fields)


def create_graph_v2_blueprint(
    backend: Backend,
    store: str,
    access: AccessCheck,
    allowed_origins: Origins,
    **chosen: Unpack[CopyOptions],
) -> Blueprint:
    """The v2 routes on `backend` (an IF-102 backend).

    Args:
        backend: the store read, and written without a copy.
        store: the configured name of the store.
        access: the agent's access check (IF-410 v2).
        allowed_origins: gives the origins of the page.
        chosen: the read copy, see `CopyOptions`.

    Returns:
        The blueprint, under /api/v2.
    """
    unknown = sorted(set(chosen) - set(CopyOptions.__optional_keys__))
    if unknown:
        raise TypeError(f"unknown settings: {', '.join(unknown)}")
    routes = _Routes(backend, store, chosen)
    bp = Blueprint("graph_api_v2", __name__, url_prefix="/api/v2")
    bp.before_request(_guard(routes, access, allowed_origins))
    bp.register_error_handler(NotFoundError, _unknown)
    bp.register_error_handler(RefusedError, _refused)
    one = "/graphs/<graph_id>"
    reads: list[tuple[str, str, Callable[..., ResponseReturnValue]]] = [
        ("/me", "me", routes.me),
        ("/store", "store", routes.store_route),
        ("/graphs", "list_graphs", routes.list_graphs),
        (one, "read_graph", routes.read_graph),
        (one + "/versions", "versions", routes.versions),
        (one + "/arrangement", "read_arrangement", routes.read_arrangement),
        (one + "/changes", "changes", routes.changes),
        ("/kinds", "kinds", routes.kinds),
        ("/toolbox", "toolbox", routes.toolbox),
    ]
    for rule, endpoint, view in reads:
        bp.add_url_rule(rule, endpoint, view, methods=["GET"])
    writes: list[tuple[str, str, str, Callable[..., ResponseReturnValue]]] = [
        ("POST", one + "/check", "check", routes.check),
        ("PUT", one, "save", routes.save),
        ("POST", one + "/restore", "restore", routes.restore),
        ("PUT", one + "/arrangement", "save_arrangement", routes.save_arrangement),
        ("POST", one + "/copy-step", "copy_step", routes.copy_step),
    ]
    for method, rule, endpoint, view in writes:
        bp.add_url_rule(rule, endpoint, view, methods=[method])
    return bp


def _builder_guard(
    access: AccessCheck, allowed_origins: Callable[[], Any]
) -> Callable[[], ResponseReturnValue | None]:
    """What every build request passes: the origin, the account, the owner."""

    def guard() -> ResponseReturnValue | None:
        if _bad_origin(allowed_origins):
            return _error(HTTP_FORBIDDEN, "bad_origin")
        verdict = judge(access, request, write=False, owner=True)
        if verdict.code:
            return _error(verdict.status, verdict.code)
        if not verdict.owner:
            # a guest neither starts nor reads a build (REQ-API-095)
            return _error(HTTP_FORBIDDEN, "forbidden")
        g.graph_account = verdict.account
        return None

    return guard


def create_builder_blueprint(
    backend: Backend,
    access: AccessCheck,
    allowed_origins: Origins,
    build: Any = None,
    *,
    service: BuilderRuns | None = None,
) -> Blueprint:
    """The build route of IF-106 (G-V4.BUILDER).

    A document in, a run started in the background, its state and result out; the runs
    are the core's BuilderRuns (graph_service), this only translates them to HTTP.

    Args:
        backend: the store the graphs are saved to.
        access: the agent's access check (IF-410 v2).
        allowed_origins: gives the origins of the page.
        build: `build(name, data, graph_items, model) -> IF-107 record`, the run's
            seam; without it a run fails (`no_builder`) because the model is wired by
            the app, not here.
        service: a BuilderRuns the caller already has.

    Returns:
        The blueprint, under /api/builder.
    """
    bp = Blueprint("builder", __name__, url_prefix="/api/builder")
    runs = service or BuilderRuns(backend, build)
    bp.before_request(_builder_guard(access, allowed_origins))

    def start() -> ResponseReturnValue:
        upload = request.files.get("file")
        name, data = (upload.filename or "", upload.read()) if upload else ("", b"")
        try:
            run = runs.start(
                name,
                data,
                request.form.get("graph", ""),
                request.form.get("model", "light"),
                g.graph_account,
            )
        except BuilderRefusedError as err:
            return _error(
                err.status,
                err.code,
                **({"detail": err.detail} if err.detail else {}),
            )
        return jsonify({"run": run}), HTTP_ACCEPTED

    def result(run: str) -> ResponseReturnValue:
        found = runs.result(run)
        if found is None:
            return _error(HTTP_NOT_FOUND, "unknown_run")
        return jsonify(found)

    bp.add_url_rule("/runs", "start", start, methods=["POST"])
    bp.add_url_rule("/runs/<run>", "result", result, methods=["GET"])
    return bp
