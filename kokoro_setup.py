"""
One set-up function for the core (G-V4.KOKORO prototype, finding 5): settings in, the core's services out. It is the composition root an agent calls instead of
copying the wiring of web_app.py. It builds, and imports, nothing of MIA, the web or any voice: an agent adds its own tables, functions and evaluation
targets through the `tables` and `parts` arguments (storage.TableSet, agent_registry.AgentParts); they belong to the services returned, no module keeps them (D-973).

    services = kokoro_setup.build({"data_dir": "/tmp/x", "skills_dir": "skills", "library_dir": "library"}, model=my_model)
    services.core.run("summarize", {"text": "..."}); services.store.put(...); services.read_context(descriptor, question)

Settings (all optional; the names are those of MIA's configuration where it has one): `root` (base of relative paths, default the folder of this file), `data_dir`
(default "data"), `skills_dir`, `library_dir`, `runs_dir`, `store` ("files" or "database" with `database_url`), `version`, `llm_options`, `version_light`,
`llm_options_light`, `version_tiny`, `llm_options_tiny`, `default_profile`, `keep_alive`, `address`, `port`, `author` (who writes the graphs, default "agent"), `trusted_code` (default True; False refuses every trusted transform of this agent, IF-406 v2).
The names the core would otherwise carry are settings too (REQ-KOK-037), each with a neutral default (REQ-KOK-038): `shipped_author`, `shipped_evidence` (the author and the evidence of the shipped transforms),
`reason_imported` (why an imported transform is untrusted), `default_user` (the user of a run that has none), `unreachable_text` (the sentence of an unreachable model server), `store_name` (the file name of the files store's format marker).
`access`: the agent's check, an object with `account_of(request)` and `is_owner(account)` (IF-410 v2; none = nobody is logged in and nobody is owner).
`model`: any object with chat(messages, schema, model, profile, options) -> text (a scripted one in tests); without it an Ollama model is built from the settings.
"""
import os
import types

try:
    from . import agent_registry, context_builder, graph_model, graph_service, storage, workflow_library
    from .core import Core
    from .harness import Harness
    from .library import Library
    from .mia_kokoro import constants as core_constants
    from .pipeline_model import ModelProfiles, ModelTurns, OllamaModel, TurnClient
    from .storage_files import FileBackend
    from .toolbox import Toolbox
except ImportError:  # used as plain script / in tests
    import agent_registry
    import context_builder
    import graph_model
    import graph_service
    import storage
    import workflow_library
    from core import Core
    from harness import Harness
    from library import Library
    from mia_kokoro import constants as core_constants
    from pipeline_model import ModelProfiles, ModelTurns, OllamaModel, TurnClient
    from storage_files import FileBackend
    from toolbox import Toolbox

HERE = os.path.dirname(os.path.abspath(__file__))


def open_backend(settings, root):
    """the backend the settings name: files in `data_dir`/db, or PostgreSQL (psycopg only where it is used)"""
    if settings.get("store", "files") == "files":
        return FileBackend(os.path.join(root, settings.get("data_dir", "data"), "db"), settings.get("store_name", core_constants.NEUTRAL_STORE_NAME))
    if settings.get("store") != "database" or not settings.get("database_url"):
        raise ValueError('the setting "store" is "files" or "database" (with "database_url")')
    try:
        from .storage_postgres import PostgresBackend
    except ImportError:
        from storage_postgres import PostgresBackend
    return PostgresBackend(settings["database_url"])


def open_model(settings, profiles):
    from ollama import Client      # only an agent that has no model of its own needs it
    host = settings.get("ollama_host") or "http://%s:%s" % (settings.get("address", "localhost"), settings.get("port", 11434))
    client = TurnClient(Client(host=host), ModelTurns(), "background", settings.get("unreachable_text", core_constants.NEUTRAL_UNREACHABLE_TEXT))
    return OllamaModel.from_profiles(client, profiles, keep_alive=settings.get("keep_alive"))


class NoAccess:
    """IF-410 v2 without an agent's check: nobody is logged in, nobody is owner"""
    def account_of(self, request):
        return None

    def is_owner(self, account):
        return False


def make_services(*, settings, backend, store, model, profiles, library, registry, access, runs_dir, skills_dir, graphs=None, core_options=None, workflow_options=None, toolbox_options=None):
    """the services from objects the caller made: the one composition both `build` and an agent with its own wiring call (IF-406 v3). Nothing is opened or touched here, so a backend that is not up yet
    (a database that does not answer) may be handed in as it is: it is used when a service first uses it.
    `backend` is where the graph services (reader, writer, builder runs) work; `store` is the Storage the workflow library keeps its records on (it may be a second one, on another backend);
    `graphs` the GraphModel the core runs stored skills from (default: one on `store` with the `author` setting); `registry`, `access`: see the module text;
    `core_options`: more keyword arguments of Core (sandbox, tool_calls, functions, ...), `workflow_options`: of WorkflowLibrary (pins, graphs, ...), `toolbox_options`: of Toolbox (events, trusted_code)."""
    settings = dict(settings or {})
    graphs = graphs if graphs is not None else graph_model.GraphModel(store, settings.get("author", "agent"))
    trusted_code = settings.get("trusted_code", True)
    workflows = workflow_library.WorkflowLibrary(store, **{"is_owner": access.is_owner, **(workflow_options or {})})
    core = Core(skills_dir, library, runs_dir, **{"model": model, "graph_store": graphs, "registry": registry,
                                                  "default_user": settings.get("default_user", core_constants.NEUTRAL_DEFAULT_USER), **(core_options or {})})
    toolbox = Toolbox(workflows, access.is_owner, **{
        "events": None, "trusted_code": trusted_code,
        "shipped_author": settings.get("shipped_author", core_constants.NEUTRAL_SHIPPED_AUTHOR),
        "shipped_evidence": settings.get("shipped_evidence", core_constants.NEUTRAL_SHIPPED_EVIDENCE),
        "reason_imported": settings.get("reason_imported", core_constants.NEUTRAL_REASON_IMPORTED), **(toolbox_options or {})})
    return types.SimpleNamespace(
        settings=settings, backend=backend, store=store, model=model, profiles=profiles, graphs=graphs, library=library, workflows=workflows,
        registry=registry, access=access, trusted_code=trusted_code,
        toolbox=toolbox, core=core, harness=Harness(core, registry=registry),
        reader=graph_service.GraphReader(backend), writer=graph_service.GraphWriter(backend, graph_service.GraphReader(backend)),
        builder_runs=graph_service.BuilderRuns(backend, context_builder.core_build(core)),
        build_context=context_builder.core_build(core), read_context=core.runner.functions["read_context"])


def build(settings=None, *, model=None, tables=(), parts=(), access=None):
    """the services of the core for `settings`; `tables`: the agent's storage.TableSet list, `parts`: its agent_registry.AgentParts list, `access`, `model`: see the module text.
    The default composition: the backend of the settings, a Storage on it, the profiles and model of the settings, the library at its default paths, then `make_services`.
    Nothing of MIA is loaded unless the caller passes it in, and no module-level variable changes: the parts live in `services.registry`."""
    settings = dict(settings or {})
    registry = agent_registry.registry(parts)
    root = settings.get("root") or HERE
    path = lambda key, default: os.path.join(root, settings.get(key, default))      # noqa: E731
    backend = open_backend(settings, root)
    store = storage.Storage(backend, tables=list(tables))
    profiles = ModelProfiles.from_settings(settings)
    model = model if model is not None else open_model(settings, profiles)
    runs_dir = path("runs_dir", os.path.join(settings.get("data_dir", "data"), "runs"))
    os.makedirs(runs_dir, exist_ok=True)
    library = Library(path("library_dir", "library"), None, os.path.join(runs_dir, "library.sqlite"))
    return make_services(settings=settings, backend=backend, store=store, model=model, profiles=profiles, library=library, registry=registry,
                         access=access if access is not None else NoAccess(), runs_dir=runs_dir, skills_dir=path("skills_dir", "skills"))
