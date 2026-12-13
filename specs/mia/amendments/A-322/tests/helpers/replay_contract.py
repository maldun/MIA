"""Shared parts of G-V4.REPLAY's contract checks (protected; TR-REPLAY-004, 005, 009): the real backend's routes on a given store, the golden
store of TR-REPLAY-004, the Node runner of the page's playback and difference modules, and the comparisons the checks make.

The real side is the product's `graph_api_v2` (apply_change, derive, content) and its routes 4, 5 and 7 over the Flask test client; the
JavaScript side is `replay_contract_runner.mjs`, which loads graph_app/playback.js and graph_app/comparison.js (the files the page loads).
The IF-104 v3 suite (protected, unchanged) provides `RealV3` and `golden_store`; it is loaded from its file, not copied.
"""
import copy
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
# the repository first, so the storage modules are the real ones; the mocks folder last (for `errors`), as the IF-104 v3 suite does
for _p in (HERE, REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
if os.path.join(HERE, "mocks") not in sys.path:
    sys.path.append(os.path.join(HERE, "mocks"))

RUNNER = os.path.join(HERE, "replay_contract_runner.mjs")
NODE = os.environ.get("MIA_NODE", "node")


def v3_suite():
    """the IF-104 v3 contract suite as a module (RealV3, golden_store, small, body), loaded once from its protected file"""
    if "replay_if_104_v3_suite" not in sys.modules:
        path = os.path.join(TESTS, "acceptance", "contract", "test_if_104_v3_graph_api.py")
        spec = importlib.util.spec_from_file_location("replay_if_104_v3_suite", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules["replay_if_104_v3_suite"] = module
        spec.loader.exec_module(module)
    return sys.modules["replay_if_104_v3_suite"]


def real_routes(test, kind="files", backend=None):
    """the real v3 backend on a new store of `kind` (or on `backend`, a store that exists already), anna the owner; (api, anna's session)"""
    suite = v3_suite()
    if backend is None:
        api = suite.RealV3(test, kind)
    else:
        api = suite.RealV3.__new__(suite.RealV3)
        api.test, api.raw = test, backend
        import accounts
        import core_stores
        import graph_api_v2
        from mia_agent import Storage
        api.accounts_store = Storage(core_stores.fresh_backend("files", test))
        for name, password in (("anna", "pw-anna"), ("ben", "pw-ben")):
            accounts.create(api.accounts_store, name, password, "contract")
        api.app = graph_api_v2.create_app(backend, api.accounts_store, "files", allowed_origins=(suite.ORIGIN,))
        api._clients = {}
    return api, api.login("anna", "pw-anna")


class SequenceRoutes:
    """routes 4, 9 and 10 of one graph for replay_sequences.keep"""

    def __init__(self, api, session, graph_id):
        self.api, self.s, self.gid = api, session, graph_id

    def read(self, version=None):
        return self.api.read_graph(self.s, self.gid, version)

    def save(self, sent):
        return self.api.save(self.s, self.gid, sent["graph"], expected_version=sent.get("expected_version"), changes=sent.get("changes"))

    def restore(self, version, reason):
        return self.api.restore(self.s, self.gid, version, reason)


def golden(test):
    """the golden store of TR-REPLAY-004 on the real backend: the IF-104 v3 fixture store, then on cp2.multi as the owner (anna) golden 4
    (version 5, derived), golden 6 (version 6, restore of 1), golden 15 (version 7, derived with change_header) and an editor list with one
    change_header of the description from the stored text (version 8, editor); (api, session)"""
    suite = v3_suite()
    api, anna = real_routes(test, "files")
    suite.golden_store(api)
    api.save(anna, "cp2.multi", suite.body(suite.small("cp2.multi", "t5")), expected_version=4)                     # golden 4
    api.restore(anna, "cp2.multi", 1)                                                                                # golden 6
    described = api.read_graph(anna, "cp2.multi")["graph"]
    described["description"] = "steps of the first round"
    api.save(anna, "cp2.multi", suite.body(described), expected_version=6)                                          # golden 15
    renamed = dict(described, description="the record's own description")
    api.save(anna, "cp2.multi", suite.body(renamed), expected_version=7,
             changes=[{"op": "change_header", "target": "description", "before": "steps of the first round", "after": renamed["description"],
                       "reason": "a golden editor entry"}])
    return api, anna


def graphs_of(api, session):
    """every graph of the store with its versions' contents (route 4) and its records (route 7): {id: {"contents": {v: graph}, "records": [...]}}"""
    out = {}
    for item in api.list_graphs(session):
        gid = item["id"]
        versions = [v["version"] for v in api.versions(session, gid)]
        out[gid] = {"contents": {v: api.read_graph(session, gid, v)["graph"] for v in versions}, "records": api.changes(session, gid)}
    return out


def run_js(requests):
    """the answers of the page's modules to `requests` (replay_contract_runner.mjs); fails naming a module that is not written yet"""
    if shutil.which(NODE) is None:
        raise AssertionError("node (DEP-4) is not on the PATH; the JavaScript side of the contract check cannot run (TR-REPLAY-009)")
    done = subprocess.run([NODE, RUNNER], input=json.dumps(requests), capture_output=True, text=True, timeout=600, cwd=REPO)
    if done.returncode != 0:
        raise AssertionError("the page's modules failed under Node: %s" % done.stderr.strip()[-2000:])
    answers = json.loads(done.stdout)
    missing = [a["missing"] for a in answers if isinstance(a, dict) and "missing" in a]
    if missing:
        raise AssertionError(missing[0])
    return answers


def python_apply(graph, entries):
    """the backend's play-back of `entries` on `graph`, one at a time: (states, index of the first refused entry or None)"""
    import graph_api_v2
    states = []
    for i, entry in enumerate(entries):
        try:
            graph = graph_api_v2.apply_change(graph, entry)
        except (ValueError, KeyError, TypeError):
            return states, i
        states.append(graph)
    return states, None


def same_content(a, b):
    import graph_api_v2
    return graph_api_v2.content(a) == graph_api_v2.content(b)


def difference_key(entries):
    """a difference list as the check compares it (TR-REPLAY-009): op, target, before, after and a removed step's connections, as JSON with sorted keys"""
    keep = ("op", "target", "before", "after", "connections")
    return json.dumps([{k: e[k] for k in keep if k in e} for e in entries], sort_keys=True)


def explained(records, steps, boundaries, contents, last):
    """the problems of one playback from version 1 to `last` (REQ-GA-130): a boundary or the end not identical, a mismatch or differing jump, a
    version reached neither by its chained record nor by a named jump; [] when every version is explained"""
    problems = []
    said = {b["version"]: b["identical"] for b in boundaries}
    for record in records:
        v = record["version"]
        if v == 1 or v > last:
            continue
        mine = [s for s in steps if s["version"] == v]
        if record["kind"] in ("restore", "before_the_record"):
            if [(s["kind"], s.get("jump")) for s in mine] != [("jump", record["kind"])]:
                problems.append("version %d: not one named jump of kind %s: %s" % (v, record["kind"], [(s["kind"], s.get("jump")) for s in mine]))
        elif [(s["kind"], s.get("n")) for s in mine] != [("entry", e["n"]) for e in record["entries"]]:
            problems.append("version %d: its entries are not the steps: %s" % (v, [(s["kind"], s.get("n"), s.get("jump")) for s in mine]))
        if said.get(v) is not True:
            problems.append("version %d: the boundary is not said identical (%r)" % (v, said.get(v)))
        if mine and not same_content(mine[-1]["graph"], contents[v]):
            problems.append("version %d: the played graph at its boundary is not identical to the kept version" % v)
    odd = [s for s in steps if s["kind"] == "jump" and s.get("jump") in ("mismatch", "differs")]
    if odd:
        problems.append("jumps after a mismatch: %s" % [(s["version"], s.get("jump")) for s in odd])
    if not steps or not same_content(steps[-1]["graph"], contents[last]):
        problems.append("the end is not identical to version %d" % last)
    return problems


def without_time(records):
    out = copy.deepcopy(records)
    for r in out:
        r.pop("time", None)
    return out
