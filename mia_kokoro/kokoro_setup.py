# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""One set-up function for the core: settings in, the core's services out.

(G-V4.KOKORO prototype, finding 5.) It is the composition root an agent calls instead
of copying the wiring of web_app.py. It builds, and imports, nothing of MIA, the web
or any voice: an agent adds its own tables, functions and evaluation targets through
the `tables` and `parts` arguments (storage.TableSet, agent_registry.AgentParts); they
belong to the services returned, no module keeps them (D-973).

    services = kokoro_setup.build(
        {"data_dir": "/tmp/x", "skills_dir": "skills", "library_dir": "library"},
        model=my_model)
    services.core.run("summarize", {"text": "..."}); services.store.put(...)
    services.read_context(descriptor, question)

Settings (all optional; the names are those of MIA's configuration where it has one):
`root` (base of relative paths, default the working folder), `data_dir`
(default "data"), `skills_dir`, `library_dir`, `runs_dir`, `store` ("files" or
"database" with `database_url`), `version`, `llm_options`, `version_light`,
`llm_options_light`, `version_tiny`, `llm_options_tiny`, `default_profile`,
`keep_alive`, `address`, `port`, `author` (who writes the graphs, default "agent"),
`trusted_code` (default True; False refuses every trusted transform of this agent,
IF-406 v2).
The names the core would otherwise carry are settings too (REQ-KOK-037), each with a
neutral default (REQ-KOK-038): `shipped_author`, `shipped_evidence` (the author and
the evidence of the shipped transforms), `reason_imported` (why an imported transform
is untrusted), `default_user` (the user of a run that has none), `unreachable_text`
(the sentence of an unreachable model server), `store_name` (the file name of the
files store's format marker).
`access`: the agent's check, an object with `account_of(request)` and
`is_owner(account)` (IF-410 v2; none = nobody is logged in and nobody is owner).
`model`: any object with chat(messages, schema, model, profile, options) -> text (a
scripted one in tests); without it an Ollama model is built from the settings.
"""

import os
import types
from collections.abc import Iterable, Mapping
from typing import Any, NotRequired, Required, TypedDict, Unpack

from . import (
    agent_registry,
    constants,
    context_builder,
    events,
    graph_model,
    graph_service,
    storage,
    workflow_library,
)
from .core import Core
from .harness import Harness
from .keywords import check_keywords
from .kokoro_setup_constants import OLLAMA_HOST, OLLAMA_PORT
from .library import Library
from .pipeline_model import ModelProfiles, ModelTurns, OllamaModel, TurnClient
from .run_log import ReplacedTransforms
from .storage_files import FileBackend
from .toolbox import Toolbox


def open_backend(settings: Mapping[str, Any], root: str) -> Any:
    """The backend the settings name.

    Files in `data_dir`/db, or PostgreSQL (psycopg only where it is used).

    Raises:
        ValueError: If "store" is neither, or a database has no URL.
    """
    if settings.get("store", "files") == "files":
        return FileBackend(
            os.path.join(root, settings.get("data_dir", "data"), "db"),
            settings.get("store_name", constants.NEUTRAL_STORE_NAME),
        )
    if settings.get("store") != "database" or not settings.get("database_url"):
        raise ValueError(
            'the setting "store" is "files" or "database" (with "database_url")'
        )
    from .storage_postgres import PostgresBackend

    return PostgresBackend(settings["database_url"])


def open_model(settings: Mapping[str, Any], profiles: ModelProfiles) -> OllamaModel:
    """The Ollama model of the settings."""
    # only an agent that has no model of its own needs it
    from ollama import Client

    host = settings.get("ollama_host") or (
        f"http://{settings.get('address', OLLAMA_HOST)}"
        f":{settings.get('port', OLLAMA_PORT)}"
    )
    client = TurnClient(
        Client(host=host),
        ModelTurns(),
        "background",
        settings.get("unreachable_text", constants.NEUTRAL_UNREACHABLE_TEXT),
    )
    return OllamaModel.from_profiles(
        client, profiles, keep_alive=settings.get("keep_alive")
    )


class NoAccess:
    """IF-410 v2 without an agent's check: nobody is logged in, nobody is owner."""

    def account_of(self, request: object) -> None:
        """Nobody."""

    def is_owner(self, account: object) -> bool:
        """No."""
        return False


class ServiceParts(TypedDict):
    """What `make_services` takes.

    `backend` is where the graph services (reader, writer, builder runs) work; `store`
    is the Storage the workflow library keeps its records on (it may be a second one,
    on another backend); `graphs` the GraphModel the core runs stored skills from
    (default: one on `store` with the `author` setting); `registry`, `access`: see the
    module text; `core_options`: more keyword arguments of Core (sandbox, tool_calls,
    functions, ...), `workflow_options`: of WorkflowLibrary (pins, graphs, ...),
    `toolbox_options`: of Toolbox (events, trusted_code).
    """

    settings: Required[Mapping[str, Any] | None]
    backend: Required[Any]
    store: Required[Any]
    model: Required[Any]
    profiles: Required[Any]
    library: Required[Library]
    registry: Required[agent_registry.Registry]
    access: Required[Any]
    runs_dir: Required[str]
    skills_dir: Required[str]
    graphs: NotRequired[Any]
    core_options: NotRequired[Mapping[str, Any] | None]
    workflow_options: NotRequired[Mapping[str, Any] | None]
    toolbox_options: NotRequired[Mapping[str, Any] | None]


def make_services(**given: Unpack[ServiceParts]) -> types.SimpleNamespace:
    """The services from objects the caller made (IF-406 v3).

    It is the one composition both `build` and an agent with its own wiring call.
    Nothing is opened or touched here, so a backend that is not up yet (a database
    that does not answer) may be handed in as it is: it is used when a service first
    uses it.

    Args:
        **given: See `ServiceParts`.
    """
    check_keywords(
        "make_services",
        given,
        ServiceParts.__optional_keys__,
        ServiceParts.__required_keys__,
    )
    settings = dict(given["settings"] or {})
    store, access = given["store"], given["access"]
    graphs = given.get("graphs")
    if graphs is None:
        graphs = graph_model.GraphModel(store, settings.get("author", "agent"))
    trusted_code = settings.get("trusted_code", True)
    workflows = workflow_library.WorkflowLibrary(
        store,
        **{"is_owner": access.is_owner, **(given.get("workflow_options") or {})},
    )
    core = _make_core(given, settings, graphs)
    toolbox = _make_toolbox(given, settings, workflows, core)
    backend, registry = given["backend"], given["registry"]
    return types.SimpleNamespace(
        settings=settings,
        backend=backend,
        store=store,
        model=given["model"],
        profiles=given["profiles"],
        graphs=graphs,
        library=given["library"],
        workflows=workflows,
        registry=registry,
        access=access,
        trusted_code=trusted_code,
        toolbox=toolbox,
        core=core,
        harness=Harness(core, registry=registry),
        reader=graph_service.GraphReader(backend),
        writer=graph_service.GraphWriter(backend, graph_service.GraphReader(backend)),
        builder_runs=graph_service.BuilderRuns(
            backend, context_builder.core_build(core)
        ),
        build_context=context_builder.core_build(core),
        read_context=core.runner.functions["read_context"],
    )


def _make_core(given: ServiceParts, settings: Mapping[str, Any], graphs: Any) -> Core:
    options: dict[str, Any] = {
        "model": given["model"],
        "graph_store": graphs,
        "root": settings.get("root"),
        "registry": given["registry"],
        "default_user": settings.get("default_user", constants.NEUTRAL_DEFAULT_USER),
        # the toolbox option wins over the setting, as for `services.toolbox`
        "trusted_code": (given.get("toolbox_options") or {}).get(
            "trusted_code", settings.get("trusted_code", True)
        ),
        **(given.get("core_options") or {}),
    }
    return Core(given["skills_dir"], given["library"], given["runs_dir"], **options)


def _make_toolbox(
    given: ServiceParts,
    settings: Mapping[str, Any],
    workflows: Any,
    core: Core,
) -> Toolbox:
    options: dict[str, Any] = {
        # a replaced trusted transform is recorded in this agent's run log
        "events": events.EventStream(sink=ReplacedTransforms(lambda: core.run_log)),
        "trusted_code": settings.get("trusted_code", True),
        "shipped_author": settings.get(
            "shipped_author", constants.NEUTRAL_SHIPPED_AUTHOR
        ),
        "shipped_evidence": settings.get(
            "shipped_evidence", constants.NEUTRAL_SHIPPED_EVIDENCE
        ),
        "reason_imported": settings.get(
            "reason_imported", constants.NEUTRAL_REASON_IMPORTED
        ),
        **(given.get("toolbox_options") or {}),
    }
    return Toolbox(workflows, given["access"].is_owner, **options)


def _path(root: str, settings: Mapping[str, Any], key: str, default: str) -> str:
    """The path of the setting `key`, relative to `root`."""
    return os.path.join(root, settings.get(key, default))


def build(
    settings: Mapping[str, Any] | None = None,
    *,
    model: Any = None,
    tables: Iterable[Any] = (),
    parts: Iterable[agent_registry.AgentParts] = (),
    access: Any = None,
) -> types.SimpleNamespace:
    """The services of the core for `settings`.

    `tables`: the agent's storage.TableSet list, `parts`: its agent_registry.AgentParts
    list, `access`, `model`: see the module text. The default composition: the backend
    of the settings, a Storage on it, the profiles and model of the settings, the
    library at its default paths, then `make_services`. Nothing of MIA is loaded unless
    the caller passes it in, and no module-level variable changes: the parts live in
    `services.registry`.
    """
    settings = dict(settings or {})
    registry = agent_registry.registry(parts)
    root = settings.get("root") or os.getcwd()
    settings["root"] = root
    backend = open_backend(settings, root)
    store = storage.Storage(backend, tables=list(tables))
    profiles = ModelProfiles.from_settings(settings)
    model = model if model is not None else open_model(settings, profiles)
    runs_default = os.path.join(settings.get("data_dir", "data"), "runs")
    runs_dir = _path(root, settings, "runs_dir", runs_default)
    os.makedirs(runs_dir, exist_ok=True)
    library = Library(
        _path(root, settings, "library_dir", "library"),
        None,
        os.path.join(runs_dir, "library.sqlite"),
    )
    return make_services(
        settings=settings,
        backend=backend,
        store=store,
        model=model,
        profiles=profiles,
        library=library,
        registry=registry,
        access=access if access is not None else NoAccess(),
        runs_dir=runs_dir,
        skills_dir=_path(root, settings, "skills_dir", "skills"),
    )
