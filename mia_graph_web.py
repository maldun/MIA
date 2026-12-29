"""MIA's composition of the core's graph web part (K-mia; IF-410 v2, G-V4.KOKORO T-17): the web part keeps no accounts, so she hands it her access check and what
keeps her graph copy in step, and keeps her own words for a request without a session.

create_app(backend, accounts_store, store, allowed_origins) is the v2 provider as a Flask app of its own, with her account routes and guard: the entry point the
contract suite and the page checks run on; it is reached as graph_api_v2.create_app. create_graph_blueprint(library) is the v1 routes under her guard, as
graph_api.create_graph_blueprint.
"""
from flask import Flask, g, jsonify

try:
    from . import accounts, accounts_api, graph_store_transfer
    from mia_kokoro.web import graph_api as core_v1, graph_api_v2 as core_v2
except ImportError:
    import accounts
    import accounts_api
    import graph_store_transfer
    from mia_kokoro.web import graph_api as core_v1, graph_api_v2 as core_v2


def in_mias_words(blueprint):
    """IF-104 says 401 `unauthenticated`, the core's web part 401 `not_logged_in` (IF-410): her routes keep hers. With the accounts installed her guard answers first;
    this is for the accounts switch off (REQ-API-045)"""
    @blueprint.after_request
    def unauthenticated(response):
        if response.status_code == 401 and response.get_json(silent=True) == {"error": "not_logged_in"}:
            response.set_data(jsonify({"error": "unauthenticated"}).get_data())
        return response
    return blueprint


class GuardAccess:
    """the v1 routes as they were (D-47): her guard has put the account into g.account, without accounts the author is "page", and every account may write"""

    def account_of(self, request):
        return getattr(g, "account", None) or "page"

    def is_owner(self, account):
        return True


def create_graph_blueprint(library):
    return core_v1.create_graph_blueprint(library, GuardAccess())


def create_app(backend, accounts_store, store, allowed_origins, *, live=None, log=None, build=None, **limits):
    """IF-104 v2 as a Flask app of its own: the account routes of IF-101, the guard, and the v2 routes on `backend` (REQ-API-030); the owner is the first account.
    `live`: with a copy set, `backend` is the copy the routes read (REQ-API-060) and `live()` opens the live store (keyword only, D-470).
    `build`: the builder run of the build route (IF-106, G-V4.BUILDER); the tests give it a fixed record
    `limits`: `label_chars` and `id_max_chars` of the core's blueprint (IF-104 v4); the core's defaults without them"""
    core_v2.store_setting({"store": store})
    origins = list(allowed_origins)
    app = Flask(__name__)
    service = accounts_api.SessionService(accounts_store)
    app.register_blueprint(accounts_api.create_accounts_blueprint(service))
    accounts_api.install_guard(app, service, open_paths=(), open_prefixes=(), allowed_origins=lambda: origins)
    access = accounts_api.AccessCheck(accounts.owner_check({}, accounts_store), lambda: service)
    app.register_blueprint(in_mias_words(core_v2.create_graph_v2_blueprint(backend, store, access, lambda: origins, live=live, log=log, transfer=graph_store_transfer, **limits)))
    app.register_blueprint(in_mias_words(core_v2.create_builder_blueprint(backend, access, lambda: origins, build)))
    return app
