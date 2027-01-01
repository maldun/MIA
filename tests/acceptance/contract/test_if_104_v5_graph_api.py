"""IF-104 v5, trusted code steps of the graph API (amendments A-260, A-269, G-V4.GRAPHAPI.CODE): the contract suite (protected after the plan gate).

Every case runs three times, as the v3 suite's: against the v5 mock (`tests/helpers/mocks/if_104_v5_graph_api.py`, stage 1), and against the real
provider over HTTP on the file store and on a throw-away PostgreSQL database (stage 2; the database variant skips with the reason where podman, the
postgres:16 image or psycopg 3 is missing, TR-CODE-005). The real provider is VIEW's `graph_api_v2.create_app` with the v5 routes that CODE adds;
until they exist the real variants fail with the route that is missing (red).
The cases are golden 21, 22 and 23 (TC-IF-104-039, 040, 041: the trust route, the mark, the reason as stored). The v2 and v3 suites stay as they are.
The golden store (TR-CODE-005): v3's `sample.code` (the hostile step, a code step; `step.check`, a transform that is not a code step; `var.in`, a data
step) and `imp.one` (one transform whose tool `tool.imp` is untrusted with the reason "imported, not reviewed"). Accounts: `anna` is made first and is the
owner, `ben` is a second account. The real side runs the product's toolbox with the entries of TOOLBOX_V5.
Run with: python tests/acceptance/contract/test_if_104_v5_graph_api.py
"""
import copy
import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(TESTS)
HELPERS = os.path.join(TESTS, "helpers")
sys.path[:0] = [REPO, HELPERS]
sys.path.append(os.path.join(HELPERS, "mocks"))

from markers import mark                      # noqa: E402
from errors import ApiError                   # noqa: E402
import core_stores                            # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


MOCK = _load("if_104_v5_graph_api", os.path.join(HELPERS, "mocks", "if_104_v5_graph_api.py"))
V3 = _load("test_if_104_v3_graph_api", os.path.join(HERE, "test_if_104_v3_graph_api.py"))
HOSTILE, ORIGIN = V3.HOSTILE, V3.ORIGIN
SAMPLE_CODE = V3.SAMPLE_CODE if hasattr(V3, "SAMPLE_CODE") else V3.V2.SAMPLE_CODE
TOOLBOX = MOCK.TOOLBOX_V5
IMP_ONE = {"id": "imp.one", "context_graph_id": "ctx", "testbench_id": "tb", "description": "one step with an untrusted tool that has a reason",
           "nodes": [{"id": "var.in", "data": {"type": "data", "value": "x"}}, {"id": "step.imp", "data": {"type": "transform", "toolbox_id": "tool.imp"}}],
           "edges": [{"id": "e1", "from": "var.in", "to": "step.imp", "data": {}}]}

# a code step that names the code tool, which the golden store's toolbox does not hold (golden 24, A-422)
CODE_ONE = {"id": "code.one", "context_graph_id": "ctx", "testbench_id": "tb", "description": "one code step of the code tool",
            "nodes": [{"id": "var.code", "data": {"type": "data", "value": "result = 1"}}, {"id": "step.code", "data": {"type": "transform", "toolbox_id": "code.python"}}],
            "edges": [{"id": "e1", "from": "var.code", "to": "step.code", "data": {"role": "code"}}]}


def error_of(call, what):
    return V3.error_of(call, what)


class RealV5(V3.RealV3):
    """RealV3 with the routes 16 and 17 and the toolbox of TOOLBOX_V5 (the untrusted entry `tool.imp` keeps its reason)"""

    def _seed_toolbox(self):
        from mia_agent import Storage
        from workflow_library import WorkflowLibrary
        library = WorkflowLibrary(Storage(self.raw))
        for tid, (trust, lifecycle) in TOOLBOX.items():
            library.save("transforms", tid, {"id": tid, "version": 1, "inputs": {}, "outputs": {}, "code": "def run(args):\n    return args\n"}, "contract")
            fields = {"trust": trust, "lifecycle": lifecycle}
            if tid in MOCK.REASONS_V5:
                fields["reason"] = MOCK.REASONS_V5[tid]
            library.set_meta(tid, "contract", **fields)

    def trust_step(self, s, graph_id, step, origin=ORIGIN):
        return self._call(s, "POST", "/api/v2/graphs/%s/trust-step" % graph_id, {"step": step}, origin=origin)

    def untrust_step(self, s, graph_id, step):
        return self._call(s, "POST", "/api/v2/graphs/%s/untrust-step" % graph_id, {"step": step})

    def trust_tool(self, s, tool, origin=ORIGIN):
        return self._call(s, "POST", "/api/v2/toolbox/%s/trust" % tool, {}, origin=origin)

    def untrust_tool(self, s, tool, origin=ORIGIN):
        return self._call(s, "POST", "/api/v2/toolbox/%s/untrust" % tool, {}, origin=origin)


def each_store(test):
    test.v5_case = True
    return test


def three_ways(cls):
    """replaces every marked case by its three variants: the v5 mock, the real provider on files, the real provider on PostgreSQL"""
    for name, test in list(vars(cls).items()):
        if not getattr(test, "v5_case", False):
            continue
        delattr(cls, name)
        for kind in ("mock", "files", "postgres"):
            def run(self, test=test, kind=kind):
                api = MOCK.GraphApiV5Mock(store="files") if kind == "mock" else RealV5(self, kind)
                test(self, api)
            run.__name__, run.__doc__ = "%s_%s" % (name, kind), test.__doc__
            run.req_ids = getattr(test, "req_ids", ())
            setattr(cls, run.__name__, run)
    return cls


def golden_store(api):
    api.seed(SAMPLE_CODE, "anna")
    api.seed(IMP_ONE, "anna")


def body(graph):
    return {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}


def tearDownModule():
    core_stores.stop_database()


@three_ways
class GraphApiV5Contract(unittest.TestCase):
    @mark.req("IF-104", "REQ-CODE-001", "REQ-CODE-002", "REQ-CODE-004", "REQ-CODE-017")
    @each_store
    def test_the_owner_trusts_and_takes_trust_back(self, api):
        """TC-IF-104-039 golden 21: only the owner trusts a code step; the record shows in `steps`; trust can be taken back once; a plain step and an unknown step are refused.
        Example: anna trusts the hostile step: trusted, fingerprint, by anna; ben is refused `not_owner`; taking back twice gives `not_trusted`."""
        # Given the golden store, anna (the owner) and ben (a second account)
        golden_store(api)
        anna, ben = api.login("anna", "pw-anna"), api.login("ben", "pw-ben")
        versions_before = len(api.versions(anna, "sample.code"))
        # When ben tries to trust the hostile code step
        refused = error_of(lambda: api.trust_step(ben, "sample.code", HOSTILE), "ben trusts a code step")
        # Then he is refused as not the owner and the step still has no step trust
        self.assertEqual((refused.status, refused.code), (403, "not_owner"))
        self.assertIsNone(api.read_graph(anna, "sample.code")["steps"][HOSTILE]["step_trust"])
        # When anna trusts it
        trusted = api.trust_step(anna, "sample.code", HOSTILE)
        # Then the answer names graph, step, the fingerprint, the account and a time
        self.assertEqual((trusted["graph"], trusted["step"], trusted["trusted"], trusted["by"]), ("sample.code", HOSTILE, True, "anna"))
        self.assertTrue(trusted["fingerprint"])
        self.assertTrue(trusted["time"])
        # And route 4 shows the same three values, not changed, and the graph got no new version
        shown = api.read_graph(anna, "sample.code")["steps"][HOSTILE]
        self.assertEqual(shown["step_trust"], {"fingerprint": trusted["fingerprint"], "by": "anna", "time": trusted["time"]})
        self.assertFalse(shown["changed_since_trusted"])
        self.assertEqual(len(api.versions(anna, "sample.code")), versions_before)
        # And a request from a foreign Origin is refused and writes nothing (the real provider's guard; the mock has no Origin)
        if isinstance(api, RealV5):
            guarded = error_of(lambda: api.trust_step(anna, "sample.code", "step.check", origin="http://evil.example"), "a foreign Origin")
            self.assertEqual((guarded.status, guarded.code), (403, "bad_origin"))
        # When anna takes the trust back
        back = api.untrust_step(anna, "sample.code", HOSTILE)
        # Then the answer says so and route 4 shows no step trust
        self.assertEqual((back["trusted"], back["by"]), (False, "anna"))
        self.assertIsNone(api.read_graph(anna, "sample.code")["steps"][HOSTILE]["step_trust"])
        # And a second take-back, a data step, a transform that is not a code step and an unknown step are refused
        again = error_of(lambda: api.untrust_step(anna, "sample.code", HOSTILE), "taking trust back twice")
        self.assertEqual((again.status, again.code), (409, "not_trusted"))
        for step in ("var.in", "step.check"):
            plain = error_of(lambda: api.trust_step(anna, "sample.code", step), "trusting %s" % step)
            self.assertEqual((plain.status, plain.code), (422, "not_code_step"))
        unknown = error_of(lambda: api.trust_step(anna, "sample.code", "no.such.step"), "an unknown step")
        self.assertEqual((unknown.status, unknown.code), (404, "not_found"))

    @mark.req("IF-104", "REQ-CODE-003", "REQ-CODE-014")
    @each_store
    def test_the_mark_follows_the_content(self, api):
        """TC-IF-104-040 golden 22: a trusted code step whose code text changed shows `changed_since_trusted`; a new place or description does not; trusting again clears it; a plain transform is never marked.
        Example: after anna trusted the hostile step, saving another code text gives true; moving the step gives false; trusting again gives false."""
        # Given the golden store and the hostile code step trusted by anna
        golden_store(api)
        anna = api.login("anna", "pw-anna")
        first = api.trust_step(anna, "sample.code", HOSTILE)
        graph = copy.deepcopy(api.read_graph(anna, "sample.code")["graph"])
        # When only the description of the graph changes (the step is as it was)
        graph["description"] = "the same steps, a new description"
        api.save(anna, "sample.code", body(graph))
        # Then the step is not marked
        self.assertFalse(api.read_graph(anna, "sample.code")["steps"][HOSTILE]["changed_since_trusted"])
        # When the code text of the step's data step changes
        graph["nodes"] = [dict(n, data=dict(n["data"], value="print('changed')")) if n["id"] == "var.code" else n for n in graph["nodes"]]
        api.save(anna, "sample.code", body(graph))
        # Then the step is marked and its step trust still holds the old fingerprint
        marked = api.read_graph(anna, "sample.code")["steps"][HOSTILE]
        self.assertTrue(marked["changed_since_trusted"])
        self.assertEqual(marked["step_trust"]["fingerprint"], first["fingerprint"])
        # When anna trusts it again
        second = api.trust_step(anna, "sample.code", HOSTILE)
        # Then the fingerprint is another one and the mark is gone
        self.assertNotEqual(second["fingerprint"], first["fingerprint"])
        again = api.read_graph(anna, "sample.code")["steps"][HOSTILE]
        self.assertFalse(again["changed_since_trusted"])
        self.assertEqual(again["step_trust"]["fingerprint"], second["fingerprint"])
        # And a transform that is not a code step is never marked and carries no step trust
        check = api.read_graph(anna, "sample.code")["steps"]["step.check"]
        self.assertFalse(check["changed_since_trusted"])
        self.assertNotIn("step_trust", check)

    @mark.req("IF-104", "REQ-CODE-020")
    @each_store
    def test_the_reason_is_the_one_stored(self, api):
        """TC-IF-104-041 golden 23: a trusted entry is answered with its empty reason, an untrusted one with its stored reason, an unknown entry with "it is not in the toolbox"; the made-up text is never answered.
        Example: step.check (trusted) gives "", step.imp (untrusted, reason "imported, not reviewed") gives that text, the hostile step gives "it is not in the toolbox"."""
        # Given the golden store and a second account
        golden_store(api)
        ben = api.login("ben", "pw-ben")
        # When the steps of sample.code and imp.one are read
        code_steps = api.read_graph(ben, "sample.code")["steps"]
        imp_steps = api.read_graph(ben, "imp.one")["steps"]
        # Then the trusted entry has an empty reason, the untrusted one its stored reason, the unknown entry the sentence
        self.assertEqual(code_steps["step.check"]["reason"], "")
        self.assertEqual(imp_steps["step.imp"]["reason"], "imported, not reviewed")
        self.assertEqual(code_steps[HOSTILE]["reason"], "it is not in the toolbox")
        # And the text "it is in the toolbox" is answered for no step
        for steps in (code_steps, imp_steps):
            for info in steps.values():
                self.assertNotEqual(info.get("reason"), "it is in the toolbox")

    @mark.req("IF-104", "REQ-CODE-021")
    @each_store
    def test_the_owner_trusts_the_code_tool_and_no_other(self, api):
        """TC-IF-104-042 golden 24 (A-422): only the owner trusts the code tool, and the route takes no other entry; a step gets no step trust from it; the trust is taken back once.
        Example: anna trusts code.python: step.code shows trust "trusted" and step_trust None; anna trusting tool.imp is refused `not_code_tool`; ben is refused `not_owner`."""
        # Given the golden store and a graph whose code step names the code tool
        golden_store(api)
        api.seed(CODE_ONE, "anna")
        anna, ben = api.login("anna", "pw-anna"), api.login("ben", "pw-ben")

        def shown():
            return api.read_graph(anna, "code.one")["steps"]["step.code"]

        def listed(tool):
            return [entry["trust"] for entry in api.toolbox(anna) if entry["id"] == tool]
        # When ben tries to trust the code tool, and anna another entry
        refused = error_of(lambda: api.trust_tool(ben, "code.python"), "ben trusts the code tool")
        other = error_of(lambda: api.trust_tool(anna, "tool.imp"), "trusting another entry")
        # Then both are refused and nothing is trusted
        self.assertEqual((refused.status, refused.code), (403, "not_owner"))
        self.assertEqual((other.status, other.code), (422, "not_code_tool"))
        self.assertEqual((shown()["trust"], listed("tool.imp")), ("untrusted", ["untrusted"]))
        # And a foreign Origin is refused (the real provider's guard; the mock has no Origin)
        if isinstance(api, RealV5):
            guarded = error_of(lambda: api.trust_tool(anna, "code.python", origin="http://evil.example"), "a foreign Origin")
            self.assertEqual((guarded.status, guarded.code), (403, "bad_origin"))
            self.assertEqual(shown()["trust"], "untrusted")
        # When anna trusts the code tool, twice
        for _ in range(2):
            self.assertEqual(api.trust_tool(anna, "code.python"), {"id": "code.python", "trust": "trusted", "by": "anna"})
        # Then the step's tool and the toolbox say trusted, and the step itself is still not trusted
        self.assertEqual((shown()["trust"], shown()["step_trust"], listed("code.python")), ("trusted", None, ["trusted"]))
        # When ben, then anna take the trust back
        kept = error_of(lambda: api.untrust_tool(ben, "code.python"), "ben takes the trust back")
        self.assertEqual((kept.status, kept.code, shown()["trust"]), (403, "not_owner", "trusted"))
        self.assertEqual(api.untrust_tool(anna, "code.python"), {"id": "code.python", "trust": "untrusted", "by": "anna"})
        # Then it is untrusted, and a second take-back is refused
        self.assertEqual((shown()["trust"], listed("code.python")), ("untrusted", ["untrusted"]))
        again = error_of(lambda: api.untrust_tool(anna, "code.python"), "taking trust back twice")
        self.assertEqual((again.status, again.code), (409, "not_trusted"))


if __name__ == "__main__":
    unittest.main()
