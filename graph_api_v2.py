"""The graph API of the stored form for the Graph app (IF-104 v2, A-171): the HTTP routes under /api/v2 of contracts/IF-104-graph-api.md.

It stands beside the v1 routes of graph_api.py, which stay unchanged (REQ-API-030). The Graph app has no login of its own: the guard of accounts_api
sets g.account from the session cookie. Every v2 route needs that account, also when the accounts switch of the web application is off (REQ-API-045);
a change also needs an allowed Origin (REQ-API-047) and the owner. The backend is the store the configuration names (files or PostgreSQL, REQ-API-018);
while it does not answer, every graph route says store_unreachable and changes nothing (REQ-API-050). With a copy set the routes read the copy and
write the live store; after each write the written graph is moved into the copy before the answer, which says `copy: "moved"` or `"behind"`
(REQ-API-066, 102, 103; IF-104 v3 as A-270 changed it).

create_app(backend, accounts_store, store, allowed_origins) is the same provider as a Flask app of its own, with the account routes and the guard: the
entry point the contract suite and the page checks run on.
"""
import json
import logging
import math
import os

from flask import Blueprint, Flask, g, jsonify, request

try:
    from . import accounts, accounts_api, context_builder, graph_model, graph_profiles, graph_rule_set, graph_store_transfer
    from .graph_edit import EDITOR_OPS, HEADER_FIELDS, KIND_HEADER_FIELDS, NotFound, Refused, apply_change, content, derive, editor_entries, header_of, keep, problems_of, restore_version      # noqa: F401  (the names the web layer and its tests have always had here)
    from .graph_service import BuilderRefused, BuilderRuns, GraphReader, GraphWriter, a_place, steps_of      # noqa: F401
    from .graph_store_transfer import lag_summary
    from .storage import Storage, StorageError
    from .toolbox import Toolbox, ToolboxError      # noqa: F401
    from .workflow_library import WorkflowLibrary      # noqa: F401
except ImportError:
    import accounts
    import accounts_api
    import context_builder
    import graph_model
    import graph_profiles
    import graph_rule_set
    import graph_store_transfer
    from graph_edit import EDITOR_OPS, HEADER_FIELDS, KIND_HEADER_FIELDS, NotFound, Refused, apply_change, content, derive, editor_entries, header_of, keep, problems_of, restore_version      # noqa: F401
    from graph_service import BuilderRefused, BuilderRuns, GraphReader, GraphWriter, a_place, steps_of      # noqa: F401
    from graph_store_transfer import lag_summary
    from storage import Storage, StorageError
    from toolbox import Toolbox, ToolboxError      # noqa: F401
    from workflow_library import WorkflowLibrary      # noqa: F401

STORES = ("files", "database")
WRITES = ("POST", "PUT", "PATCH", "DELETE")
OPEN_ROUTES = ("graph_api_v2.me", "graph_api_v2.store", "graph_api_v2.kinds")      # they answer while the store is down: `store` says so itself (REQ-API-021); `kinds` needs no store (IF-104 v3 route 12)


def store_setting(cfg):
    """the store the configuration names: files without a setting (REQ-API-019); any other value stops the start, naming the setting and the value (REQ-API-020)"""
    value = cfg.get("store", "files")
    if value not in STORES:
        raise ValueError('the setting "store" must be "files" or "database", not %s' % (_shown(value),))
    return value


def _shown(value):
    return '""' if value == "" else repr(value) if isinstance(value, str) else str(value)


def reachable(backend):
    """whether the store answers now; any failure of the backend counts as not answering, so a store that is down never breaks a route"""
    try:
        backend.ids("graphs")
        return True
    except Exception:      # a file system error, a lost database connection, a driver error: all mean the store cannot be read now
        return False







def _opened(live):
    """the live store if it answers now, else None: `live()` may fail while the store is down (REQ-API-063). A files live store whose folder is
    missing does not answer either: a files backend reads a missing folder as an empty store, and a write would make the folder (REQ-API-104)"""
    try:
        found = live()
    except Exception:      # an address nobody answers, a lost connection, a driver error: the store does not answer now
        return None
    root = getattr(found, "root", None)
    if root is not None and not os.path.isdir(root):
        return None
    return found if reachable(found) else None


WHY_BEHIND = {"locked": "the copy's lock is held (a sync runs)", "conflict": "the copy holds own versions of it"}


def _moved(written, copy, graph_id, log):
    """`copy` of a write's answer: "moved" once the written graph is in the copy (REQ-API-102), else "behind" with one log line naming the graph
    and why (REQ-API-103); the write stays in the live store and the next sync carries it. move_graph is looked up when called (TR-EDITPLUS-005)."""
    try:
        graph_store_transfer.move_graph(written, copy, graph_id)
        return "moved"
    except Exception as err:      # the copy's lock, own versions in the copy, a failing disk: the write is kept either way
        why = WHY_BEHIND.get(getattr(err, "code", None), "%s: %s" % (type(err).__name__, err))
        log("The graph %s was written to the live store but not moved into the copy: %s; the next sync carries it" % (graph_id, why))
        return "behind"


def _store_answer(backend, store, live):
    """GET /store: with no copy the fixed fields of REQ-API-022; with a copy the copy is shown, the live store asked now (REQ-API-064)"""
    up = reachable(backend)
    if live is None:
        return {"store": store, "reachable": up, "shown": "live", "live_reachable": up, "lag": {"graphs": 0, "since": None}}
    found = _opened(live)
    lag = {"graphs": 0, "since": None}
    if found is not None and up:
        try:
            lag = lag_summary(found, backend)
        except Exception:      # the live store went away while it was read: answered as not reachable, like _opened
            found = None
    return {"store": store, "reachable": up, "shown": "copy", "live_reachable": found is not None, "lag": lag}


def create_graph_v2_blueprint(backend, store, is_owner, allowed_origins, *, live=None, log=None):
    """the v2 routes on `backend` (an IF-102 backend); `store` the configured name, `is_owner(account)`, `allowed_origins()` the origins of the page.
    `live`: with a copy set, `backend` is the copy the routes read (REQ-API-060) and `live()` opens the live store, which the writes go to (D-544);
    `log(line)` takes the line of a move that did not run (REQ-API-103)"""
    log = log or logging.getLogger(__name__).warning
    bp = Blueprint("graph_api_v2", __name__, url_prefix="/api/v2")

    def error(status, code, **fields):
        return jsonify({"error": code, **fields}), status

    @bp.before_request
    def guard():
        if request.method in WRITES and request.headers.get("Origin") not in allowed_origins():
            return error(403, "bad_origin")          # checked before the session, so a foreign page learns nothing about it (TC-API-024)
        if not getattr(g, "account", None):
            return error(401, "unauthenticated")
        if request.method in WRITES and not is_owner(g.account):
            return error(403, "not_owner")
        if request.endpoint not in OPEN_ROUTES:
            target = written() if request.method in WRITES else backend
            if target is None or not reachable(target):
                return error(503, "store_unreachable")
        return None

    @bp.get("/me")
    def me():
        return jsonify({"user": g.account, "owner": bool(is_owner(g.account))})

    @bp.get("/store", endpoint="store")
    def store_route():
        return jsonify(_store_answer(backend, store, live))

    reader = GraphReader(backend)
    writers = {}       # the live store's writer, made once the live store has answered

    def written():
        """the store the writes go to: the backend itself, or with a copy the live store if it answers now"""
        return backend if live is None else _opened(live)

    def writer(target=None):
        target = written() if target is None else target
        if id(target) not in writers:
            writers[id(target)] = GraphWriter(target, reader if target is backend else GraphReader(target))
        return writers[id(target)]

    def kept(action, graph_id):
        """a write route's answer: `action(writer)` on the store the writes go to; with a copy set the written graph (the answer's `graph`, else
        `graph_id`) is then moved into the copy and the answer says so (REQ-API-066, 102, 103). A refusal raises before any move."""
        target = written()
        answer = action(writer(target))
        if live is not None:
            answer["copy"] = _moved(target, backend, answer.get("graph", graph_id), log)
        return jsonify(answer)

    @bp.errorhandler(NotFound)
    def unknown(err):
        return error(404, "not_found", **({"detail": err.detail} if err.detail else {}))

    @bp.errorhandler(Refused)
    def refused(err):
        return error(err.status, err.code, **err.fields)

    @bp.post("/graphs/<graph_id>/check", endpoint="check")
    def check(graph_id):
        return jsonify(writer().check(graph_id, request.get_json(silent=True)))

    @bp.put("/graphs/<graph_id>", endpoint="save")
    def save(graph_id):
        return kept(lambda w: w.save(graph_id, request.get_json(silent=True), g.account), graph_id)

    @bp.post("/graphs/<graph_id>/restore", endpoint="restore")
    def restore(graph_id):
        return kept(lambda w: w.restore(graph_id, request.get_json(silent=True), g.account), graph_id)

    @bp.put("/graphs/<graph_id>/arrangement", endpoint="save_arrangement")
    def save_arrangement(graph_id):
        return kept(lambda w: w.save_arrangement(graph_id, request.get_json(silent=True), g.account), graph_id)

    @bp.post("/graphs/<graph_id>/copy-step", endpoint="copy_step")
    def copy_step(graph_id):
        return kept(lambda w: w.copy_step(graph_id, request.get_json(silent=True), g.account), graph_id)

    @bp.get("/graphs", endpoint="list_graphs")
    def list_graphs():
        return jsonify(reader.list_graphs())

    @bp.get("/graphs/<graph_id>", endpoint="read_graph")
    def read_graph(graph_id):
        version = request.args.get("version")
        if version is not None and (not version.isdigit() or int(version) < 1):
            raise NotFound("version")
        return jsonify(reader.read_graph(graph_id, None if version is None else int(version)))

    @bp.get("/graphs/<graph_id>/versions", endpoint="versions")
    def versions(graph_id):
        return jsonify(reader.versions(graph_id))

    @bp.get("/graphs/<graph_id>/arrangement", endpoint="read_arrangement")
    def read_arrangement(graph_id):
        return jsonify(reader.read_arrangement(graph_id))

    @bp.get("/graphs/<graph_id>/changes", endpoint="changes")
    def changes(graph_id):
        return jsonify(reader.changes(graph_id))

    @bp.get("/kinds", endpoint="kinds")
    def kinds():
        return jsonify(graph_profiles.kinds_answer())

    @bp.get("/toolbox", endpoint="toolbox")
    def toolbox():
        return jsonify(reader.toolbox_entries())
    return bp


def create_builder_blueprint(backend, is_owner, allowed_origins, build=None, *, service=None):
    """the build route of IF-106 (G-V4.BUILDER): a document in, a run started in the background, its state and result out; the runs are the core's
    BuilderRuns (graph_service), this only translates them to HTTP. `build(name, data, graph_items, model) -> IF-107 record` is the run's seam; without
    it a run fails (`no_builder`) because the model is wired by the app, not here. `service` is a BuilderRuns the caller already has."""
    bp = Blueprint("builder", __name__, url_prefix="/api/builder")
    runs = service or BuilderRuns(backend, build)

    def error(status, code, **fields):
        return jsonify({"error": code, **fields}), status

    @bp.before_request
    def guard():
        if request.method in WRITES and request.headers.get("Origin") not in allowed_origins():
            return error(403, "bad_origin")
        if not getattr(g, "account", None):
            return error(401, "unauthenticated")
        if not is_owner(g.account):
            return error(403, "forbidden")      # a guest neither starts nor reads a build (REQ-API-095)
        return None

    @bp.post("/runs", endpoint="start")
    def start():
        upload = request.files.get("file")
        name, data = (upload.filename or "", upload.read()) if upload else ("", b"")
        try:
            run = runs.start(name, data, request.form.get("graph", ""), request.form.get("model", "light"), g.account)
        except BuilderRefused as err:
            return error(err.status, err.code, **({"detail": err.detail} if err.detail else {}))
        return jsonify({"run": run}), 202

    @bp.get("/runs/<run>", endpoint="result")
    def result(run):
        found = runs.result(run)
        if found is None:
            return error(404, "unknown_run")
        return jsonify(found)
    return bp


def create_app(backend, accounts_store, store, allowed_origins, *, live=None, log=None, build=None):
    """IF-104 v2 as a Flask app of its own: the account routes of IF-101, the guard, and the v2 routes on `backend` (REQ-API-030); the owner is the first account.
    `live`: see create_graph_v2_blueprint (keyword only, so the positional calls of VIEW cannot shift, D-470).
    `build`: the builder run of the build route (IF-106, G-V4.BUILDER); the seam of the build route (create_builder_blueprint); the tests give it a fixed record"""
    if store not in STORES:
        raise ValueError('the setting "store" must be "files" or "database", not %s' % (_shown(store),))
    origins = list(allowed_origins)
    app = Flask(__name__)
    service = accounts_api.SessionService(accounts_store)
    app.register_blueprint(accounts_api.create_accounts_blueprint(service))
    accounts_api.install_guard(app, service, open_paths=(), open_prefixes=(), allowed_origins=lambda: origins)
    app.register_blueprint(create_graph_v2_blueprint(backend, store, accounts.owner_check({}, accounts_store), lambda: origins, live=live, log=log))
    app.register_blueprint(create_builder_blueprint(backend, accounts.owner_check({}, accounts_store), lambda: origins, build))
    return app
