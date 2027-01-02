"""IF-104 v4, create a graph and the limits for the page (amendment A-400, G-V4.CTXQUALITY S1b): the contract suite (protected after the plan gate).

The cases are golden 18, 19 and 20 (TC-IF-104-36, 37, 38; FB-024, FB-027; REQ-API-105 to 108, 110, 112). Every case runs three times as in the v3
suite: against the v4 mock (`tests/helpers/mocks/if_104_v4_graph_api.py`, stage 1), and against the real provider over HTTP on the file store and
on a throw-away PostgreSQL database (stage 2; TR-EDIT-003, TR-CTQ-020). Until the route and the key exist the real variants fail with the route that
is missing (red). The golden store, the accounts (`anna` the owner, `ben` the guest) and the real provider's wiring are the v3 suite's, loaded from it.
The rules refusal of route 15 and the options behind the two limits are not here: the real registry has no kind whose empty graph breaks a rule, and
the options are read from `setup_cfg.json` (TC-API-105 of `tests/acceptance/`).
Run with: python tests/acceptance/contract/test_if_104_v4_graph_api.py
"""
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
    spec.loader.exec_module(module)
    return module


V3 = _load("if_104_v3_suite", os.path.join(HERE, "test_if_104_v3_graph_api.py"))
MOCK = _load("if_104_v4_graph_api", os.path.join(HELPERS, "mocks", "if_104_v4_graph_api.py"))
answer_of, error_of, golden_store = V3.answer_of, V3.error_of, V3.golden_store


class RealV4(V3.RealV3):
    """the real provider over HTTP with the two v4 operations"""

    def me(self, s):
        return self._call(s, "GET", "/api/v2/me")

    def create(self, s, graph_id, kind, description=None):
        sent = {"id": graph_id, "kind": kind}
        if description is not None:
            sent["description"] = description
        return self._call(s, "POST", "/api/v2/graphs", sent)


def each_store(test):
    test.v4_case = True
    return test


def three_ways(cls):
    """replaces every marked case by its variants: the v4 mock, the real provider on files, the real provider on PostgreSQL"""
    for name, test in list(vars(cls).items()):
        if not getattr(test, "v4_case", False):
            continue
        delattr(cls, name)
        for kind in ("mock", "files", "postgres"):
            def run(self, test=test, kind=kind):
                api = MOCK.GraphApiV4Mock(store="files") if kind == "mock" else RealV4(self, kind)
                test(self, api)
            run.__name__, run.__doc__ = "%s_%s" % (name, kind), test.__doc__
            run.req_ids = getattr(test, "req_ids", ())
            setattr(cls, run.__name__, run)
    return cls


def tearDownModule():
    core_stores.stop_database()


def ids_of(api, s):
    return [g["id"] for g in api.list_graphs(s)]


@three_ways
class GraphApiV4Contract(unittest.TestCase):
    @mark.req("IF-104", "REQ-API-105", "REQ-API-106", "REQ-API-110")
    @each_store
    def test_create_makes_an_empty_graph_as_version_1(self, api):
        """TC-IF-104-36 golden 18: the owner creates an empty graph, it is version 1 with a record of its own; an ID in use is a 409 and nothing changes.
        Example: anna posts {"id": "tester1", "kind": "context"}: version 1, no steps, categories and relations []; posting it again is 409 graph_exists."""
        # Given the golden store and anna, the owner
        golden_store(api)
        anna = api.login("anna", "pw-anna")
        # When anna creates tester1 (context), then fresh.wf (workflow, with a description)
        made = answer_of(lambda: api.create(anna, "tester1", "context"), "create tester1")
        wf = answer_of(lambda: api.create(anna, "fresh.wf", "workflow", "made for a test"), "create fresh.wf")
        # Then both are version 1 and the answer names graph, kind and version
        self.assertEqual(made, {"graph": "tester1", "kind": "context", "version": 1})
        self.assertEqual(wf, {"graph": "fresh.wf", "kind": "workflow", "version": 1})
        # And tester1 reads as version 1, current, of kind context, with no steps and no connections and an empty header
        shown = api.read_graph(anna, "tester1")
        self.assertEqual([shown["version"], shown["current"]], [1, True])
        graph = shown["graph"]
        self.assertEqual([graph["kind"], graph["nodes"], graph["edges"], graph["categories"], graph["relations"]], ["context", [], [], [], []])
        # And fresh.wf has no steps and the description sent (the three rules of a workflow graph hold on no steps)
        flow = api.read_graph(anna, "fresh.wf")["graph"]
        self.assertEqual([flow["nodes"], flow["edges"], flow["description"]], [[], [], "made for a test"])
        # And the list names tester1 with its kind and zero counts
        listed = next(g for g in api.list_graphs(anna) if g["id"] == "tester1")
        self.assertEqual([listed["kind"], listed["version"], listed["steps"], listed["connections"]], ["context", 1, 0, 0])
        # And its record has one item: version 1, kind editor, by anna, no entries, from_version null
        items = api.changes(anna, "tester1")
        self.assertEqual(len(items), 1)
        self.assertEqual([items[0]["version"], items[0]["kind"], items[0]["author"], items[0]["entries"]], [1, "editor", "anna", []])
        self.assertIsNone(items[0]["from_version"])
        # When anna posts tester1 again and cp2.multi (four versions)
        again = error_of(lambda: api.create(anna, "tester1", "context"), "tester1 again")
        taken = error_of(lambda: api.create(anna, "cp2.multi", "workflow"), "cp2.multi")
        # Then both are 409 graph_exists and the stored graphs keep their versions
        self.assertEqual([again.status, again.code, taken.status, taken.code], [409, "graph_exists", 409, "graph_exists"])
        self.assertEqual(api.read_graph(anna, "cp2.multi")["version"], 4)
        self.assertEqual(api.read_graph(anna, "tester1")["version"], 1)
        # When anna saves tester1 with a new description (version 2) and posts it a third time
        saved = answer_of(lambda: api.save(anna, "tester1", {"description": "now with text", "nodes": [], "edges": []}, expected_version=1), "save tester1")
        third = error_of(lambda: api.create(anna, "tester1", "context"), "tester1 a third time")
        # Then it is version 2, still 409, and the version stays 2
        self.assertEqual([saved["version"], saved["changed"]], [2, True])
        self.assertEqual([third.status, third.code, api.read_graph(anna, "tester1")["version"]], [409, "graph_exists", 2])

    @mark.req("IF-104", "REQ-API-107", "REQ-API-108")
    @each_store
    def test_create_refusals_write_nothing_and_come_in_the_contracts_order(self, api):
        """TC-IF-104-37 golden 19: a bad ID, an unknown kind, a guest and no session are refused, in the order of the contract, and write nothing.
        Example: ".." is 422 invalid (id), also with the kind plan; "a b", "ä", a NUL and a lone surrogate are refused too; "a..b", "a_b", "a:b" and 64 times a are created; ben gets 403 not_owner."""
        # Given the golden store, anna the owner, ben the guest
        golden_store(api)
        anna, ben = api.login("anna", "pw-anna"), api.login("ben", "pw-ben")
        before = ids_of(api, anna)
        # When anna posts each bad ID with the kind context (A-408: outside the safe character set too: a space, non-ASCII, a NUL, a lone surrogate)
        bad = ["", "a/b", ".", "..", "x/..", "a b", " ", "\u00e4", "a\x00b", "\ud800", "a" * 65, 123]
        refused = [error_of(lambda g=g: api.create(anna, g, "context"), "ID %r" % (g,)) for g in bad]
        # Then each is 422 invalid with detail id
        for err, g in zip(refused, bad):
            self.assertEqual([err.status, err.code, err.detail], [422, "invalid", {"detail": "id"}], "ID %r" % (g,))
        # When anna posts the kinds plan (stored, unknown to the registry), nonsense and a kind that is not a text
        unknown = [error_of(lambda k=k: api.create(anna, "k1", k), "kind %r" % (k,)) for k in ("plan", "nonsense")]
        no_text = error_of(lambda: api.create(anna, "k1", 7), "kind 7")
        # Then the two kinds are 422 unknown_kind naming the kind, the third is 422 invalid with detail kind
        self.assertEqual([(e.status, e.code, e.detail) for e in unknown], [(422, "unknown_kind", {"kind": "plan"}), (422, "unknown_kind", {"kind": "nonsense"})])
        self.assertEqual([no_text.status, no_text.code, no_text.detail], [422, "invalid", {"detail": "kind"}])
        # And the order: the ID before the kind, the kind before an ID in use
        first_id = error_of(lambda: api.create(anna, "..", "plan"), ".. with kind plan")
        first_kind = error_of(lambda: api.create(anna, "cp2.multi", "plan"), "cp2.multi with kind plan")
        self.assertEqual([first_id.code, first_kind.code], ["invalid", "unknown_kind"])
        # When ben (guest) and a request without a session post a good ID
        guest = error_of(lambda: api.create(ben, "g1", "context"), "guest")
        nobody = error_of(lambda: api.create("no-such-session", "g1", "context"), "no session")
        # Then 403 not_owner and 401 unauthenticated
        self.assertEqual([guest.status, guest.code, nobody.status, nobody.code], [403, "not_owner", 401, "unauthenticated"])
        # And nothing was written: the list is as before
        self.assertEqual(ids_of(api, anna), before)
        # When anna posts the IDs on the edge that are allowed: 64 times a, a..b, a_b and a:b
        allowed = ["a" * 64, "a..b", "a_b", "a:b"]
        edge = [answer_of(lambda g=g: api.create(anna, g, "context"), "ID %r" % g) for g in allowed]
        # Then all are created as version 1 (64 characters is not longer than the limit 64; each holds only letters, digits, dot, dash, underscore, colon)
        self.assertEqual([e["version"] for e in edge], [1] * len(allowed))
        self.assertEqual(sorted(ids_of(api, anna)), sorted(before + allowed))

    @mark.req("IF-104", "REQ-API-112")
    @each_store
    def test_me_names_the_limit_for_the_page(self, api):
        """TC-IF-104-38 golden 20: route 1 carries the label limit for every account.
        Example: anna and ben each get limits {"label_chars": 50} beside user and owner."""
        # Given the golden store and both accounts
        golden_store(api)
        # When each asks who they are
        answers = [api.me(api.login(u, "pw-" + u)) for u in ("anna", "ben")]
        # Then route 1 has user, owner and limits, with the default label limit of 50
        for answer in answers:
            self.assertEqual(sorted(answer), ["limits", "owner", "user"])
            self.assertEqual(answer["limits"], {"label_chars": 50})
        self.assertEqual([a["owner"] for a in answers], [True, False])


if __name__ == "__main__":
    unittest.main()
