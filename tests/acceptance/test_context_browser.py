"""
Browser checks of editing a context graph (G-V4.CONTEXT, level browser, stage 2): TC-GA-050 and TC-GA-051 of specs/mia/goals/G-V4.CONTEXT/test-spec.md,
under TR-CONTEXT-002 (ctx.lookup and ctx.other of round 06), 004 (a throw-away files store), 006 (the product's page graph_app/ in headless Firefox
through Playwright for Python 1.64.1, logged in as the owner) and 009 (the injected text). Written in Plan step 4 part 2 (amendment A-230), in the
style of G-V4.EDIT's tests/acceptance/test_graph_edit_browser.py: VIEW's server helper unchanged (tests/helpers/graph_view_server.py: the real
provider and graph_app/ on one origin, anna the owner), seeded with cp2.multi, and the context graphs of these checks saved into its files store
through the real Workflow management (or, for a version the rules refuse, written as raw records around it, as EDIT's put_raw_version does).
The checks read only the hooks of EDIT's page-interface-note.md, the hooks of A-230's note (section "Page interface"), VIEW's hooks, visible text and
what the API answers; they wait on page state. A hook that is not there fails the check within HOOK ms with its name. Skipped with the reason where
Playwright or its Firefox is missing, never passed.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_context_browser.py
"""
import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path[:0] = [REPO, os.path.join(TESTS, "helpers")]

from markers import mark          # noqa: E402
import context_graphs as ctx      # noqa: E402
import graph_view_server          # noqa: E402

STEP = 10000                      # ms, VIEW's step timeout (TR-VIEW-008), for page state of a page that has the hook
HOOK = 5000                       # ms, the wait for a hook: short, so a check fails fast while the page is not built
VIEWPORT = {"width": 1500, "height": 900}
PASSWORDS = graph_view_server.PASSWORDS
LONG = ("a long text " * 13)[:150] + "\n" + ("b" * 149)       # TR-CONTEXT-009: 300 characters with a new line
PAYLOADS = ("<img src=x onerror=alert(1)>", "<script>alert(1)</script>", '"><b>x</b>', "&lt;i&gt;", LONG)

_playwright = _browser = _timeout = None


def setUpModule():
    global _playwright, _browser, _timeout
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise unittest.SkipTest("Playwright for Python is not installed (pip install -r requirements-browser.txt, TR-CONTEXT-006)")
    _timeout = PlaywrightTimeout
    _playwright = sync_playwright().start()
    try:
        _browser = _playwright.firefox.launch(headless=True)
    except Exception as err:                                        # the Firefox build is not installed
        _playwright.stop()
        raise unittest.SkipTest("Playwright's Firefox cannot start (python -m playwright install firefox): %s" % err)
    print("browser: firefox %s" % _browser.version, file=sys.stderr)


def tearDownModule():
    if _browser:
        _browser.close()
    if _playwright:
        _playwright.stop()


def content(graph):
    """the header fields, description, steps and connections of a graph, sorted by ID, for an exact comparison"""
    return {"description": graph.get("description"), **{k: graph.get(k) for k in ("categories", "relations", "budget")},
            "nodes": sorted(({"id": n["id"], "data": n.get("data", {})} for n in graph["nodes"]), key=lambda n: n["id"]),
            "edges": sorted(({"id": e["id"], "from": e["from"], "to": e["to"], "data": e.get("data", {})} for e in graph["edges"]), key=lambda e: e["id"])}


def body_of(graph):
    """the graph body of check and save, with the header fields of a context graph"""
    out = {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}
    out.update({k: copy.deepcopy(graph[k]) for k in ("categories", "relations", "budget") if k in graph})
    return out


def payload_graph(n, payload):
    """`ctx.p<n>`: a context graph whose category name, relation name, one field value and one source note are `payload` (TR-CONTEXT-009)"""
    return {"id": "ctx.p%d" % n, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "payload %d of TR-CONTEXT-009" % n,
            "categories": [{"id": "note", "name": payload, "fields": [{"name": "text", "label": "text", "input": "text", "required": True}]}],
            "relations": [{"name": payload, "from": ["note"], "to": ["note"]}],
            "nodes": [{"id": "n1", "data": {"type": "note", "text": payload, "source": payload}},
                      {"id": "n2", "data": {"type": "note", "text": "plain", "source": "owner"}}],
            "edges": [{"id": "e1", "from": "n1", "to": "n2", "data": {"relation": payload, "source": "owner"}}]}


def rule_graphs():
    """[(rule, graph breaking only that rule)]: ctx.lookup changed in one place per rule of the context kind (REQ-GTB-035)"""
    def changed(rule, change):
        g = ctx.lookup("rule.%s" % rule)
        change(g)
        return rule, g
    by_id = lambda g, i: next(n for n in g["nodes"] if n["id"] == i)        # noqa: E731
    return [
        changed("header", lambda g: g["categories"][2]["fields"][0].update(input="date")),
        changed("step_identity", lambda g: g["nodes"].append(copy.deepcopy(by_id(g, "c.freeze")))),
        changed("connection_endpoints", lambda g: g["edges"].append({"id": "e4", "from": "c.freeze", "to": "gone", "data": {"relation": "about", "source": "owner"}})),
        changed("duplicate_connection", lambda g: g["edges"].append(dict(copy.deepcopy(g["edges"][2]), id="e4"))),
        changed("category", lambda g: by_id(g, "t.water")["data"].pop("title")),
        changed("budget", lambda g: g.update(budget=0)),
        changed("source_note", lambda g: by_id(g, "c.freeze")["data"].update(source="")),
        changed("relation", lambda g: g["edges"][2]["data"].update(relation="supports")),
    ]


def save(backend, graph, author="anna"):
    """one version through the real Workflow management; fails loudly when the save is refused"""
    import graph_model
    from mia_agent import Storage
    saved = graph_model.GraphModel(Storage(backend), author=author).save_graph(copy.deepcopy(graph))
    assert saved.saved, (graph["id"], saved)
    return saved.version


def put_raw_context(backend, g, author="anna"):
    """one more version of the context graph `g`, written around the checks as raw records (as edit_fixtures.put_raw_version for a workflow graph)"""
    gid = g["id"]
    pins = []
    for table, items in (("context_nodes", g["nodes"]), ("context_edges", g["edges"])):
        refs = []
        for item in items:
            rid = "%s/%s" % (gid, item["id"])
            doc = {"id": rid, "data": item["data"]} if table == "context_nodes" else \
                {"id": rid, "from": "%s/%s" % (gid, item["from"]), "to": "%s/%s" % (gid, item["to"]), "data": item["data"]}
            old = backend.versions(table, rid)
            if not old or old[-1]["doc"] != doc:
                backend.append(table, rid, {"id": rid, "version": len(old) + 1, "author": author, "time": "2026-11-29T12:00:00Z", "doc": doc})
            refs.append({"id": rid, "version": len(backend.versions(table, rid))})
        pins.append(refs)
    head = backend.versions("graphs", gid)
    data = {"kind": "context", "context_graph_id": g["context_graph_id"], "testbench_id": g["testbench_id"], "description": g["description"],
            "nodes": pins[0], "edges": pins[1], **{k: g[k] for k in ("categories", "relations", "budget") if k in g}}
    backend.append("graphs", gid, {"id": gid, "version": len(head) + 1, "author": author, "time": "2026-11-29T12:00:00Z", "doc": {"id": gid, "data": data}})
    return len(head) + 1


class ContextBrowserCheck(unittest.TestCase):

    def setUp(self):
        try:
            self.server = graph_view_server.start(ids={"cp2.multi"})
        except RuntimeError as err:
            self.fail(str(err))
        self.addCleanup(self.server.stop)
        from storage_files import FileBackend
        # the server's own files store (its first folder, graph_view_server.start): the context graphs of these checks are saved into it
        self.backend = FileBackend(self.server._folders[0])
        save(self.backend, ctx.lookup())
        save(self.backend, ctx.other())
        self.requests, self.dialogs = [], []

    # ---- the page, as EDIT's browser checks open it (TR-CONTEXT-006)

    def page(self, user="anna"):
        """a new context logged in as `user` through /api/login, the page loaded at /graph/, every request and browser dialog recorded"""
        context = _browser.new_context(viewport=VIEWPORT, device_scale_factor=1, locale="en-US")
        self.addCleanup(context.close)
        context.set_default_timeout(STEP)
        answer = context.request.post(self.server.url + "/api/login", data=json.dumps({"user": user, "password": PASSWORDS[user]}),
                                      headers={"Content-Type": "application/json", "Origin": self.server.origin})
        self.assertEqual(answer.status, 200, "login as %s" % user)
        page = context.new_page()
        page.on("request", lambda r: self.requests.append((r.method, r.url)))
        page.on("dialog", lambda d: (self.dialogs.append((d.type, d.message)), d.dismiss()))
        page.goto(self.server.url + "/graph/")
        page.wait_for_selector("[data-area=graph-list]")
        self.assertEqual(page.title(), "MIA graph viewer")                         # the product's page (TR-CONTEXT-006)
        return page

    def call(self, page, method, path, body=None):
        """an API call with the page's session, outside the page; (status, answer)"""
        answer = page.context.request.fetch(self.server.url + path, method=method, data=None if body is None else json.dumps(body),
                                            headers={"Content-Type": "application/json", "Origin": self.server.origin})
        try:
            return answer.status, answer.json()
        except Exception:
            return answer.status, answer.text()

    def stored(self, page, graph_id, version=None):
        status, answer = self.call(page, "GET", "/api/v2/graphs/%s%s" % (graph_id, "" if version is None else "?version=%d" % version))
        self.assertEqual(status, 200, answer)
        return answer

    def open(self, page, graph_id):
        page.click('[data-graph-id="%s"]' % graph_id)
        page.wait_for_function("() => window.graphViewTest && window.graphViewTest.settled === true", timeout=STEP)   # TR-VIEW-010

    def need(self, page, selector, state="attached"):
        """the first element of `selector`, waited for at most HOOK ms; a missing hook fails the check with its name"""
        try:
            page.wait_for_selector(selector, state=state, timeout=HOOK)
        except _timeout:
            self.fail("%s not found (%s within %d ms; A-230 note and EDIT's page-interface-note.md section 3)" % (selector, state, HOOK))
        return page.locator(selector).first

    def edit(self, page):
        """Edit chosen on the shown version: the side panel and EDIT's test hook are there"""
        self.need(page, "#edit-start", "visible")
        try:
            page.wait_for_selector("#edit-start:not([disabled])", timeout=HOOK)
        except _timeout:
            self.fail("Edit is not offered: %s" % page.locator("[data-kind-note]").first.inner_text())     # e.g. the context kind before T-04
        page.locator("#edit-start").click()
        self.need(page, "[data-area=side-panel]")
        try:
            page.wait_for_function("() => window.graphEditTest && window.graphEditTest.working() !== undefined", timeout=HOOK)
        except _timeout:
            self.fail("window.graphEditTest not found (page-interface-note.md section 3)")

    def working(self, page):
        return page.evaluate("() => window.graphEditTest.working()")

    def step_item(self, page, step_id):
        items = page.locator("[data-step-id]")
        for i in range(items.count()):
            if items.nth(i).get_attribute("data-step-id") == step_id:
                return items.nth(i)
        self.fail("no [data-step-id] for %r" % step_id)

    def fill(self, locator, value):
        """a value set as the owner sets it: chosen in a select, typed in an input or textarea, applied on its change event"""
        if locator.evaluate("e => e.tagName") == "SELECT":
            locator.select_option(value)
        else:
            locator.fill(value)
            locator.dispatch_event("change")

    def shows(self, page, text):
        try:
            page.wait_for_function("t => (document.querySelector('[data-area=status-bar]') || {innerText: ''}).innerText.includes(t)", arg=text, timeout=STEP)
        except _timeout:
            self.fail("the status bar does not show %r" % text)

    def elements(self, page):
        """how many img, script and b elements the page holds (TR-CONTEXT-009: a payload that became markup adds one)"""
        return page.evaluate("() => ['img', 'script', 'b'].map(t => document.getElementsByTagName(t).length)")

    def options(self, page, selector):
        return page.locator(selector + " option").evaluate_all("os => os.map(o => o.textContent)")

    # ---- the checks

    @mark.req("REQ-GA-054")
    def test_TC_GA_050_context_content_is_shown_as_text(self):
        """TC-GA-050: a context graph whose category name, relation name, one field value and one source note are a payload of TR-CONTEXT-009 shows it
        literally in the form, the kind choice, the relation choice, the header text, the legend and the picture labels; no element is created; no dialog opens.
        Example: category name <script>alert(1)</script> -> option text '<script>alert(1)</script>', legend text and label 'n1\\n<script>alert(1)</script>';
        img, script and b counted before and after are equal."""
        page = self.page()
        for n, payload in enumerate(PAYLOADS, 1):
            with self.subTest(payload=payload[:20]):
                # Given ctx.p<n>, the payload as its category name, relation name, the text of n1 and the source note of n1
                gid = payload_graph(n, payload)["id"]
                save(self.backend, payload_graph(n, payload))
                page.reload()
                page.wait_for_selector("[data-area=graph-list]")
                # When the owner opens it
                self.open(page, gid)
                counted = self.elements(page)
                # Then the legend and the picture label of n1 hold the category name as text
                self.assertIn(payload, self.need(page, "[data-legend]").text_content())     # the text as put in (a new line stays one)
                labels = page.evaluate("() => window.graphViewTest.labels()")
                self.assertEqual(labels.get("n1"), "n1\n" + payload)
                # When the owner chooses Edit, opens n1's form and the connection form from n1 to n2
                self.edit(page)
                kinds = self.options(page, "select[data-add-type]")
                self.step_item(page, "n1").click()
                text = self.need(page, '[data-area=side-panel] [data-form-field="text"]').input_value()
                note = self.need(page, '[data-area=side-panel] [data-form-field="source"]').input_value()
                self.need(page, "select[data-connect=from]").select_option("n1")
                self.need(page, "select[data-connect=to]").select_option("n2")
                relations = self.options(page, '[data-connect-field="relation"]')
                header = json.loads(self.need(page, "textarea[data-header-text]").input_value())
                # Then each shows the payload literally
                self.assertIn(payload, kinds)
                # (the text fields of a context graph's form are multi-line, D-659: the 300-character payload keeps its new line)
                self.assertEqual((text, note), (payload, payload))
                tags = [self.need(page, '[data-area=side-panel] [data-form-field="%s"]' % f).evaluate("e => e.tagName") for f in ("text", "source")]
                self.assertEqual(tags, ["TEXTAREA", "TEXTAREA"])
                self.assertIn(payload, relations)
                self.assertEqual((header["categories"][0]["name"], header["relations"][0]["name"]), (payload, payload))
                # And no element of a payload was created and no dialog opened
                self.assertEqual(self.elements(page), counted)
                self.assertEqual(page.locator("img[src=x]").count(), 0)
                self.assertEqual(self.dialogs, [])
                self.need(page, "#edit-discard").click()

    @mark.req("REQ-GA-055", "HR-007")
    def test_TC_GA_051_ac_1_in_the_browser(self):
        """TC-GA-051 (HR-007): AC-1 on ctx.lookup ends with version 2 (a new claim, its source note, connected by about) and version 3 equal in content to
        version 1; for one graph per context rule, the rule report while editing, the refused keep and the refused restore are equal (0 differences).
        Example: claim c added -> category and source_note name it; text and note filled -> no rule broken; c -> t.water offers only about; Keep ->
        version 2; Restore 1 -> version 3 = version 1 with its header; rule.budget -> [budget ["budget"]] three times."""
        page = self.page()
        # Given ctx.lookup at version 1 in a throw-away store, the owner's page
        self.open(page, "ctx.lookup")
        self.edit(page)
        before_keep = len(self.requests)
        # When the owner adds a claim
        self.need(page, "select[data-add-type]").select_option("claim")
        self.need(page, "#add-step").click()
        page.wait_for_function("n => window.graphEditTest.working().nodes.length === n", arg=5, timeout=STEP)
        claim = self.working(page)["nodes"][-1]["id"]
        # Then the rules category and source_note name it, and Keep is disabled
        for rule in ("category", "source_note"):
            self.assertIn(claim, self.need(page, '[data-area=side-panel] [data-rule="%s"]' % rule, "visible").inner_text())
        self.assertTrue(self.need(page, "#edit-keep").is_disabled())
        # When the owner fills its text and its source note through the form
        self.step_item(page, claim).click()
        self.fill(self.need(page, '[data-area=side-panel] [data-form-field="text"]'), "salt water boils above 100 C")
        self.fill(self.need(page, '[data-area=side-panel] [data-form-field="source"]'), "owner, 2026-11-29")
        # Then no rule is broken
        self.need(page, "[data-rules-ok]", "visible")
        # When the owner connects the claim to t.water through the connection form
        self.need(page, "select[data-connect=from]").select_option(claim)
        self.need(page, "select[data-connect=to]").select_option("t.water")
        # Then only about is offered
        self.assertEqual([o for o in self.options(page, '[data-connect-field="relation"]') if o], ["about"])
        # When the owner chooses about, gives the source note, adds the connection and keeps
        self.fill(self.need(page, '[data-connect-field="relation"]'), "about")
        self.fill(self.need(page, '[data-connect-field="source"]'), "owner")
        self.need(page, "#connect-add").click()
        page.wait_for_function("n => window.graphEditTest.working().edges.length === n", arg=4, timeout=STEP)
        self.need(page, "[data-rules-ok]", "visible")
        self.need(page, "#edit-keep").click()
        self.shows(page, "version 2")
        # Then version 2 holds the claim with its text and note, and the about connection with its note; before Keep only reads and checks were sent
        version2 = self.stored(page, "ctx.lookup", 2)["graph"]
        self.assertEqual(next(n for n in version2["nodes"] if n["id"] == claim)["data"],
                         {"type": "claim", "text": "salt water boils above 100 C", "source": "owner, 2026-11-29"})
        self.assertEqual([(e["from"], e["to"], e["data"]) for e in version2["edges"] if e["from"] == claim],
                         [(claim, "t.water", {"relation": "about", "source": "owner"})])
        writes = [(m, u) for m, u in self.requests[before_keep:] if m != "GET" and not u.split("?")[0].endswith("/check")]
        # the version save, then the arrangement save that follows it (REQ-GA-143, A-272)
        self.assertEqual([(m, u.split("?")[0].endswith("/arrangement")) for m, u in writes], [("PUT", False), ("PUT", True)])
        # When the owner restores version 1 from the history
        if not page.locator('[data-version="1"]').is_visible():
            page.click("#history-open")
        self.need(page, '[data-restore="1"]', "visible").click()
        self.shows(page, "version 3")
        # Then version 3 is version 1 in content, its header included
        self.assertEqual(content(self.stored(page, "ctx.lookup", 3)["graph"]), content(self.stored(page, "ctx.lookup", 1)["graph"]))

        # Given one graph per context rule: version 1 sound (ctx.lookup), version 2 breaking only that rule (written around the checks)
        differences = []
        for rule, broken in rule_graphs():
            with self.subTest(rule=rule):
                gid = broken["id"]
                save(self.backend, dict(ctx.lookup(gid)))
                self.assertEqual(put_raw_context(self.backend, broken), 2)
                page.reload()
                page.wait_for_selector("[data-area=graph-list]")
                # When the owner opens it and chooses Edit (one check of the stored version, REQ-GA-090), then sends it as a keep and restores version 2
                self.open(page, gid)
                with page.expect_response(lambda r: r.request.method == "POST" and r.url.split("?")[0].endswith("/graphs/%s/check" % gid)) as answer:
                    self.edit(page)
                editing = answer.value.json()["rules"]
                self.need(page, '[data-area=side-panel] [data-rule="%s"]' % rule, "visible")
                kept = self.call(page, "PUT", "/api/v2/graphs/%s" % gid, {"graph": body_of(self.stored(page, gid, 2)["graph"])})
                restored = self.call(page, "POST", "/api/v2/graphs/%s/restore" % gid, {"version": 2})
                # Then the page's report names this rule only, keep and restore are refused with the same report
                self.assertEqual([i["rule"] for i in editing], [rule])
                self.assertEqual((kept[0], kept[1].get("error"), restored[0], restored[1].get("error")), (422, "rules_broken", 422, "rules_broken"),
                                 (kept, restored))
                if not editing == kept[1]["rules"] == restored[1]["rules"]:
                    differences.append((rule, editing, kept[1]["rules"], restored[1]["rules"]))
                # And nothing was written
                self.assertEqual(len(self.backend.versions("graphs", gid)), 2)
                self.need(page, "#edit-discard").click()
        self.assertEqual(differences, [])      # 0 differences (test spec limit)


if __name__ == "__main__":
    unittest.main()
