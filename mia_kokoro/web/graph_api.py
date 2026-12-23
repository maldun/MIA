# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The workflow and graph API for the graph pages (IF-104 v1, REQ-API-014, 016).

The HTTP routes of contracts/IF-104-graph-api.md. Every operation goes to the workflow
library (IF-203), which leaves the versions and the graph rules to the Storage layer
(IF-102); this module only translates between HTTP and the library. Every request is
judged by the agent's access object (IF-410): its account becomes the author of a
version, and a change needs an owner.
"""

from collections.abc import Callable
from typing import Any

from flask import Blueprint, g, jsonify, request
from flask.typing import ResponseReturnValue

from ..json_types import Json, is_dict
from ..workflow_library import KINDS, WorkflowLibrary, WorkflowLibraryError
from .access import AccessCheck, judge
from .graph_api_constants import (
    HTTP_NOT_FOUND,
    HTTP_SERVER_ERROR,
    LIBRARY_STATUS,
    READ_FIELDS,
    WRITES,
)


def _number(text: Any) -> int:
    """A version from the query or the body.

    Anything else is a version that does not exist.
    """
    try:
        return int(text)
    except (TypeError, ValueError):
        return -1


def _answer(kind: str, call: Callable[[], Any]) -> ResponseReturnValue:
    if kind not in KINDS:
        return jsonify({"error": "unknown_kind"}), HTTP_NOT_FOUND
    try:
        return jsonify(call())
    except WorkflowLibraryError as err:
        body: dict[str, Any] = {"error": err.code}
        if err.code == "invalid":
            body.update(rule=err.rule, detail=err.detail)
        elif err.code == "conflict":
            body["detail"] = err.detail
        return jsonify(body), LIBRARY_STATUS.get(err.code, HTTP_SERVER_ERROR)


def _body() -> Json:
    """The JSON object of the request; anything else counts as an empty one."""
    body = request.get_json(silent=True)
    return body if is_dict(body) else {}


class _Routes:
    """The v1 routes on one workflow library."""

    def __init__(self, library: WorkflowLibrary) -> None:
        self.library = library

    def list_ids(self, kind: str) -> ResponseReturnValue:
        return _answer(kind, lambda: self.library.list_ids(kind))

    def read_one(self, kind: str, record_id: str) -> ResponseReturnValue:
        version = request.args.get("version")
        number = None if version is None else _number(version)

        def read() -> dict[str, Any]:
            entry = self.library.read(kind, record_id, number)
            return {field: entry[field] for field in READ_FIELDS}

        return _answer(kind, read)

    def save(self, kind: str, record_id: str) -> ResponseReturnValue:
        body = _body()
        doc: Any = body.get("doc")
        expected: Any = body.get("expected_version")
        return _answer(
            kind,
            lambda: self.library.save(
                kind,
                record_id,
                doc,
                g.graph_account,
                expected,
            ),
        )

    def history(self, kind: str, record_id: str) -> ResponseReturnValue:
        return _answer(kind, lambda: self.library.history(kind, record_id))

    def diff(self, kind: str, record_id: str) -> ResponseReturnValue:
        a, b = _number(request.args.get("a")), _number(request.args.get("b"))
        return _answer(kind, lambda: self.library.diff(kind, record_id, a, b))

    def restore(self, kind: str, record_id: str) -> ResponseReturnValue:
        version: Any = _body().get("version")
        return _answer(
            kind,
            lambda: self.library.restore(
                kind, record_id, _number(version), g.graph_account
            ),
        )


def _unreachable(kind: str, rest: str) -> ResponseReturnValue:
    """An id with a slash (sent as %2F) matches no route above.

    JSON not_found instead of Flask's HTML page (D-149, V-7); other prefixes are not
    caught.
    """
    return jsonify({"error": "not_found"}), HTTP_NOT_FOUND


def _guard(access: AccessCheck) -> Callable[[], ResponseReturnValue | None]:
    """What every v1 request passes before its route."""

    def guard() -> ResponseReturnValue | None:
        write = request.method in WRITES
        verdict = judge(access, request, write=write, owner=False)
        if verdict.code:
            return jsonify({"error": verdict.code}), verdict.status
        g.graph_account = verdict.account
        return None

    return guard


def create_graph_blueprint(library: WorkflowLibrary, access: AccessCheck) -> Blueprint:
    """The v1 routes on `library`, judged by the agent's `access` (IF-410 v2)."""
    routes = _Routes(library)
    bp = Blueprint("graph_api", __name__)
    bp.before_request(_guard(access))
    one = "/api/<kind>/<record_id>"
    table: list[tuple[str, str, str, Callable[..., ResponseReturnValue]]] = [
        ("GET", "/api/<kind>", "list_ids", routes.list_ids),
        ("GET", one, "read_one", routes.read_one),
        ("PUT", one, "save", routes.save),
        ("GET", one + "/history", "history", routes.history),
        ("GET", one + "/diff", "diff", routes.diff),
        ("POST", one + "/restore", "restore", routes.restore),
    ]
    for method, rule, endpoint, view in table:
        bp.add_url_rule(rule, endpoint, view, methods=[method])
    bp.add_url_rule(
        f"/api/<any({', '.join(KINDS)}):kind>/<path:rest>",
        "unreachable",
        _unreachable,
        methods=["GET", "PUT", "POST"],
    )
    return bp
