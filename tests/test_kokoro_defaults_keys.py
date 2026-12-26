"""The settings that replace the core's defaults (G-V4.KOKORO.FOLDER T-15 step 3, REQ-KOK-037, REQ-KOK-038; the protected scan is TC-KOK-008).
Keys: shipped_author, shipped_evidence, reason_imported, default_user, unreachable_text, store_name. A set key is the value the step uses; the classes
keep their old defaults for the callers that construct them directly (MIA's stores and stand-alone tools), the set-up of the core (kokoro_setup.build)
takes neutral ones, so an agent that sets nothing sees no name of MIA. Run with: python tests/test_kokoro_defaults_keys.py"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import graph_model                                          # noqa: E402
import kokoro_setup                                         # noqa: E402
from pipeline import Runner                                 # noqa: E402
from pipeline_model import ModelServerUnreachable, TurnClient, ModelTurns   # noqa: E402
from run_events import RunEvents                            # noqa: E402
from skill_store import parse_skill                         # noqa: E402
from storage_files import FileBackend                       # noqa: E402
from test_run_events import GRAPH, SKILL                    # noqa: E402

UNREACHABLE = ModelServerUnreachable.default_text

WORDS = ("mia", "beep")


class Model:
    def chat(self, messages, schema=None, model=None, profile=None, options=None, **more):
        return "hello"


def build(**settings):
    work = tempfile.mkdtemp(prefix="keys-")
    base = {"data_dir": work, "root": work, "skills_dir": os.path.join(REPO, "skills"), "library_dir": os.path.join(REPO, "library")}
    return kokoro_setup.build(dict(base, **settings), model=Model())


def import_text():
    return json.dumps({"id": "t.hello", "version": 1, "inputs": {}, "outputs": {}, "code": "def run(args):\n    return {}\n"})


class Refused:
    def chat(self, *args, **kwargs):
        raise ConnectionError("down")


def the_user_of_a_run(runner, **options):
    with tempfile.TemporaryDirectory() as folder:
        log = RunEvents(folder)
        runner.run_events = log
        result = runner.run(parse_skill(SKILL, "echo.md"), GRAPH, {"question": "hi"}, started_by="command", **options)
        return {e["user"] for e in log.events(result.run_id)}


class SettingReplacesDefault(unittest.TestCase):
    def test_shipped_author_and_evidence_are_the_settings(self):
        """Example: shipped_author "Hello", shipped_evidence "from the kit": the control transforms carry them."""
        services = build(shipped_author="Hello", shipped_evidence="from the kit")
        services.toolbox.seed_controls()
        meta = services.toolbox.library.get_meta("control.branch")
        self.assertEqual((meta["changed_by"], meta["evidence"]), ("Hello", "from the kit"))

    def test_reason_imported_is_the_setting(self):
        """Example: reason_imported "unchecked": an imported transform is stored with that reason."""
        services = build(reason_imported="unchecked")
        tid = services.toolbox.import_transform(import_text(), "author")
        self.assertEqual(services.toolbox.library.get_meta(tid)["reason"], "unchecked")

    def test_store_name_is_the_marker_file_of_the_files_store(self):
        """Example: store_name "kit.json": the marker file has that name; the backend itself keeps its old name without it."""
        folder = tempfile.mkdtemp(prefix="keys-")
        FileBackend(folder, marker="kit.json").append("t", "a", {"version": 1})
        self.assertIn("kit.json", os.listdir(folder))
        self.assertNotIn("mia-store.json", os.listdir(folder))
        services = build(store_name="kit.json")
        services.graphs.save_graph({"id": "ctx.x", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "d", "categories": [],
                                    "relations": [], "nodes": [], "edges": []})
        self.assertIn("kit.json", os.listdir(os.path.join(services.settings["data_dir"], "db")))

    def test_unreachable_text_is_the_message_of_an_unreachable_server(self):
        """Example: a client that refuses, with unreachable_text "no model": ModelServerUnreachable says "no model"."""
        client = TurnClient(Refused(), ModelTurns(), "chat", unreachable_text="no model")
        with self.assertRaises(ModelServerUnreachable) as caught:
            client.chat()
        self.assertEqual(str(caught.exception), "no model")

    def test_default_user_is_the_user_of_a_run_and_the_author_of_live_store(self):
        """Example: default_user "Hello": a run with no user is attributed to Hello; live_store(settings=...) writes graphs as Hello."""
        services = build(default_user="Hello")
        services.core.runner.functions["say"] = lambda text: text
        self.assertEqual(the_user_of_a_run(services.core.runner), {"Hello"})
        store = graph_model.live_store(FileBackend(tempfile.mkdtemp(prefix="keys-")), settings={"default_user": "Hello"})
        self.assertEqual(store.author, "Hello")


class NoSetting(unittest.TestCase):
    def test_the_classes_keep_todays_values(self):
        """Example: a Toolbox, FileBackend, TurnClient, Runner and live_store made directly keep MIA's names (MIA's stored data depends on them)."""
        folder = tempfile.mkdtemp(prefix="keys-")
        FileBackend(folder).append("t", "a", {"version": 1})
        self.assertIn("mia-store.json", os.listdir(folder))
        self.assertEqual(str(ModelServerUnreachable()), UNREACHABLE)
        with self.assertRaises(ModelServerUnreachable) as caught:
            TurnClient(Refused(), ModelTurns(), "chat").chat()
        self.assertEqual(str(caught.exception), UNREACHABLE)
        self.assertEqual(the_user_of_a_run(Runner(functions={"say": lambda text: text})), {"mia"})
        self.assertEqual(graph_model.live_store(FileBackend(folder)).author, "mia")
        import toolbox
        self.assertEqual((toolbox.SHIPPED_AUTHOR, toolbox.SHIPPED_EVIDENCE, toolbox.REASON_IMPORTED),
                         ("MIA", "shipped with MIA", "It came from outside MIA and was not reviewed."))

    def test_the_set_up_of_the_core_names_nothing_of_mia(self):
        """Example: kokoro_setup.build with no setting: neutral author, evidence, reason, user, text and marker."""
        services = build()
        services.toolbox.seed_controls()
        meta = services.toolbox.library.get_meta("control.branch")
        tid = services.toolbox.import_transform(import_text(), "author")
        seen = [meta["changed_by"], meta["evidence"], services.toolbox.library.get_meta(tid)["reason"], services.core.runner.default_user,
                *os.listdir(os.path.join(services.settings["data_dir"], "db"))]
        self.assertEqual([s for s in seen if any(w in str(s).lower() for w in WORDS)], [])

    def test_mia_supplies_her_own_values(self):
        """Example: MIA's settings hold the old author, evidence, reason, user and text, and web_app.py hands them to make_services, so her stored records and messages stay."""
        import constants
        import toolbox
        self.assertEqual((constants.MIA_CORE_SETTINGS["shipped_author"], constants.MIA_CORE_SETTINGS["shipped_evidence"], constants.MIA_CORE_SETTINGS["reason_imported"]),
                         (toolbox.SHIPPED_AUTHOR, toolbox.SHIPPED_EVIDENCE, toolbox.REASON_IMPORTED))
        self.assertEqual((constants.MIA_CORE_SETTINGS["default_user"], constants.MIA_CORE_SETTINGS["unreachable_text"]), ("mia", UNREACHABLE))
        with open(os.path.join(REPO, "web_app.py"), encoding="utf-8") as handle:
            self.assertIn("**CONST.MIA_CORE_SETTINGS", handle.read())

    def test_the_core_does_not_name_converse_and_mia_binds_it(self):
        """Example: `converse` is no name of APP_BUILT; web_app.py hands the function to the run itself and to the check of the pipelines."""
        import common_operations
        self.assertNotIn("converse", common_operations.APP_BUILT)
        import mia_registrations
        self.assertIn("converse", common_operations.FUNCTIONS)       # MIA's own entry (as behaviour's): the shipped node code.converse finds it
        self.assertNotIn("converse", mia_registrations.registry().functions())      # but the Core's runner has none: a chat run without the app's binding is refused as before
        with open(os.path.join(REPO, "web_app.py"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn('core.check(functions={"converse": None})', text)
        self.assertIn('functions={"converse": lambda text: converse(', text)

    def test_a_graph_run_finds_the_converse_that_the_app_binds_per_run(self):
        """Example: skill_converter binds `functions={"converse": f}` for a converted run (replay of a recorded chat run does it); the name is not in APP_BUILT any more,
        but MIA declared it app-built, so the bind is accepted and `call` finds f; unbound it is a clear FunctionUnbound, not a KeyError."""
        import common_operations
        import mia_registrations                                # noqa: F401 (declares converse as app-built)
        common_operations.bind("converse", lambda **a: {"answer": "x"})
        self.assertEqual(common_operations.call("converse", {}), {"answer": "x"})
        common_operations._state().bound.clear()
        with self.assertRaises(common_operations.FunctionUnbound):
            common_operations.call("converse", {})
        with self.assertRaises(ValueError):
            common_operations.bind("not_declared_anywhere", lambda **a: None)

    def test_the_sandbox_image_is_neutral_and_mia_names_hers(self):
        """Example: sandbox.DEFAULT_IMAGE names no one; create_router({}) uses it; MIA's settings carry `localhost/mia-sandbox:1`, which web_app.py and the tools hand to the router."""
        import constants
        import sandbox
        self.assertNotIn("mia", sandbox.DEFAULT_IMAGE.lower())
        self.assertEqual(sandbox.create_router({}).backends["podman"].image, sandbox.DEFAULT_IMAGE)
        self.assertEqual(sandbox.create_router({"sandbox_image": "x/y:2"}).backends["podman"].image, "x/y:2")
        self.assertEqual(constants.MIA_CORE_SETTINGS["sandbox_image"], "localhost/mia-sandbox:1")
        for name in ("web_app.py", os.path.join("tools", "eval.py"), os.path.join("tools", "try_pipeline.py"), os.path.join("tools", "try_sandbox.py")):
            with open(os.path.join(REPO, name), encoding="utf-8") as handle:
                self.assertIn("MIA_CORE_SETTINGS", handle.read(), name)


if __name__ == "__main__":
    unittest.main()
