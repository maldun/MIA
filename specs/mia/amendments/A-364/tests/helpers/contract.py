"""subject_for(interface, kind): the provider of an interface for a contract suite (protected).

kind "mock" gives the mock of the interface (green from the start, stage 1). kind "real" is skipped until the provider node is
integrated (stage 2); the integration step of that node replaces the skip with the real adapter and removes the reason below.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocks"))

REAL_NOT_READY = {
    "IF-101": "N-2 Backend not integrated yet",       # real_subject: A-05 login, session, logout; A-07 the routes and the chat service; only the unbuilt events skip
    "IF-102": "N-3 Database not integrated yet",
    "IF-103": "the real model server is only used in stage 2",
    "IF-104": "N-2 Backend not integrated yet",       # real_subject since A-51: the routes of graph_api.py behind the guard of accounts_api
    "IF-106": "N-2.1 build route not integrated yet (G-V4.BUILDER, A-291)",
    "IF-107": "N-6 Context-graph builder not integrated yet (G-V4.BUILDER, A-291)",
    "IF-201": "N-2.2 Chat agent not integrated yet",       # real_subject since A-07 (ChatService); stop and the expression/audio events skip
    "IF-301": "unused: real_subject gives graph_tables",       # real_subject since A-02 (graph_tables); the reason fixed by A-60 (F9)
    "IF-302": "unused: real_subject gives record_tables",       # real_subject since A-02 (record_tables); the reason fixed by A-67 (R1)
    "IF-404": "the real web client and SearXNG are only used in stage 2",
    "IF-406": "the core's set-up is not built yet (G-V4.KOKORO.SEAMS, A-321)",
    "IF-407": "the registration of an agent's parts is not built yet (G-V4.KOKORO.SEAMS, A-321)",
    "IF-408": "unused: real_subject gives the core's context graphs (G-V4.KOKORO.SEAMS T-03, A-354)",
    "IF-409": "unused: real_subject gives the core's model access (G-V4.KOKORO.SEAMS T-04, A-355)",
    "IF-410": "unused: real_subject gives MIA's access check (G-V4.KOKORO.FOLDER T-17, A-364)",
    "IF-405": "the real scholarly APIs are only used in stage 2",
}


def each_provider(interface, make=None):
    """Marks a test of a contract suite. `make(kind)` may build the subject differently for this test (for example with a
    short queue); without it subject_for(interface, kind) is used. The class decorator `contract` turns every marked test
    into two: <name>_mock (stage 1, must pass) and <name>_real (stage 2, skipped until the provider is integrated)."""
    def tag(test):
        test.contract_interface, test.contract_make = interface, make
        return test
    return tag


def contract(cls):
    for name, test in list(vars(cls).items()):
        interface = getattr(test, "contract_interface", None)
        if interface is None:
            continue
        delattr(cls, name)
        for kind in ("mock", "real"):
            def run(self, test=test, kind=kind, interface=interface):
                make = test.contract_make
                test(self, make(kind) if make else subject_for(interface, kind))
            run.__name__, run.__doc__ = "%s_%s" % (name, kind), test.__doc__
            run.req_ids = getattr(test, "req_ids", ())
            setattr(cls, run.__name__, run)
    return cls


def subject_for(interface, kind, **options):
    if kind == "mock":
        if interface == "IF-101":
            from if_101_chat_api import ChatApiMock
            return ChatApiMock()
        if interface == "IF-102":
            from if_102_storage import StorageMock
            return StorageMock()
        if interface == "IF-103":
            from if_103_model_server import ModelServerMock
            return ModelServerMock()
        if interface == "IF-104":
            from if_104_graph_api import GraphApiMock
            return GraphApiMock()
        if interface == "IF-105":
            from if_105_evaluation_access import EvaluationAccessMock
            return EvaluationAccessMock()
        if interface == "IF-106":
            from if_106_builder_routes import BuilderRoutesMock
            return BuilderRoutesMock()
        if interface == "IF-107":
            from if_107_builder_result import BuilderResultStub
            return BuilderResultStub()
        if interface == "IF-201":
            from if_201_chat_turn import ChatTurnMock
            return ChatTurnMock()
        if interface == "IF-202":
            from if_202_run_workflow import RunWorkflowMock
            return RunWorkflowMock()
        if interface == "IF-203":
            from if_203_workflow_library import WorkflowLibraryMock
            return WorkflowLibraryMock()
        if interface == "IF-204":
            from if_204_speech import SpeechMock
            return SpeechMock()
        if interface == "IF-301":
            from if_301_graph_tables import GraphTablesMock
            return GraphTablesMock()
        if interface == "IF-302":
            from if_302_record_tables import RecordTablesMock
            return RecordTablesMock()
        if interface == "IF-401":
            from if_401_run_events import RunEventsMock
            return RunEventsMock()
        if interface == "IF-402":
            from if_402_tool_calls import ToolCallsMock
            return ToolCallsMock()
        if interface == "IF-404":
            from if_404_web import WebMock
            return WebMock()
        if interface == "IF-405":
            from if_405_scholarly_sources import ScholarMock
            return ScholarMock()
        if interface == "IF-406":
            from if_406_core_setup import CoreSetupMock
            return CoreSetupMock()
        if interface == "IF-407":
            from if_407_agent_registration import RegistrationMock
            return RegistrationMock()
        if interface == "IF-408":
            from if_408_context_graphs import ContextGraphsMock
            return ContextGraphsMock()
        if interface == "IF-409":
            from if_409_model_access import ModelAccessMock
            return ModelAccessMock()
        if interface == "IF-410":
            from if_410_access_check import AccessCheckMock
            return AccessCheckMock()
        raise KeyError(interface)
    real = real_subject(interface, **options)
    if real is not None:
        return real
    raise unittest.SkipTest(REAL_NOT_READY[interface])


class _KokoroRegistryAdapter:
    """IF-407 real side (G-V4.KOKORO.SEAMS T-02, A-353): the registration of an agent's parts and tables on a shared files store. `store()` is one backend several
    agents view with their own table sets; `records` lists (backend table name, record id) so a test sees how the name space is kept."""
    def __init__(self):
        import agent_registry
        import storage
        self.AgentParts, self.TableSet, self.StoreError = agent_registry.AgentParts, storage.TableSet, storage.StorageError
        self._registry, self._storage = agent_registry, storage

    def registry(self, parts=()):
        return self._registry.registry(parts)

    def store(self):
        import tempfile
        from urllib.parse import unquote
        import storage_files
        storage, root = self._storage, tempfile.mkdtemp()
        backend = storage_files.FileBackend(root)

        class Shared:
            def view(self, sets):
                return storage.Storage(backend, sets)

            @property
            def records(self):
                found = set()
                for table in os.listdir(root):
                    folder = os.path.join(root, table)
                    if os.path.isdir(folder):
                        found |= {(table, unquote(name[:-5])) for name in os.listdir(folder) if name.endswith(".json")}
                return found
        return Shared()


class _KokoroSetupAdapter:
    """IF-406 real side (A-353): `build` is kokoro_setup.build on a temporary folder, with an `echo` skill (the chat pipeline) whose `converse` is the model the test hands in"""
    def build(self, settings=None, **kw):
        import tempfile
        import kokoro_setup
        settings = dict(settings or {})
        root = settings.setdefault("root", tempfile.mkdtemp())
        skills = os.path.join(root, "skills")
        os.makedirs(skills, exist_ok=True)
        with open(os.path.join(skills, "echo.md"), "w") as fp:
            fp.write("---\nname: echo\nversion: 1\ndescription: answer with the model's plain reply\ntriggers: []\nmodel: {profile: light}\npipeline: chat\ntools: []\n"
                     "budget: {steps: 5, seconds: 60}\nstatus_block: false\nvariant: default\n---\n## lines\n### converse\n- Thinking…\n")
        settings.setdefault("skills_dir", "skills")
        settings.setdefault("library_dir", os.path.join(REPO, "library"))
        services = kokoro_setup.build(settings, **kw)
        model, core = services.model, services.core
        run = core.run
        core.run = lambda task, inputs, **more: run(task, inputs, **{"functions": {"converse": lambda text: model.chat([{"role": "user", "content": text}])}, **more})
        return services


class _KokoroModelAdapter:
    """IF-409 real side (G-V4.KOKORO.SEAMS T-04, A-355): the core's own `pipeline_model` objects, ModelProfiles, ModelTurns and OllamaModel behind a TurnClient, over a scripted
    client that stands for the model server (no server, no tokens). `replies`, `unreachable` and `calls` are the scripted client's, as the mock has them; the core's
    `ModelServerUnreachable` is turned into the mock's class, the only thing the adapter translates."""
    def __init__(self):
        import pipeline_model
        adapter = self

        class Client:
            def chat(self, model=None, messages=None, format=None, options=None, **more):
                if adapter.unreachable:
                    raise ConnectionError("no model server")
                adapter.calls.append({"model": model, "options": options or {}, "messages": messages, "schema": format})
                text = adapter.replies.pop(0) if len(adapter.replies) > 1 else adapter.replies[0]
                return {"message": {"content": text}, "prompt_eval_count": sum(len(str(m)) // 4 + 1 for m in messages), "eval_count": len(text) // 4 + 1}
        self.replies, self.unreachable, self.calls = ["scripted reply"], False, []
        self.turns = pipeline_model.ModelTurns()
        self.profiles = pipeline_model.ModelProfiles({"light": ("light-model", {"temperature": 0}), "full": ("full-model", {"temperature": 0}), "tiny": ("tiny-model", {})}, "light")
        self._model = pipeline_model.OllamaModel.from_profiles(pipeline_model.TurnClient(Client(), self.turns, "chat"), self.profiles)
        self._unreachable = pipeline_model.ModelServerUnreachable

    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        return self.chat_with_usage(messages, schema, model, profile, options)[0]

    def chat_with_usage(self, messages, schema=None, model=None, profile=None, options=None):
        from if_409_model_access import ModelServerUnreachable      # the contract's error class: the adapter only turns the core's into it
        try:
            return self._model.chat_with_usage(messages, schema, model, profile, options)
        except self._unreachable as err:
            raise ModelServerUnreachable() from err


class _KokoroAccessAdapter:
    """IF-410 real side (G-V4.KOKORO.FOLDER T-17, A-364): MIA's `accounts_api.AccessCheck` over her accounts, sessions and owner rule, on a files store in a fresh
    folder, with the accounts of the mock (anna, ben; anna is the owner). The adapter only turns the suite's request {"account": name} into what her check reads, a
    request carrying that account's session cookie (no cookie for no account or an unknown one). MIA has one owner: `owners.add(name)` moves it to `name`."""
    def __init__(self):
        import tempfile
        import accounts
        import accounts_api
        import api_sessions
        from mia_agent import Storage
        from storage_files import FileBackend
        store = Storage(FileBackend(tempfile.mkdtemp()))
        for name in ("anna", "ben"):
            accounts.create(store, name, "pw-%s-contract" % name, "contract suite")
        service, cfg = api_sessions.SessionService(store), {"owner_account": "anna"}
        self._tokens = {name: service.login(name, "pw-%s-contract" % name) for name in ("anna", "ben")}
        self._check, self._cookie = accounts_api.AccessCheck(accounts.owner_check(cfg, store), lambda: service), accounts_api.COOKIE

        class Owners:
            def add(self, name):
                cfg["owner_account"] = name
        self.owners = Owners()

    def account_of(self, request):
        from types import SimpleNamespace
        token = self._tokens.get(request.get("account"))
        return self._check.account_of(SimpleNamespace(cookies={self._cookie: token} if token else {}))

    def is_owner(self, account):
        return self._check.is_owner(account)


class _KokoroContextAdapter:
    """IF-408 real side (G-V4.KOKORO.SEAMS T-03, A-354): the services `kokoro_setup.build` returns on a temporary folder, with a scripted model that finds one item per
    line of the document (the stored workflow `context.build` runs for real, with its quote checks). The mock's synchronous runs are the real runs plus a wait;
    `graphs[id]["version"]` is the stored current version, `confirm` is a change through the graph model that removes the `proposed` mark, `build` is the runs' builder."""
    def __init__(self):
        import json
        import tempfile
        import kokoro_setup
        adapter = self

        class Model:
            def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
                props = (schema or {}).get("properties", {})
                if "entities" in props:
                    return json.dumps({"entities": [{"name": line, "quote": line} for line in adapter.lines], "relations": []})
                if "definitions" in props:
                    return json.dumps({"definitions": [], "facts": []})
                if "verdict" in props:
                    return json.dumps({"verdict": "supported", "reason": "scripted", "confidence": 0.9})
                return "ok"
        self.lines = []
        root = tempfile.mkdtemp()
        self.services = kokoro_setup.build({"root": root, "data_dir": root, "skills_dir": os.path.join(REPO, "skills"), "library_dir": os.path.join(REPO, "library")},
                                           model=Model())
        self.builder_runs = _ContextRuns(self)
        self.graphs = _ContextGraphs(self.services)

    @property
    def build(self):
        return self.services.builder_runs.build

    @build.setter
    def build(self, value):
        self.services.builder_runs.build = value

    def add_graph(self, graph_id, kind="context", nodes=(), budget=None):
        doc = {"id": graph_id, "kind": kind, "context_graph_id": "", "testbench_id": "", "description": "", "nodes": [], "edges": []}
        if kind == "context":
            doc.update(categories=[], relations=[])
            if nodes:
                doc["categories"] = [{"id": "item", "fields": [{"name": "name", "input": "text", "required": True}, {"name": "source", "input": "text", "required": True}]}]
                doc["nodes"] = [{"id": n["id"], "data": {"type": "item", "source": "contract: " + n["data"]["name"], **n["data"]}} for n in nodes]
            if budget is not None:
                doc["budget"] = budget
        saved = self.services.graphs.save_graph(doc)
        assert saved.saved, saved

    def confirm(self, graph_id, node_id):
        graph = self.services.graphs.read_graph(graph_id)
        for node in graph["nodes"]:
            if node_id in (node["id"], (node["data"].get("proposed") or {}).get("original", {}).get("id")):
                node["data"].pop("proposed")
        return self.services.graphs.save_graph(graph).version

    def read_context(self, descriptor, question):
        return self.services.read_context(descriptor, question)


class _ContextRuns:
    """`builder_runs` of the real services; `start` tells the scripted model the document's lines, `result` waits for a run in the background"""
    def __init__(self, owner):
        self._owner, self._runs = owner, owner.services.builder_runs

    def start(self, name, data, graph_id, model, account):
        self._owner.lines = [x.strip() for x in data.decode("utf-8", "replace").splitlines() if x.strip()]
        import graph_service
        from if_408_context_graphs import BuilderRefused      # the contract's error class: the adapter only turns the core's into it
        try:
            return self._runs.start(name, data, graph_id, model, account)
        except graph_service.BuilderRefused as err:
            raise BuilderRefused(err.status, err.code, err.detail) from err

    def result(self, run):
        import time
        for _ in range(600):
            found = self._runs.result(run)
            if found is None or found["state"] != "running":
                return found
            time.sleep(0.05)
        return self._runs.result(run)


class _ContextGraphs:
    def __init__(self, services):
        self._services = services

    def __getitem__(self, graph_id):
        return {"version": self._services.reader.read_graph(graph_id)["current"]}


REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


_REAL_STORAGE = {}


def _real_storage_module(name):
    """A module of the real Storage layer (storage, storage_files, storage_postgres), loaded by file path together with the real graph_rules and
    graph_tables (A-59, D-162). The mocks have a module of the same name, graph_rules, and the mock side of a suite imports it first; a plain
    `import storage` (or a storage imported earlier in the process) then validated with the cached mock rules, so in a full run the real side of
    IF-102 tested the mock. Each module is loaded once per process; sys.modules is left as it was."""
    if name not in _REAL_STORAGE:
        import importlib.util
        chain = [n for n in ("graph_rules", "graph_tables", "storage", name) if n != name] + [name]
        saved = {n: sys.modules.get(n) for n in chain}
        try:
            for n in chain:
                if n not in _REAL_STORAGE:
                    spec = importlib.util.spec_from_file_location(n, os.path.join(REPO, n + ".py"))
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[n] = module
                    spec.loader.exec_module(module)
                    _REAL_STORAGE[n] = module
                sys.modules[n] = _REAL_STORAGE[n]
        finally:
            for n, module in saved.items():
                if module is None:
                    sys.modules.pop(n, None)
                else:
                    sys.modules[n] = module
    return _REAL_STORAGE[name]


class _StorageAdapter:
    """IF-102 on the real Storage layer: the file backend in a fresh folder (stage 2), or PostgreSQL when MIA_TEST_DATABASE_URL is set (stage 3). The
    adapter only turns the error class of the layer into the one of the mock, which the suite expects; production code does not import from tests/."""

    def __init__(self):
        import tempfile
        from errors import StorageError
        layer = _real_storage_module("storage")          # by file path with the real graph rules (A-59)
        url = os.environ.get("MIA_TEST_DATABASE_URL")
        if url:
            backend = _real_storage_module("storage_postgres").PostgresBackend(url)
            backend._query("TRUNCATE records")
        else:
            backend = _real_storage_module("storage_files").FileBackend(tempfile.mkdtemp())
        import mia_agent
        self._store, self._error, self._layer_error = mia_agent.Storage(backend, layer=layer), StorageError, layer.StorageError

    def __getattr__(self, name):
        method = getattr(self._store, name)

        def call(*args, **kwargs):
            try:
                return method(*args, **kwargs)
            except self._layer_error as err:
                raise self._error(err.code, rule=err.rule, detail=err.detail)
        return call


class _ChatApiAdapter:
    """IF-101 on the real Backend as far as it exists (amendment A-05: login, throttling, whoami, change_password, logout; amendment A-07: the operations over the
    routes of the Backend). The sessions run on the Storage layer in a fresh folder and a clock that `advance_time` moves (it also moves the time of a vote, so
    its ISO week). The records, the trust of sources, the persona, the votes and the operations on answers go through the REAL routes (items_api, trust_persona_api,
    chat_ops_api) of a Flask app whose guard reads the session like accounts_api does; the answers come from the real ChatService with a scripted model and a worker
    that runs when the test calls `settle` (so the queue can be seen). The Backend refuses every request without a valid session with 401. What is not built yet
    (the streaming events of an answer, the queue limits inside the agent, `stop`, the variant event: N-2.1 T-03 rest, N-2.2, N-2.5) skips the test with the name of
    the operation. The adapter turns the error class of the service into the one of the mock, which the suite expects; production code does not import from tests/."""

    ACCOUNTS = {"anna": "pw-anna", "ben": "pw-ben", "carl": "pw-carl", "dora": "pw-dora", "emil": "pw-emil"}      # the accounts of the mock, so that the same suite runs on both
    BEHAVIOURS = ["greet", "idle", "no", "talk", "yes"]             # the list of the mock (library/behaviours.json has the same names)
    TRUST_SOURCES = {"example.org": 0.5}                            # a source the mock has and the default table does not: seeded through the override file
    START = 1767571200                                              # 2026-01-05 00:00 UTC, a Monday: the clock 0 of the mock

    def __init__(self, answers=None, queue_limit=5, user_limit=2, review=("Shall I go on?",), review_fails=None):
        import tempfile
        from errors import ApiError
        from mia_agent import Storage
        from storage_files import FileBackend
        import accounts
        import api_sessions
        from chat_log import ChatLog
        from chat_ops_api import create_chat_ops_blueprint
        from chat_service import ChatService
        from file_store import FileStore
        from files_api import create_files_blueprint
        from flask import Flask, g, jsonify, request
        from items_api import create_items_blueprint
        from moods import MoodTracker
        from task_registry import Option, Task, TaskRegistry
        from trust_persona_api import create_trust_persona_blueprint
        folder = tempfile.mkdtemp()
        store = Storage(FileBackend(os.path.join(folder, "db")))
        for name, password in self.ACCOUNTS.items():
            accounts.create(store, name, password, "contract suite")
        self._now, self._events, self._pending = 0.0, {}, []
        self._threaded, self._progress, self._seen = False, 0, 0         # A-21: a review blocks while it waits, so its worker is a thread (set by the first /review)
        self._answers = list(answers or [])                         # the same scripts as the mock: a list of sentences, or {"sentences": [...], "emotion": ...}
        if any(isinstance(a, dict) and a.get("emotion") for a in self._answers):
            raise unittest.SkipTest("IF-101 the expression event of an answer is not in the real Backend yet (A-130)")
        self._service, self._service_error, self._error = api_sessions.SessionService(store, clock=lambda: self._now), api_sessions.ApiError, ApiError
        trust_file = os.path.join(folder, "source_trust.json")
        with open(trust_file, "w", encoding="utf-8") as fp:
            json.dump({"classes": {name: {"prior": value, "reason": "contract suite"} for name, value in self.TRUST_SOURCES.items()}}, fp)
        self._files = FileStore(os.path.join(folder, "files"))
        self._tasks = TaskRegistry()              # A-25: the tasks are registered, the chat service names none; the contract suite has one scripted task, `review`
        self._tasks.register(Task("review", self._scripted_review, "Scripted review of the contract suite", "your question", "/review a question",
                                  options=(Option("slice", "flag", False, "time slices"),), needs=("ask", "options", "files", "monitor"), phases=("asking", "reporting")))
        self._chat = ChatService(self._broadcast, ChatLog(os.path.join(folder, "chat.jsonl")), MoodTracker(os.path.join(REPO, "moods.json")),
                                 self._scripted_answer, queue_size=queue_limit, user_limit=user_limit, spawn=self._spawn,
                                 votes=store, wall_clock=lambda: self.START + self._now, behaviours=lambda: self.BEHAVIOURS,
                                 tasks=self._tasks, files=self._files, review_timeout=30)
        self._review_questions = tuple(review)
        self._store = store                                         # v16: delete_history deletes in it
        self._review_fails = review_fails
        app = Flask(__name__)

        @app.before_request
        def guard():
            try:
                g.account = self._service.whoami(request.headers.get("X-Session"))["user"]
            except self._service_error as err:
                return jsonify({"error": err.code}), err.status

        for blueprint in (create_items_blueprint(store, self._broadcast), create_trust_persona_blueprint(trust_file, os.path.join(folder, "persona.json"), self._broadcast),
                          create_chat_ops_blueprint(self._chat), create_files_blueprint(self._files)):
            app.register_blueprint(blueprint)
        self._http = app.test_client()

    def advance_time(self, seconds):
        self._now += seconds

    def _scripted_answer(self, text, on_delta, on_emotion, should_stop):
        sentences = self._answers.pop(0) if self._answers else ["Hello."]
        shown = ""
        for sentence in sentences:
            shown = (shown + " " + sentence).strip()
            on_delta(shown)
        return shown

    def _spawn(self, target):
        if self._threaded:
            import threading
            threading.Thread(target=target, daemon=True).start()
        else:
            self._pending.append(target)

    def _scripted_review(self, text, on_delta, on_emotion, should_stop, ask=None, options=None, files=None, monitor=None):
        """the review of the contract suite: asks its questions one after the other (should_stop() waits while the task is paused), stores a file and gives the report (stopped or not)"""
        monitor.update(phase="asking")              # v16: the two phases the scripted review declares
        for question in self._review_questions:
            ask(question)
            if should_stop():
                break
        if self._review_fails:
            raise RuntimeError(self._review_fails)
        monitor.update(phase="reporting")
        files("review-contract.md", "# the report\n")
        return "the report"

    def settle(self):
        """runs the worker of the chat agent until the queue is empty; with a review: until the review waits for the next answer, or everything is answered"""
        if not self._threaded:
            while self._pending:
                self._pending.pop(0)()
            return
        import time
        end = time.time() + 10
        while time.time() < end:
            status = self._chat.status()
            if not status["busy"] or (self._progress > self._seen and status["activity"] == "waiting"):
                break
            time.sleep(0.01)
        self._seen = self._progress

    def _broadcast(self, event, payload):
        if event == "chat_done" or (event == "chat_message" and payload.get("role") == "assistant"):
            self._progress += 1
        for session in self._events:
            self._events[session].append({"event": event, "payload": payload})

    def _call(self, name, *args):
        try:
            return getattr(self._service, name)(*args)
        except self._service_error as err:
            raise self._error(err.status, err.code, err.rule)

    def _route(self, method, path, session, **kwargs):
        got = getattr(self._http, method)(path, headers={"X-Session": session or ""}, **kwargs)
        body = got.get_json(silent=True)
        if got.status_code >= 400:
            raise self._error(got.status_code, (body or {}).get("error"), (body or {}).get("rule"))
        return body

    def login(self, user, password):
        token = self._call("login", user, password)
        self._events[token] = []
        return token

    def whoami(self, session):
        return self._call("whoami", session)

    def change_password(self, session, old, new):
        return self._call("change_password", session, old, new)

    def logout(self, session):
        result = self._call("logout", session)
        self._events.pop(session, None)
        return result

    def connect(self, session):
        """opening the socket is checking the session (the connect guard of the Backend)"""
        self._call("whoami", session)
        self._events.setdefault(session, [])

    def events(self, session):
        self._call("whoami", session)
        out, self._events[session] = self._events.get(session, []), []
        return out

    def send(self, session, text, client_id=None):
        user = self._call("whoami", session)["user"]
        if text.lstrip().lower().startswith("/review"):
            self._threaded = True
        ack = self._chat.send(text, client_id=client_id, sender=user, author=user)
        if not ack["ok"]:
            raise self._error({"empty_text": 422, "queue_full": 503, "invalid_command": 422, "rate_limited": 429}.get(ack.get("code"), 500), ack.get("code") or "no_code")      # A-62: a refusal without a code is no rate limit
        return {"id": ack["id"], "position": ack["position"], "queued": ack["queued"], "message": ack["message"]}

    def pause(self, session):
        self._call("whoami", session)
        return self._route("post", "/api/pause", session)

    def resume(self, session):
        self._call("whoami", session)
        return self._route("post", "/api/resume", session)

    def files(self, session):
        return self._route("get", "/api/files", session)

    def file(self, session, name):
        """the bytes of a file of the files volume"""
        got = self._http.get("/api/files/" + name, headers={"X-Session": session or ""})
        if got.status_code >= 400:
            body = got.get_json(silent=True) or {}
            raise self._error(got.status_code, body.get("error"), body.get("rule"))
        return got.data

    def stop(self, session):
        self._call("whoami", session)
        return {"stopped": self._chat.stop()}

    def history(self, session, limit=50):
        self._call("whoami", session)
        return [dict(r, sender=r.get("sender") or "MIA") for r in self._chat.log.history(limit=limit)[0]]

    def items(self, session, kind):
        return self._route("get", "/api/items?kind=%s" % kind, session)

    def save_item(self, session, kind, item_id, text, source=None, due=None):
        return self._route("post", "/api/items", session, json={"kind": kind, "id": item_id, "text": text, "source": source, "due": due})

    def delete_item(self, session, kind, item_id):
        return self._route("delete", "/api/items?kind=%s&id=%s" % (kind, item_id), session)

    def trust(self, session):
        return self._route("get", "/api/trust", session)

    def set_trust(self, session, source, value):
        return self._route("post", "/api/trust", session, json={"source": source, "value": value})

    def persona(self, session):
        return self._route("get", "/api/persona", session)

    def save_persona(self, session, doc):
        return self._route("post", "/api/persona", session, json={"doc": doc})

    def vote(self, session, message_id, category, value):
        return self._route("post", "/api/vote", session, json={"subject": message_id, "category": category, "value": value})

    def score(self, session):
        return self._route("get", "/api/score", session)

    def counters(self, session):
        return self._route("get", "/api/counters", session)

    def reset_counter(self, session, name):
        return self._route("post", "/api/reset_counter", session, json={"name": name})

    def regenerate(self, session, message_id):
        return self._route("post", "/api/regenerate", session, json={"message_id": message_id})

    def speak_again(self, session, message_id):
        return self._route("post", "/api/speak_again", session, json={"message_id": message_id})

    def account(self, session, message_id):
        return self._route("get", "/api/account?message_id=%s" % message_id, session)

    def shown_run(self, session):
        return self._route("get", "/api/skill-runs/shown", session)

    def skill_run(self, session, run_id):
        return self._route("get", "/api/skill-runs/%s" % run_id, session)

    def delete_history(self, account, run_id):
        """Test adapter (A-144): the history record with the id of the run is deleted in the storage (IF-102); the run record of that run goes with it, no other"""
        self._store.put("history", run_id, {"text": "hello"}, account)
        self._store.delete("history", run_id, account)

    def run_with_variant(self, variant):
        raise unittest.SkipTest("IF-101 no workflow picks a character variant yet (REQ-CHV-008)")

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)

        def not_built(session=None, *args, **kwargs):
            self._call("whoami", session)                            # an unknown session is 401 unauthenticated, as for every request of the real Backend
            raise unittest.SkipTest("IF-101 %s is not in the real Backend yet" % name)
        return not_built


class _ChatTurnAdapter:
    """IF-201 on the real chat agent (amendment A-07): the ChatService with a scripted model and a worker that runs when the test calls `settle`. The accounts are
    plain names (the Backend has checked them). What is not built yet (expression and audio_chunk of an answer: N-2.5) skips
    the test; `stop` is real since A-56. The adapter turns the error class of the service into the one of the mock; production code does not import from tests/."""

    START = 1767571200                                              # 2026-01-05 00:00 UTC, a Monday: the clock 0 of the mock

    def __init__(self, answers=None, queue_limit=5, phases=()):
        import tempfile
        from errors import ServiceError
        from chat_log import ChatLog
        from chat_service import ChatError, ChatService
        from moods import MoodTracker
        from skill_digest import SkillDigestStep
        from mia_agent import Storage
        from storage_files import FileBackend
        self._answers, self._now, self._pending, self._callbacks = list(answers or []), 0.0, [], []
        folder = tempfile.mkdtemp()
        self._error, self._chat_error = ServiceError, ChatError
        self._chat = ChatService(self._deliver, ChatLog(os.path.join(folder, "chat.jsonl")), MoodTracker(os.path.join(REPO, "moods.json")), self._scripted_answer,
                                 queue_size=queue_limit, spawn=self._pending.append, votes=Storage(FileBackend(os.path.join(folder, "db"))),
                                 wall_clock=lambda: self.START + self._now, behaviours=lambda: _ChatApiAdapter.BEHAVIOURS,
                                 digest=SkillDigestStep(self._scripted_digest), declared_phases=lambda run: tuple(phases))      # v3: the step on a scripted model

    @staticmethod
    def _scripted_digest(messages):
        """the model of the digest step in the contract suite: it repeats the first 300 characters of the user text (a summary is shorter than the result, a reason stays in the wording)"""
        return [m["content"] for m in messages if m["role"] == "user"][-1][:300]

    def skill_turn(self, account, run, kind, payload):
        return self._call(lambda: self._chat.skill_turn(account, run, kind, payload))

    def _deliver(self, event, payload):
        for callback in list(self._callbacks):
            callback({"event": event, "payload": payload})

    def _scripted_answer(self, text, on_delta, on_emotion, should_stop):
        answer = self._answers.pop(0) if self._answers else ["Hello."]
        sentences, emotion = (answer["sentences"], answer.get("emotion")) if isinstance(answer, dict) else (answer, None)
        if emotion:
            on_emotion(emotion)
        shown = ""
        for sentence in sentences:
            shown = (shown + " " + sentence).strip()
            on_delta(shown)
        return shown

    def _call(self, fn):
        try:
            return fn()
        except self._chat_error as err:
            raise self._error(err.code, rule=err.rule)

    def send(self, account, text, client_id=None):
        ack = self._chat.send(text, client_id=client_id, sender=account, author=account)
        if not ack["ok"]:
            raise self._error(ack.get("code") or "no_code")      # A-62: a refusal without a code is no rate limit
        return {"id": ack["id"], "position": ack["position"]}

    def regenerate(self, account, message_id):
        return self._call(lambda: self._chat.regenerate(account, message_id))

    def speak_again(self, message_id):
        return self._call(lambda: self._chat.speak_again(message_id))

    def account(self, message_id):
        return self._call(lambda: self._chat.account(message_id))

    def vote(self, account, subject, category, value):
        return self._call(lambda: self._chat.vote(account, subject, category, value))

    def score(self):
        return self._chat.score()

    def counters(self):
        return self._chat.counters()

    def reset_counter(self, account, name):
        return self._call(lambda: self._chat.reset_counter(account, name))

    def advance_time(self, seconds):
        self._now += seconds

    def stop(self):
        return {"stopped": self._chat.stop()}

    def history(self, limit=50):
        return [dict(r, sender=r.get("sender") or "MIA") for r in self._chat.log.history(limit=limit)[0]]

    def status(self):
        return self._chat.status()

    def subscribe(self, callback):
        self._callbacks.append(callback)
        return lambda: self._callbacks.remove(callback)

    def settle(self):
        while self._pending:
            self._pending.pop(0)()


class _WorkflowLibraryAdapter:
    """IF-203 on the real WorkflowLibrary (amendment A-14): the real Storage with the file backend in a fresh folder, `costs` as IF-202 would deliver them.
    The adapter only turns the error class of the library into the one of the mock; production code does not import from tests/."""

    def __init__(self, costs=None):
        import inspect
        import tempfile
        from errors import ServiceError
        from mia_agent import Storage
        from storage_files import FileBackend
        from workflow_library import WorkflowLibrary, WorkflowLibraryError
        self._error, self._library_error = ServiceError, WorkflowLibraryError
        extra = {}
        if "is_owner" in inspect.signature(WorkflowLibrary).parameters:      # IF-203 v2 (A-121): the owner is the account that creates accounts, here "anna"; the pins are those of eval-spec.md
            extra = {"is_owner": lambda account: account == "anna", "pins": {"MP-light": "gemma4:12b-it-qat"}}
        self._library = WorkflowLibrary(Storage(FileBackend(tempfile.mkdtemp())), costs=costs, **extra)

    def __setattr__(self, name, value):
        if name == "fail_set_current_version_at":      # the test seam of TC-IF-203-17 belongs to the library, not to this adapter
            setattr(self._library, name, value)
        else:
            object.__setattr__(self, name, value)

    def __getattr__(self, name):
        method = getattr(self._library, name)

        def call(*args, **kwargs):
            try:
                return method(*args, **kwargs)
            except self._library_error as err:
                raise self._error(err.code, rule=err.rule, detail=err.detail) from err
        return call


class _SpeechAdapter:
    """IF-204 on the real SpeechService (amendment A-13): the engine is a fake Speaker that writes a short silent wav (no TTS packages, no model); the voice
    line `hello` is a wav made here. The adapter turns the error class of the service into the one of the mock; production code does not import from tests/."""

    def __init__(self, engine_down=False, lines=None):
        import tempfile
        import wave
        from errors import ServiceError
        from speech_service import SpeechError, SpeechService
        self._error, self._speech_error = ServiceError, SpeechError

        def silent_wav(path):
            with wave.open(path, "wb") as fp:
                fp.setnchannels(1)
                fp.setsampwidth(2)
                fp.setframerate(8000)
                fp.writeframes(b"\0\0" * 400)

        folder = tempfile.mkdtemp()
        for name in (lines if lines is not None else {"hello": b""}):
            silent_wav(os.path.join(folder, name + ".wav"))

        class FakeSpeaker:
            def render_voice(self, msg, output_file):
                if engine_down:
                    raise RuntimeError("engine down")
                silent_wav(output_file)
                return 0.05

        self._service = SpeechService(FakeSpeaker(), folder)

    def _translate(self, call, *args):
        try:
            return call(*args)
        except self._speech_error as err:
            raise self._error(err.code) from err

    def synthesize(self, sentence):
        return self._translate(self._service.synthesize, sentence)

    def voice_line(self, name):
        return self._translate(self._service.voice_line, name)


class _RunEventsAdapter:
    """IF-401 on the real run event log (amendment A-29): `run_events.RunEvents` on a fresh folder, one append-only file per run (REQ-LOG-005, A-28). The adapter only turns the error class
    of the provider into the one of the mock, which the suite expects, and builds a broken log for the order test (`inject_event` writes a raw line); production code does not import from tests/."""

    def __init__(self):
        import tempfile
        from errors import ServiceError
        from run_events import RunEvents, RunEventsError
        self._log = RunEvents(os.path.join(tempfile.mkdtemp(), "runs"))
        self._error, self._provider_error = ServiceError, RunEventsError

    def _call(self, name, *args, **kwargs):
        try:
            return getattr(self._log, name)(*args, **kwargs)
        except self._provider_error as err:
            raise self._error(err.code)

    def emit(self, run_id, type, payload, user, actor=None, plain=""):
        return self._call("emit", run_id, type, payload, user, actor=actor, plain=plain)

    def events(self, run_id):
        return self._call("events", run_id)

    def account(self, run_id):
        return self._call("account", run_id)

    def check_order(self, run_id):
        return self._call("check_order", run_id)

    def compare(self, run_a, run_b):
        return self._call("compare", run_a, run_b)

    def inject_event(self, run_id, event):
        """a raw event, bypassing emit (to build a broken log)"""
        path = self._log.path(run_id)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")


_FIXTURE_NODE = {"version": 1, "kind": "model", "title": "fixture step", "description": "a step of the contract fixtures", "tags": ["fixture"],
                 "status": "tested", "origin": {"by": "manual", "note": "contract fixture"}}
_FIXTURE_SKILL = """---
name: %s
version: 1
description: contract fixture %s
pipeline: %s
budget: {steps: 20, seconds: 60}
model: {profile: light}
---
"""


class _RunWorkflowAdapter:
    """IF-202 and IF-105 on the real runner (amendment A-31): `run_workflow.WorkflowRuns` over the real `Core` (skills, library.py, runner, run log) and the
    real WorkflowLibrary (IF-203), all in a fresh folder, with a fake model. The fixtures are the scripts of the mocks: the workflow `lookup` (three model
    steps search, read, judge; the answer "42") and `drifting` (two steps draft, polish with a schema; its first run needs 2 calls, every later run a retry
    in each step, so 4). One run of each is recorded when the adapter is built, so that the estimates are 3 and 2 calls. The clock of the runner stands
    still (the events of two equal runs are equal apart from the run id; the contract compares them without time). The pins are those of the project;
    the fake server holds MP-light. The adapter turns the error class of the provider into the one of the mock; production code does not import from tests/."""

    def __init__(self):
        import tempfile
        from errors import ServiceError
        from core import Core
        from library import Library
        from run_workflow import RunWorkflowError, WorkflowRuns
        from mia_agent import Storage
        from storage_files import FileBackend
        from workflow_library import WorkflowLibrary
        self._error, self._provider_error = ServiceError, RunWorkflowError
        folder = tempfile.mkdtemp()
        self._write_fixtures(folder)
        self.model = _FixtureModel()
        core = Core(os.path.join(folder, "skills"), Library(os.path.join(folder, "library")), os.path.join(folder, "runs"), model=self.model)
        core.runner.clock = lambda: 0.0
        self._runs = WorkflowRuns(None, core, pins={"MP-light": {"name": "gemma4:12b-it-qat", "digest": "38044be4f923"}},
                                  held=lambda: {"gemma4:12b-it-qat": "38044be4f923e5a5"})
        library = WorkflowLibrary(Storage(FileBackend(os.path.join(folder, "db"))), costs=self._runs.node_costs)
        self._runs.library = library
        for workflow, steps in (("lookup", ("search", "read", "judge")), ("drifting", ("draft", "polish"))):
            nodes = [{"id": "input", "kind": "data"}]
            edges = []
            for step in steps:
                edges.append({"from": nodes[-1]["id"], "to": step})
                nodes += [{"id": step, "kind": "process"}, {"id": step + "_out", "kind": "data"}]
                edges.append({"from": step, "to": step + "_out"})
            library.save("workflows", workflow, {"skill": workflow, "nodes": nodes, "edges": edges}, "contract")
            self._runs.run(workflow, 1, {}, {}, "contract")              # the recorded run the estimate is built from
        self.model.drift = True

    @staticmethod
    def _write_fixtures(folder):
        import json
        pipelines = {"lookup": ("search", "read", "judge"), "drifting": ("draft", "polish")}
        os.makedirs(os.path.join(folder, "skills"))
        for name, steps in pipelines.items():
            for step in steps:
                body = {"template": "Step %s." % step, "retries": 1}
                if name == "drifting":
                    body["schema"] = {"type": "object", "required": ["text"]}
                os.makedirs(os.path.join(folder, "library", "nodes", "view.fixture_" + step))
                with open(os.path.join(folder, "library", "nodes", "view.fixture_" + step, "1.json"), "w") as fp:
                    json.dump(dict(_FIXTURE_NODE, id="view.fixture_" + step, body=body), fp)
            entry = {"id": name, "version": 1, "title": name, "description": "contract fixture", "result": steps[-1], "status": "tested",
                     "origin": {"by": "manual", "note": "contract fixture"},
                     "nodes": [{"id": step, "use": "view.fixture_%s@1" % step, "output": step, "plain": step} for step in steps]}
            os.makedirs(os.path.join(folder, "library", "pipelines", name))
            with open(os.path.join(folder, "library", "pipelines", name, "1.json"), "w") as fp:
                json.dump(entry, fp)
            with open(os.path.join(folder, "skills", name + ".md"), "w") as fp:
                fp.write(_FIXTURE_SKILL % (name, name, name))

    def __getattr__(self, name):
        method = getattr(self._runs, name)

        def call(*args, **kwargs):
            try:
                return method(*args, **kwargs)
            except self._provider_error as err:
                raise self._error(err.code, detail=err.detail) from err
        return call


class _FixtureModel:
    """the fake model server of the fixtures: the step judge answers "42", the other text steps "ok"; a step with a schema answers valid JSON, and once
    `drift` is on, an invalid answer to the first message of a step (so one retry: two calls a step)"""

    def __init__(self):
        self.drift = False

    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        if schema is None:
            return "42" if messages[-1]["content"] == "Step judge." else "ok"
        return "not json" if self.drift and len(messages) == 1 else '{"text": "ok"}'


class _ToolCallsAdapter:
    """IF-402 on the real Tools and sandbox (amendment A-32): tool_calls.ToolCalls with the same scripted web page, search finding, work and trust entry as
    the mock and no sandbox (the real sandbox is stage 2 of N-2.4.2 T-03). The adapter turns the error class of the door into the one of the mock;
    production code does not import from tests/."""

    PAGE = "The tower is 330 m high. It was finished in 1889."

    def __init__(self):
        from errors import ServiceError
        from tool_calls import ToolCallError, ToolCalls

        class Scholar:
            def search(self, query, until=None, since=None):
                return {"works": [{"doi": "10.1/x", "title": "On towers", "date": "2001"}], "errors": {}, "dropped": []}

        self._error, self._tool_error = ServiceError, ToolCallError
        self._tools = ToolCalls(web_search=self._search, fetch_page=self._fetch, scholar=Scholar(), trust=lambda url: {"class": "web", "score": 0.5})

    @staticmethod
    def _search(query):
        return {"query": query, "results": [{"url": "https://example.org/a", "title": "A", "snippet": "The tower is 330 m high."}]}

    def _fetch(self, url):
        if url != "https://example.org/a":
            raise OSError("not found")
        return {"ref": url, "url": url, "title": "A", "text": self.PAGE}

    def call(self, run, tool, args):
        try:
            return self._tools.call(run, tool, args)
        except self._tool_error as err:
            raise self._error(err.code, detail=err.detail)


class _GraphApiAdapter:
    """IF-104 on the real routes of the Backend (amendment A-51, N-2.1 T-04): `graph_api.create_graph_blueprint` on the real WorkflowLibrary (IF-203) and the
    Storage layer with the file backend in a fresh folder, behind the real guard and login of `accounts_api` (the cookie `mia_session` of IF-104 v1). The
    session token of the suite is the value of that cookie; every call is one HTTP request of a client without a cookie jar that sends it. The adapter
    only turns the error body of a route into the error class of the mock; production code does not import from tests/."""

    ACCOUNTS = {"anna": "pw-anna", "ben": "pw-ben"}                  # the accounts of the mock, so that the same suite runs on both

    def __init__(self):
        import tempfile
        from urllib.parse import quote
        from errors import ApiError
        from flask import Flask
        from mia_agent import Storage
        from storage_files import FileBackend
        from workflow_library import WorkflowLibrary
        import accounts
        import accounts_api
        from graph_api import create_graph_blueprint
        store = Storage(FileBackend(tempfile.mkdtemp()))
        for name, password in self.ACCOUNTS.items():
            accounts.create(store, name, password, "contract suite")
        app = Flask(__name__)
        accounts_api.install(app, _NoSockets(), store, allowed_origins=lambda: [])
        app.register_blueprint(create_graph_blueprint(WorkflowLibrary(store)))
        self._http, self._error, self._quote, self._cookie = app.test_client(use_cookies=False), ApiError, quote, accounts_api.COOKIE

    def _request(self, method, path, session=None, **kwargs):
        headers = {"Cookie": "%s=%s" % (self._cookie, session)} if session else {}
        got = getattr(self._http, method)(path, headers=headers, **kwargs)
        body = got.get_json(silent=True)
        if got.status_code >= 400:
            body = body if isinstance(body, dict) else {}
            raise self._error(got.status_code, body.get("error"), rule=body.get("rule"), detail=body.get("detail"))
        return got, body

    def _path(self, kind, record_id=None, action=None):
        return "/".join(["/api", self._quote(kind, safe="")] + [self._quote(part, safe="") for part in (record_id, action) if part is not None])

    def login(self, user, password):
        got, _ = self._request("post", "/api/login", json={"user": user, "password": password})
        return next(value.split("=", 1)[1].split(";", 1)[0] for value in got.headers.getlist("Set-Cookie") if value.startswith(self._cookie + "="))

    def list_ids(self, session, kind):
        return self._request("get", self._path(kind), session)[1]

    def read(self, session, kind, record_id, version=None):
        return self._request("get", self._path(kind, record_id), session, query_string={} if version is None else {"version": version})[1]

    def save(self, session, kind, record_id, doc, expected_version=None):
        body = {"doc": doc} if expected_version is None else {"doc": doc, "expected_version": expected_version}
        return self._request("put", self._path(kind, record_id), session, json=body)[1]

    def history(self, session, kind, record_id):
        return self._request("get", self._path(kind, record_id, "history"), session)[1]

    def diff(self, session, kind, record_id, a, b):
        return self._request("get", self._path(kind, record_id, "diff"), session, query_string={"a": a, "b": b})[1]

    def restore(self, session, kind, record_id, version):
        return self._request("post", self._path(kind, record_id, "restore"), session, json={"version": version})[1]


class _NoSockets:
    """the Socket.IO server that accounts_api.install expects; IF-104 has no sockets"""

    def disconnect(self, sid):
        pass


def _real_graph_tables():
    """graph_tables with the real graph_rules (A-60). The mocks have a module of the same name, graph_rules, and the mock side of a suite
    imports it first; a plain `import graph_tables` would then validate with the cached mock rules, so the real side tested the mock."""
    import importlib.util

    def load(name):
        spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    mock = sys.modules.get("graph_rules")
    sys.modules["graph_rules"] = load("graph_rules")
    try:
        return load("graph_tables")
    finally:
        if mock is None:
            sys.modules.pop("graph_rules")
        else:
            sys.modules["graph_rules"] = mock


def real_subject(interface, **options):
    """The real provider of an interface once its node is integrated (amendment A-02: IF-301, IF-302, IF-102 of the Database; amendment A-05, A-07: IF-101 and IF-201 as far as built; A-32: IF-402); None until then."""
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    if interface == "IF-301":
        return _real_graph_tables()
    if interface == "IF-302":
        import record_tables
        return record_tables
    if interface == "IF-102":
        return _StorageAdapter()
    if interface == "IF-101":
        return _ChatApiAdapter(**options)
    if interface == "IF-201":
        return _ChatTurnAdapter(**options)
    if interface == "IF-203":
        return _WorkflowLibraryAdapter(**options)
    if interface == "IF-401":
        return _RunEventsAdapter()
    if interface in ("IF-202", "IF-105"):
        return _RunWorkflowAdapter()
    if interface == "IF-204":
        return _SpeechAdapter(**options)
    if interface == "IF-402":
        return _ToolCallsAdapter()
    if interface == "IF-104":
        return _GraphApiAdapter()
    if interface == "IF-406":
        return _KokoroSetupAdapter()
    if interface == "IF-407":
        return _KokoroRegistryAdapter()
    if interface == "IF-408":
        return _KokoroContextAdapter()
    if interface == "IF-409":
        return _KokoroModelAdapter()
    if interface == "IF-410":
        return _KokoroAccessAdapter()
    return None
