"""The set-up function of the core (G-V4.KOKORO T-02, IF-406 v2): the registry and the access check belong to the services, `trusted_code` switches trusted transforms off,
and a build changes no module (REQ-KOK-001 to 005, 045). Scripted model only. Run with: python tests/test_kokoro_setup.py"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import agent_registry                     # noqa: E402
import graph_model                        # noqa: E402
import kokoro_setup                       # noqa: E402
import storage                            # noqa: E402
from library import Library               # noqa: E402
from pipeline_model import ModelProfiles  # noqa: E402
from storage_files import FileBackend     # noqa: E402
from toolbox import ToolboxError          # noqa: E402


class Model:
    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        return "hello"


class Access:
    def account_of(self, request):
        return "anna"

    def is_owner(self, account):
        return account == "anna"


def build(**more):
    work = tempfile.mkdtemp(prefix="setup-")
    settings = {"data_dir": work, "root": work, "skills_dir": os.path.join(REPO, "skills"), "library_dir": os.path.join(REPO, "library")}
    return kokoro_setup.build(dict(settings, **more.pop("settings", {})), model=Model(), **more)


def transform(tid):
    return json.dumps({"id": tid, "version": 1, "inputs": {"type": "object"}, "outputs": {"type": "number"}, "code": "def run(args):\n    return args['x'] * 2\n"})


class Setup(unittest.TestCase):
    def test_the_services_hold_the_registry_of_their_parts(self):
        """Example: build with parts "one" (ping): services.registry.functions() is ["ping"], and the core runs it as a function."""
        services = build(parts=[agent_registry.AgentParts("one", {"ping": len})])
        self.assertEqual(list(services.registry.functions()), ["ping"])
        self.assertIn("ping", services.core.runner.functions)

    def test_without_parts_the_registry_is_empty(self):
        """Example: no parts, no functions of an agent, no apply_rules."""
        services = build()
        self.assertEqual(services.registry.functions(), {})
        self.assertNotIn("apply_rules", services.core.runner.functions)

    def test_the_harness_has_the_targets_of_the_parts(self):
        """Example: parts with a target "mine": the services' harness has it."""
        services = build(parts=[agent_registry.AgentParts("one", {}, targets=lambda h: {"mine": len})])
        self.assertIn("mine", services.harness.targets)

    def test_without_an_access_check_nobody_is_logged_in_and_nobody_is_owner(self):
        """Example: account_of(request) is None and is_owner("anna") is False; the toolbox does not trust anna."""
        services = build()
        self.assertEqual((services.access.account_of(None), services.access.is_owner("anna")), (None, False))
        services.toolbox.import_transform(transform("t.one"), "anna")
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.set_trust("t.one", "trusted", "anna")
        self.assertEqual(caught.exception.code, "owner_only")

    def test_the_access_check_the_agent_hands_in_decides_who_is_owner(self):
        """Example: an Access whose owner is anna: the services keep that object and anna may trust a transform."""
        access = Access()
        services = build(access=access)
        self.assertIs(services.access, access)
        services.toolbox.import_transform(transform("t.one"), "anna")
        services.toolbox.set_trust("t.one", "trusted", "anna")
        self.assertEqual(services.toolbox.look_up("t.one")["trust"], "trusted")

    def test_trusted_code_defaults_to_on_and_false_refuses_trusted_transforms(self):
        """Example: x=21 gives 42 by default; with trusted_code False the same trusted transform is refused as `trusted_code_off`."""
        for setting, expected in ((None, 42), (False, "trusted_code_off")):
            with self.subTest(trusted_code=setting):
                services = build(access=Access(), settings={} if setting is None else {"trusted_code": setting})
                services.toolbox.import_transform(transform("t.one"), "anna")
                services.toolbox.set_trust("t.one", "trusted", "anna")
                try:
                    got = services.toolbox.run("t.one", {"x": 21})
                except ToolboxError as refused:
                    got = refused.code
                self.assertEqual(got, expected)

    def test_trusted_code_off_does_not_change_the_untrusted_refusal(self):
        """Example: an untrusted transform is `untrusted` whatever the setting says."""
        services = build(settings={"trusted_code": False})
        services.toolbox.import_transform(transform("t.two"), "anna")
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.run("t.two", {"x": 1})
        self.assertEqual(caught.exception.code, "untrusted")

    def test_trusted_code_off_refuses_stages_too(self):
        """Example: run_stage of a trusted shipped entry is `trusted_code_off`."""
        services = build(settings={"trusted_code": False})
        services.toolbox.seed_controls()
        with self.assertRaises(ToolboxError) as caught:
            services.toolbox.run_stage("control.map", {}, {}, {})
        self.assertEqual(caught.exception.code, "trusted_code_off")

    def test_a_build_leaves_the_registry_module_without_state(self):
        """Example: after two builds agent_registry still has no module-level registry."""
        build(parts=[agent_registry.AgentParts("one", {"ping": len})])
        build(parts=[agent_registry.AgentParts("two", {"pong": len})])
        self.assertFalse([n for n in ("_registered", "_listeners", "DEFAULT_AGENT") if hasattr(agent_registry, n)])


class Untouched:
    """a backend that is not open: any use is recorded and raises, as a database that does not answer (REQ-API-050)"""
    def __init__(self):
        self.used = []

    def __getattr__(self, name):
        self.used.append(name)
        raise ConnectionError("the store is down")


def compose(work, backend=None, store=None, **more):
    """the parts of make_services made by hand, as an agent that has its own objects does it"""
    backend = backend if backend is not None else FileBackend(os.path.join(work, "db"))
    runs = os.path.join(work, "runs")
    os.makedirs(runs, exist_ok=True)
    settings = more.pop("settings", {})
    return kokoro_setup.make_services(
        settings=settings, backend=backend, store=store if store is not None else storage.Storage(backend), model=more.pop("model", Model()), profiles=ModelProfiles.from_settings(settings),
        library=Library(os.path.join(REPO, "library"), None, os.path.join(runs, "library.sqlite")), registry=more.pop("registry", agent_registry.registry([])),
        access=more.pop("access", kokoro_setup.NoAccess()), runs_dir=runs, skills_dir=os.path.join(REPO, "skills"), **more)


class MakeServices(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="compose-")

    def test_build_is_the_default_composition_and_gives_the_same_fields(self):
        """Example: build and make_services hand back the same names (IF-406: Services)."""
        names = set(vars(build()))
        self.assertEqual(names, set(vars(compose(self.work))))
        self.assertLessEqual({"settings", "backend", "store", "model", "profiles", "graphs", "library", "workflows", "toolbox", "core", "harness", "reader", "writer", "builder_runs", "build_context",
                              "read_context", "access", "registry"}, names)

    def test_the_objects_handed_in_are_the_ones_the_services_use(self):
        """Example: the backend, store, model, library and access of the caller are on the services, the core runs on that library and model, the workflows on that store."""
        backend, model, access = FileBackend(os.path.join(self.work, "db")), Model(), Access()
        store = storage.Storage(backend)
        services = compose(self.work, backend=backend, store=store, model=model, access=access)
        self.assertEqual([services.backend, services.store, services.model, services.access], [backend, store, model, access])
        self.assertIs(services.core.library, services.library)
        self.assertIs(services.core.runner.model.model, model)           # the harness counts the calls: CountingModel around it
        self.assertIs(services.workflows.storage, store)
        self.assertIs(services.toolbox.library, services.workflows)

    def test_a_backend_that_is_not_open_is_not_touched_at_build_time(self):
        """Example: a backend that raises on every use: make_services returns, nothing was used; a store built on it is unreachable only when it is used."""
        down = Untouched()
        services = compose(self.work, backend=down, store=storage.Storage(down), graphs=graph_model.live_store(down))
        self.assertEqual(down.used, [])
        with self.assertRaises(ConnectionError):
            services.core.graph_store.tables.get("graphs", "x")

    def test_core_options_workflow_options_toolbox_options_and_graphs_reach_their_parts(self):
        """Example: functions=ping on the core, pins on the workflows, trusted_code False on the toolbox, the graph model of the caller as the core's graph_store."""
        graphs = graph_model.GraphModel(storage.Storage(FileBackend(os.path.join(self.work, "other"))), "anna")
        services = compose(self.work, graphs=graphs, core_options={"functions": {"ping": len}}, workflow_options={"pins": {"light": "m1"}}, toolbox_options={"trusted_code": False})
        self.assertIn("ping", services.core.runner.functions)
        self.assertEqual(services.workflows._pins(), {"light": "m1"})
        self.assertFalse(services.toolbox.trusted_code)
        self.assertIs(services.core.graph_store, graphs)
        self.assertIs(services.graphs, graphs)

    def test_a_second_store_of_the_caller_is_not_the_graph_store(self):
        """Example: the workflows' store and the graph backend are two objects (MIA's votes on files, her graphs on the database); each service keeps its own."""
        votes = storage.Storage(FileBackend(os.path.join(self.work, "votes")))
        graph_backend = FileBackend(os.path.join(self.work, "graphs"))
        services = compose(self.work, backend=graph_backend, store=votes)
        self.assertIs(services.workflows.storage, votes)
        self.assertIs(services.backend, graph_backend)
        self.assertIs(services.reader.storage.backend, graph_backend)
        self.assertIs(services.writer.storage.backend, graph_backend)

    def test_two_compositions_share_nothing(self):
        """Example: parts "one" and "two" on two folders: each registry, core, store and toolbox is its own, and neither sees the other's function."""
        one = compose(os.path.join(self.work, "a"), registry=agent_registry.registry([agent_registry.AgentParts("one", {"ping": len})]))
        two = compose(os.path.join(self.work, "b"), registry=agent_registry.registry([agent_registry.AgentParts("two", {"pong": len})]))
        for name in ("registry", "core", "store", "backend", "workflows", "toolbox", "harness", "graphs", "library"):
            self.assertIsNot(getattr(one, name), getattr(two, name), name)
        self.assertIn("ping", one.core.runner.functions)
        self.assertNotIn("ping", two.core.runner.functions)
        self.assertNotIn("pong", one.core.runner.functions)
        self.assertEqual(sorted(vars(one)), sorted(vars(two)))

    def test_options_are_not_kept_between_two_compositions(self):
        """Example: the first composition gets pins, the second none: the second has no pins."""
        compose(os.path.join(self.work, "a"), workflow_options={"pins": {"light": "m1"}})
        self.assertEqual(compose(os.path.join(self.work, "b")).workflows._pins(), {})

    def test_build_opens_the_backend_and_uses_the_settings(self):
        """Example: build on data_dir: its backend is a FileBackend in data_dir/db, the store is on it."""
        services = build()
        self.assertIsInstance(services.backend, FileBackend)
        self.assertIs(services.store.backend, services.backend)


if __name__ == "__main__":
    unittest.main()
