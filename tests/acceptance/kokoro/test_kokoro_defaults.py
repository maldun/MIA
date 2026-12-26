"""TC-KOK-008: MIA's defaults are replaceable and a second agent sees none of them (G-V4.KOKORO, A-359, A-360; REQ-KOK-037, REQ-KOK-038).
The list below is the list of finding 6: MIA's names, authors and fallback texts that live in the core, found by a scan of the string literals (not the docstrings)
of the core for the whole words in MIA_WORDS. It is held here, exactly; a word of the list in a string of the core that is neither gone nor on the short
REPLACEABLE list (each entry names the setting that replaces it) fails the scan, so a new default that names MIA cannot slip in.
Red until FOLDER T-15 has moved the names behind settings and made the rest neutral. Protected after the Plan gate.
Run with: python tests/acceptance/kokoro/test_kokoro_defaults.py"""
import ast
import collections
import contextlib
import io
import json
import logging
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402

MIA_WORDS = ("mia", "beep", "converse", "Mal'Dun")    # whole words, any case
WORD = re.compile(r"(?<![A-Za-z0-9_])(%s)(?![A-Za-z0-9_])" % "|".join(re.escape(w) for w in MIA_WORDS), re.IGNORECASE)

# Where each word sits today (file, the literal's start): the list of finding 6. The scan reports the literals it finds; this is what the finding names.
# The files are those of the core, whether they stand at the root or in mia_kokoro (the file name alone is compared).
KNOWN = {
    ("constants.py", "MIA"): "SHIPPED_AUTHOR, the author of the shipped transforms",
    ("constants.py", "shipped with MIA"): "SHIPPED_EVIDENCE",
    ("constants.py", "It came from outside MIA and was not reviewed."): "REASON_IMPORTED",
    ("pipeline.py", "mia"): "default of the run's `user`",
    ("graph_model.py", "mia"): "default author of live_store",
    ("pipeline_model.py", "Can't reach my brain right now beep"): "UNREACHABLE, the fallback text of an unreachable model server",
    ("common_operations.py", "converse"): "a name of APP_BUILT, MIA's chat function",
    ("toolbox.py", " ships with MIA and has no code text to export."): "message of export_transform",
    ("context_builder.py", "no graph store: this MIA keeps no context graphs"): "message of read_context",
    ("storage_files_constants.py", "mia-store.json"): "file name of the files store",
    ("sandbox.py", "\x01MIA\x01"): "marker of the sandbox output",
    ("sandbox.py", "localhost/mia-sandbox:1"): "name of the sandbox image",
    ("sandbox.py", "sandbox_backend is none (MIA runs in a container)"): "message",
    ("sandbox.py", "mia-sbx-"): "prefix of a sandbox folder",
    ("sandbox.py", "mia-sandbox-"): "prefix of a sandbox folder",
    ("sandbox.py", "mia-sandbox-out-"): "prefix of a sandbox folder",
    ("sandbox.py", "mia-seccomp-"): "prefix of a sandbox file",
    ("web_tools.py", "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0 MIA-research"): "user agent of the web tools",
}

# The defaults that may stay while every agent can replace them (REQ-KOK-037): (file, literal) -> the setting that replaces it.
# Two literals may share one key. T-15 builds each of these keys; test_each_default_is_replaced_by_a_setting runs the step that uses it. Nothing else may keep a listed word.
REPLACEABLE = {
    ("constants.py", "MIA"): "shipped_author",
    ("constants.py", "shipped with MIA"): "shipped_evidence",
    ("constants.py", "It came from outside MIA and was not reviewed."): "reason_imported",
    ("pipeline_model.py", "Can't reach my brain right now beep"): "unreachable_text",
    ("pipeline.py", "mia"): "default_user",
    ("graph_model.py", "mia"): "default_user",              # live_store's default author: one setting, the name of the agent's user, for both defaults
    ("storage_files_constants.py", "mia-store.json"): "store_name",     # the format marker of the files store: its name is a setting, the old name stays the default
}


def _probe_shipped(test, services, value, field):
    services.toolbox.seed_controls()
    return services.toolbox.library.get_meta("control.branch").get(field)


def _probe_author(test, services, value):
    return _probe_shipped(test, services, value, "changed_by")


def _probe_evidence(test, services, value):
    return _probe_shipped(test, services, value, "evidence")


def _probe_reason(test, services, value):
    text = json.dumps({"id": "t.hello", "version": 1, "inputs": {}, "outputs": {}, "code": "def run(args):\n    return {}\n"})
    tid = services.toolbox.import_transform(text, "hello-author")
    return services.toolbox.library.get_meta(tid).get("reason")


# setting key -> the step that uses the default once and returns the value it used; None: the step is not decided yet (the check then names that)
def _probe_store_name(test, services, value):
    """the files store writes its format marker under the name set; the value is returned when a file of that name stands in the store's folder"""
    services.graphs.save_graph({"id": "ctx.probe", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "a write opens the store",
                                "categories": [], "relations": [], "nodes": [], "edges": []})
    folder = os.path.join(services.settings["data_dir"], "db")
    return value if value in os.listdir(folder) else sorted(os.listdir(folder))


def _probe_default_user(test, services, value):
    """a skill runs with no `user`; the user of the events of that run is returned (the runner's run log takes the events of IF-401)"""
    class Events:
        def __init__(self):
            self.users = set()

        def emit(self, run_id, type_, payload, user, **where):
            self.users.add(user)
    events = Events()
    services.core.runner.run_events = events
    services.core.run("verify_claim", {"claim": "Hello Agent runs stored graphs.", "evidence": ""}, started_by="command")
    return value if events.users == {value} else sorted(events.users)


def _probe_unreachable_text(test, services, value):
    """the model of the set-up (`open_model`) cannot reach its server (a port nobody listens on): the message of the ModelServerUnreachable is returned"""
    model = kc.module("kokoro_setup").open_model(dict(services.settings, ollama_host="http://127.0.0.1:1"), services.profiles)
    pipeline_model = kc.module("pipeline_model")
    try:
        model.chat([{"role": "user", "content": "hello"}])
    except pipeline_model.ModelServerUnreachable as err:
        return str(err)
    return "no ModelServerUnreachable was raised"


PROBES = {"shipped_author": _probe_author, "shipped_evidence": _probe_evidence, "reason_imported": _probe_reason, "unreachable_text": _probe_unreachable_text,
          "default_user": _probe_default_user, "store_name": _probe_store_name}


# ---- the scan --------------------------------------------------------------------------------------------------------------------------------------

def scan_files():
    """[(file name, path)]: the package `mia_kokoro` and, for every module of the core not yet in it, its file at the root"""
    pkg = kc.package_dir()
    found = {os.path.basename(path): path for _n, path in kc.core_files()} if pkg else {}
    for name in kc.SEEDS:
        root_file = os.path.join(kc.REPO, name + ".py")
        if name + ".py" not in found and os.path.exists(root_file):
            found[name + ".py"] = root_file
    return sorted(found.items())


def listed_literals(path):
    """[(line, text)] of the string literals of a file that hold a listed word; docstrings and bare string statements are not literals of the program"""
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    skip = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)}
    return sorted((n.lineno, n.value) for n in ast.walk(tree)
                  if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip and WORD.search(n.value))


def unlisted(files, replaceable):
    """[(file, line, text)]: literals with a listed word that are not a replaceable default"""
    return [(name, line, text) for name, path in files for line, text in listed_literals(path) if (name, text) not in replaceable]


def settings_read_by_the_core(files):
    """the setting keys the core reads: string literals in `settings.get("k")`, `settings["k"]` and `path("k", ...)` of its files"""
    keys = set()
    for _name, path in files:
        with open(path, encoding="utf-8") as handle:
            tree = ast.parse(handle.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                func = node.func
                owner = func.value.id if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) else getattr(func, "id", "")
                if owner == "settings" or owner == "path":
                    keys.add(node.args[0].value)
            elif isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "settings" \
                    and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                keys.add(node.slice.value)
    return keys


def count(text):
    return [m.group(0) for m in WORD.finditer(text)]


class Defaults(unittest.TestCase):
    maxDiff = None

    @mark.req("REQ-KOK-037", "REQ-KOK-038")
    def test_no_string_of_the_core_names_mia_unless_a_setting_replaces_it(self):
        """TC-KOK-008 scan (REQ-KOK-037, REQ-KOK-038): a string literal of the core holds none of MIA's words, except a default on the REPLACEABLE list.
        Example: `"converse"` in APP_BUILT is a violation; `live_store(author="mia")` is allowed only while the setting `default_user` replaces it."""
        # Given: the files of the core and the list of MIA's words
        files = scan_files()
        self.assertGreater(len(files), 20, "the scan found too few files: %s" % [n for n, _p in files])
        # When: the scan reads every string literal
        found = unlisted(files, REPLACEABLE)
        # Then: nothing is left that is not a replaceable default (each line names the file, the line and the text)
        self.assertEqual(found, [], "MIA's words in the core's strings, not replaceable by a setting")

    @mark.req("REQ-KOK-037", "REQ-KOK-038")
    def test_the_list_of_finding_6_is_exact(self):
        """TC-KOK-008 list (finding 6): every string of the core with a listed word is one of the KNOWN entries, so a new word is a failed check and not a silent default.
        Example: a new `"MIA logged in"` message in `core.py` is not in KNOWN and fails here (and in the scan). Each entry stands once, so a second
        default `"MIA"` in `constants.py` fails too (A-395)."""
        # Given: the strings of the core with a listed word
        # When: they are compared with the list
        found = collections.Counter((name, text) for name, path in scan_files() for _line, text in listed_literals(path))
        # Then: none is outside the list, and none stands twice
        self.assertEqual(sorted(set(found) - set(KNOWN)), [])
        self.assertEqual(sorted(key for key, times in found.items() if times > 1), [])

    @mark.req("REQ-KOK-037")
    def test_the_replaceable_list_is_short_and_every_entry_is_a_known_word_of_the_core(self):
        """TC-KOK-008 list (REQ-KOK-037): every REPLACEABLE entry is one of the defaults of finding 6 (KNOWN) and has a probe; no entry may be added without one.
        Example: a replaceable "mia-sandbox-" would have to name its setting and a step in PROBES, else this check fails; two literals may share one key."""
        # Given: the two lists
        # When: they are compared
        # Then: REPLACEABLE is inside KNOWN, and has a probe slot per key
        self.assertLessEqual(set(REPLACEABLE), set(KNOWN))
        self.assertEqual(sorted(set(REPLACEABLE.values())), sorted(PROBES))

    @mark.req("REQ-KOK-037", "REQ-KOK-038")
    def test_the_scan_sees_a_planted_word_in_every_kind_of_string(self):
        """TC-KOK-008 edge: the scan fails on a planted word of each kind, so a clean result means something.
        Example: a default argument, a constant, an f-string part and a message are found; a docstring, a comment, `mia_kokoro` and `Miami` are not."""
        # Given: one file with the plants and the non-plants
        folder = tempfile.mkdtemp(prefix="kok-008-")
        path = os.path.join(folder, "plant.py")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write('"""the module text names MIA"""\n'
                         'def f(user="mia"):\n    """a MIA docstring"""\n    return user\n'            # plant 1
                         'AUTHOR = "Mal\'Dun"\n'                                                          # plant 2
                         'def g(x):\n    return f"say {x} beep"\n'                                       # plant 3
                         'def h():\n    raise ValueError("this MIA keeps nothing")\n'                    # plant 4
                         'def k():\n    return converse_not\n'                                           # a name, not a string
                         '# a comment about MIA\nOK = ("mia_kokoro", "Miami", "dilemmas", "chat")\n')     # not words
        # When: the scan reads it
        found = [text for _line, text in listed_literals(path)]
        # Then: exactly the four plants are found
        self.assertEqual(len(found), 4, found)
        self.assertEqual(count("MIA.mia-store, a MIA's, Miami, mia_kokoro, beeper"), ["MIA", "mia", "MIA"])
        # and a listed default on the allow-list passes, the other plants do not
        self.assertEqual([t for _n, _l, t in unlisted([("plant.py", path)], {("plant.py", "mia")})], [t for t in found if t != "mia"])

    @mark.req("REQ-KOK-038")
    def test_the_hello_agent_leaves_none_of_mias_words(self):
        """TC-KOK-008 (REQ-KOK-038): the hello agent's six steps on the core alone leave no word of the list in what it produced.
        Example: the shipped transforms are stored with the author "MIA" today; a record, the run log, a file name or a log line with a listed word fails."""
        # Given: the hello agent's services, the log and the console captured, nothing else of MIA loaded
        work = tempfile.mkdtemp(prefix="kok-008-")
        stream, console = io.StringIO(), io.StringIO()
        handler = logging.StreamHandler(stream)
        root = logging.getLogger()
        old_level = root.level
        root.addHandler(handler)
        root.setLevel(logging.DEBUG)
        try:
            with contextlib.redirect_stdout(console), contextlib.redirect_stderr(console):
                # When: it builds the core, runs its six steps and seeds the shipped transforms
                services = kc.build(self, work, tables=kc.hello_tables())
                seen = kc.hello_steps(self, services)
                services.toolbox.seed_controls()
        finally:
            root.removeHandler(handler)
            root.setLevel(old_level)
        # Then: its results, its records (the store, the library, the run log: every file it wrote, names included), the log and the console have none
        found = {"results": count(json.dumps(seen, default=str)), "log": count(stream.getvalue()), "console": count(console.getvalue())}
        for folder, _dirs, names in os.walk(work):
            for name in names:
                path = os.path.join(folder, name)
                with open(path, "rb") as handle:
                    found[os.path.relpath(path, work)] = count(os.path.relpath(path, work) + "\n" + handle.read().decode("latin-1"))
        self.assertEqual({k: v for k, v in found.items() if v}, {}, "occurrences of MIA's words in what the hello agent produced")

    @mark.req("REQ-KOK-037")
    def test_each_default_is_replaced_by_a_setting(self):
        """TC-KOK-008 (REQ-KOK-037): for each replaceable default the agent sets its key, runs the step that uses it once, and the set value is the one used.
        Example: `shipped_author="Hello"`: the shipped transforms are stored with the author "Hello", not "MIA"."""
        # Given: the setting keys the core reads
        read = settings_read_by_the_core(scan_files())
        problems = []
        for (name, text), key in sorted(REPLACEABLE.items(), key=lambda item: (item[1], item[0])):
            # When: the agent replaces the default by a setting and runs the step that uses it
            if key not in read:
                problems.append("%s: the core reads no setting `%s` (default %r in %s)" % (key, key, text, name))
                continue
            probe = PROBES[key]
            if probe is None:
                if any(m.startswith(key + ":") for m in problems):
                    continue
                problems.append("%s: no step of the test uses this setting yet (the step is not decided)" % key)
                continue
            value = "Hello-%s" % key
            used = probe(self, kc.build(self, tempfile.mkdtemp(prefix="kok-008-"), **{key: value}), value)
            # Then: the replaced value is the one used
            if used != value:
                problems.append("%s: set to %r, the step used %r" % (key, value, used))
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
