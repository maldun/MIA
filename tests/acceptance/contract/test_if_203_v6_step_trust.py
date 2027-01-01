"""IF-203 v6, the step trust services (G-V4.GRAPHAPI.CODE, A-262): golden 18 and 19 (TC-IF-203-023, 024, 025) against the mock (stage 1) and the real core
(stage 2, red until CODE's trust task adds the methods to the core's `Toolbox` and `WorkflowLibrary`). Protected after the Plan gate. The v1 to v5 suites stay as they are: v6 adds,
it changes no earlier operation.
Each provider gives the operations of IF-203 v6 (`fingerprint`, `trust_step`, `untrust_step`, `step_trust`, `step_trust_history`, `changed_since_trusted`,
`run_check`; a graph is passed as a value) and a test side: `set_tool_trust(tool_id, trust)`. On the real side that is the core's `Toolbox` on a
`WorkflowLibrary` in a new files store; its `ToolboxError`s are mapped to ServiceError.
The owner is the account `anna`, `ben` is a second account.
Run with: python tests/acceptance/contract/test_if_203_v6_step_trust.py"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers", "mocks"))
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers", "mocks"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers"))

from contract import contract, each_provider                    # noqa: E402
from markers import mark                                        # noqa: E402
from errors import ServiceError                                 # noqa: E402
from if_203_step_trust import StepTrustMock                     # noqa: E402

IF = "IF-203"
OWNER, SECOND = "anna", "ben"
_folders = []


def tearDownModule():
    for folder in _folders:
        shutil.rmtree(folder, True)


class _Events:
    def record(self, event):
        return None


class RealStepTrust:
    """IF-203 v6 on the core's `Toolbox` over a `WorkflowLibrary` in a new files store"""

    def __init__(self):
        from mia_agent import Storage
        from storage_files import FileBackend
        from toolbox import Toolbox, ToolboxError
        from workflow_library import WorkflowLibrary
        folder = tempfile.mkdtemp(prefix="if203-v6-")
        _folders.append(folder)
        self.storage = Storage(FileBackend(folder))
        self._library = WorkflowLibrary(self.storage, is_owner=lambda account: account == OWNER, pins={"MP-light": "gemma4:12b-it-qat"})
        self._toolbox = Toolbox(self._library, lambda account: account == OWNER, _Events())
        self._error = ToolboxError

    def __getattr__(self, name):
        owner = self._toolbox
        if not hasattr(owner, name):
            raise AssertionError("the core's Toolbox has no method %s yet (IF-203 v6, G-V4.GRAPHAPI.CODE)" % name)
        method = getattr(owner, name)

        def call(*args, **kwargs):
            try:
                return method(*args, **kwargs)
            except self._error as err:
                raise ServiceError(err.code, rule=getattr(err, "rule", None), detail=getattr(err, "detail", None)) from err
        return call

    def set_tool_trust(self, tool_id, trust):
        self._library.save("transforms", tool_id, {"id": tool_id, "version": 1, "inputs": {}, "outputs": {}, "code": "def run(args):\n    return args\n"}, "contract")
        self._library.set_meta(tool_id, "contract", trust=trust, lifecycle="draft")


def make(kind):
    return StepTrustMock() if kind == "mock" else RealStepTrust()


def outcome(call):
    """the answer of a call, or ("error", code, rule, detail): a wrong error then fails the comparison instead of stopping the test"""
    try:
        return call()
    except ServiceError as err:
        return ("error", err.code, err.rule, err.detail)


def code_graph(code_text="print(1)", tool="code.python", extra_code_edges=0):
    """g1: a data step `code` holding the code text joined to the code step `c1` by a connection of role `code`; `in` joined to `c1` by a plain connection"""
    nodes = [{"id": "in", "data": {"type": "data", "value": "x"}}, {"id": "code", "data": {"type": "data", "value": code_text}},
             {"id": "c1", "data": {"type": "transform", "toolbox_id": tool}}, {"id": "out", "data": {"type": "data"}}]
    edges = [{"id": "e1", "from": "in", "to": "c1", "data": {"as": "x"}}, {"id": "e2", "from": "code", "to": "c1", "data": {"role": "code"}},
             {"id": "e3", "from": "c1", "to": "out", "data": {"as": "y"}}]
    for n in range(extra_code_edges):
        nodes.append({"id": "code%d" % (n + 2), "data": {"type": "data", "value": "print(%d)" % (n + 2)}})
        edges.append({"id": "e%d" % (n + 4), "from": "code%d" % (n + 2), "to": "c1", "data": {"role": "code"}})
    return {"id": "g1", "context_graph_id": "", "testbench_id": "", "description": "a code step", "nodes": nodes, "edges": edges}


@contract
class StepTrustContract(unittest.TestCase):
    @mark.req("IF-203", "REQ-CODE-001", "REQ-CODE-002", "REQ-CODE-004")
    @each_provider(IF, make)
    def test_the_owner_trusts_and_takes_trust_back_and_the_records_stay(self, lib):
        """TC-IF-203-023 (v6) golden 18: trust writes the owner's record with the fingerprint; current and history show it; taking trust back keeps the earlier record; a second account is refused; a data step is not a code step.
        Example: anna trusts c1: fingerprint = fingerprint(g1, c1), by anna; untrust: current None, history of two records, the second with fingerprint null; ben is `owner_only`."""
        # Given the graph g1 with the code step c1
        graph = code_graph()
        expected = lib.fingerprint(graph, "c1")
        # When the owner trusts c1
        trusted = lib.trust_step(graph, "c1", OWNER)
        # Then the answer and `current` hold the fingerprint of c1, the account and a time
        self.assertEqual((trusted["graph"], trusted["step"], trusted["trusted"], trusted["fingerprint"], trusted["by"]), ("g1", "c1", True, expected, OWNER))
        self.assertTrue(trusted["time"])
        self.assertEqual(lib.step_trust("g1", "c1"), {"fingerprint": expected, "by": OWNER, "time": trusted["time"]})
        # And a second account trusting or taking trust back is refused and the history is unchanged
        before = lib.step_trust_history("g1", "c1")
        self.assertEqual(outcome(lambda: lib.trust_step(graph, "c1", SECOND))[:2], ("error", "owner_only"))
        self.assertEqual(outcome(lambda: lib.untrust_step(graph, "c1", SECOND))[:2], ("error", "owner_only"))
        self.assertEqual(lib.step_trust_history("g1", "c1"), before)
        # When the owner takes the trust back
        back = lib.untrust_step(graph, "c1", OWNER)
        # Then the step has no current trust and the history keeps both records, the second without a fingerprint
        self.assertEqual((back["trusted"], back["by"]), (False, OWNER))
        self.assertIsNone(lib.step_trust("g1", "c1"))
        history = lib.step_trust_history("g1", "c1")
        self.assertEqual([r["fingerprint"] for r in history], [expected, None])
        self.assertEqual(history[0], {"fingerprint": expected, "by": OWNER, "time": trusted["time"]})
        # And taking trust back again, trusting a data step and trusting an unknown step are refused with their reasons
        self.assertEqual(outcome(lambda: lib.untrust_step(graph, "c1", OWNER)), ("error", "not_trusted", None, "c1"))
        self.assertEqual(outcome(lambda: lib.trust_step(graph, "code", OWNER)), ("error", "invalid", "not_code_step", "code"))
        self.assertEqual(outcome(lambda: lib.trust_step(graph, "no.such", OWNER))[:2], ("error", "unknown_step"))

    @mark.req("IF-203", "REQ-CODE-002", "REQ-CODE-005", "REQ-CODE-006", "REQ-CODE-007", "REQ-CODE-008", "REQ-CODE-014", "REQ-CODE-015")
    @each_provider(IF, make)
    def test_the_check_before_a_run_names_the_steps_that_may_not_run(self, lib):
        """TC-IF-203-024 (v6) golden 19: `run_check` lists, in step order, each code step whose tool is untrusted, that has no step trust, or that is malformed; a changed trusted step is not listed; a `trusted` in the graph counts for nothing.
        Example: tool untrusted, step trusted -> [{"step": "c1", "reason": "tool_untrusted"}]; both trusted -> []; the code text changed afterwards -> [] and changed_since_trusted true."""
        # Given g1 with the code step c1, the tool untrusted and the step trusted by the owner
        graph = code_graph()
        lib.set_tool_trust("code.python", "untrusted")
        lib.trust_step(graph, "c1", OWNER)
        # When the check runs
        # Then the tool is the reason
        self.assertEqual(lib.run_check(graph), [{"step": "c1", "reason": "tool_untrusted"}])
        # When the tool is trusted
        lib.set_tool_trust("code.python", "trusted")
        # Then nothing is refused
        self.assertEqual(lib.run_check(graph), [])
        self.assertFalse(lib.changed_since_trusted(graph, "c1"))
        # And the answer says for the run record what c1 runs with (A-421)
        self.assertEqual(lib.run_check(graph).ran, [{"step": "c1", "fingerprint": lib.fingerprint(graph, "c1"), "changed_since_trusted": False}])
        # And after the code text was changed the step is still not refused, and it is marked as changed since trusted
        changed = code_graph(code_text="print(2)")
        self.assertEqual(lib.run_check(changed), [])
        self.assertTrue(lib.changed_since_trusted(changed, "c1"))
        self.assertEqual(lib.run_check(changed).ran, [{"step": "c1", "fingerprint": lib.fingerprint(changed, "c1"), "changed_since_trusted": True}])
        # And a code step that was never trusted is refused for its own trust, whatever its data says of itself
        claim = code_graph()
        claim["id"] = "g2"
        claim["nodes"][2]["data"]["trusted"] = True
        self.assertEqual(lib.run_check(claim), [{"step": "c1", "reason": "step_untrusted"}])
        self.assertIsNone(lib.run_check(claim).ran)
        # And a step with two connections of role code, and a step that names the code tool and has none, are malformed; a plain step is never listed
        two = code_graph(extra_code_edges=1)
        two["id"] = "g3"
        self.assertEqual(lib.run_check(two), [{"step": "c1", "reason": "malformed_code_step"}])
        bare = code_graph()
        bare["id"] = "g4"
        bare["edges"] = [e for e in bare["edges"] if (e.get("data") or {}).get("role") != "code"]
        self.assertEqual(lib.run_check(bare), [{"step": "c1", "reason": "malformed_code_step"}])
        plain = code_graph(tool="check.number")
        plain["id"] = "g5"
        plain["edges"] = [e for e in plain["edges"] if (e.get("data") or {}).get("role") != "code"]
        self.assertEqual(lib.run_check(plain), [])
        self.assertIsNone(lib.run_check(plain).ran)

    @mark.req("IF-203", "REQ-CODE-009")
    @each_provider(IF, make)
    def test_without_a_sandbox_every_well_formed_code_step_is_refused(self, lib):
        """TC-IF-203-025 (v6, A-269) golden 19: without a sandbox a well formed code step is `no_sandbox`, whatever its trust; a malformed one stays malformed; a graph without code steps is not refused.
        Example: tool and step trusted, sandbox_available false -> [{"step": "c1", "reason": "no_sandbox"}]; with the sandbox -> []."""
        # Given g1 with the code step c1, the tool and the step trusted
        graph = code_graph()
        lib.set_tool_trust("code.python", "trusted")
        lib.trust_step(graph, "c1", OWNER)
        # When the check runs without a sandbox
        # Then c1 is refused for the missing sandbox, and with the sandbox it is not refused
        self.assertEqual(lib.run_check(graph, sandbox_available=False), [{"step": "c1", "reason": "no_sandbox"}])
        self.assertEqual(lib.run_check(graph, sandbox_available=True), [])
        # And an untrusted tool does not change the reason: the sandbox is asked first
        lib.set_tool_trust("code.python", "untrusted")
        self.assertEqual(lib.run_check(graph, sandbox_available=False), [{"step": "c1", "reason": "no_sandbox"}])
        # And a malformed code step stays malformed, and a graph without code steps is not refused
        two = code_graph(extra_code_edges=1)
        self.assertEqual(lib.run_check(two, sandbox_available=False), [{"step": "c1", "reason": "malformed_code_step"}])
        plain = code_graph(tool="check.number")
        plain["edges"] = [e for e in plain["edges"] if (e.get("data") or {}).get("role") != "code"]
        self.assertEqual(lib.run_check(plain, sandbox_available=False), [])


if __name__ == "__main__":
    unittest.main()
